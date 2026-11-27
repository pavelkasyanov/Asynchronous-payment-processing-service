import asyncio
import logging
import random
from datetime import datetime

import httpx
from faststream import AckPolicy
from faststream.rabbit.annotations import RabbitMessage
from tenacity import RetryCallState, retry, stop_after_attempt, wait_exponential

from core.config import get_settings
from core.database.session import async_session_factory
from core.messaging.connection import RabbitMQConnection, rabbitmq_connection
from core.messaging.events import PaymentEvent
from core.models.payment import Payment, PaymentStatus

settings = get_settings()

logger = logging.getLogger(__name__)

RETRY_KEY_HEADER_NAME = "x-retry-count"

broker: RabbitMQConnection = rabbitmq_connection


@retry(stop=stop_after_attempt(settings.MAX_WEBHOOK_RETRY_COUNT), wait=wait_exponential(multiplier=1, min=2, max=60))
async def send_webhook(url: str, payload: dict, payment_id: str, retry_state: RetryCallState | None = None) -> None:
    logger.info(f"[Webhook] Sending a notification to {url} #{retry_state.attempt_number}...")
    if not url:
        logger.warning(f"[Webhook] No URL specified for payment {payment_id}")
        return True

    logger.info(f"[Webhook] Sending a notification to {url} for the payment {payment_id}...")

    try:
        response = httpx.post(url, json=payload)
        response.raise_for_status()

        logger.info("[Webhook] Successfully sent notification")
    except Exception as e:
        logger.error("[Webhook] Error sending notification: %s")
        raise e


async def update_payment_status(payment_id: str, status: PaymentStatus):
    async with async_session_factory() as session:
        payment = await session.get(Payment, payment_id)
        if payment:
            payment.status = status.value
            payment.processed_at = datetime.utcnow()
            await session.commit()
            logger.info(f"[Consumer] Payment status {payment_id}: {status.value}")


async def process_payment(payment_id: str, payment_data: PaymentEvent) -> bool:
    logger.info(f"[Consumer] Payment processing {payment_id} (amount: {payment_data.amount} {payment_data.currency})")

    processing_time = random.uniform(2, 5)
    logger.info(f"[Consumer] Payment processing {payment_id}...")

    await asyncio.sleep(processing_time)

    return random.random() < 0.9


@broker.subscribe(settings.MAIN_QUEUE_NAME, ack_policy=AckPolicy.MANUAL)
async def process_payment_event(
    event: dict,
    msg: RabbitMessage,
):
    logger.info(f"\n[Consumer] Event received for processing: {event}")

    try:
        payment_data = PaymentEvent(**event["payload"])
        payment_id = str(payment_data.payment_id)

        success = await process_payment(payment_id, payment_data)
        if success:
            new_status = PaymentStatus.SUCCEEDED
            message = "Successfully processed"
        else:
            new_status = PaymentStatus.FAILED
            message = "Payment processing error"

        await update_payment_status(payment_id, new_status)

        if payment_data.webhook_url:
            payload = {
                "event": "payment.processed",
                "data": {
                    "payment_id": payment_id,
                    "amount": str(payment_data.amount),
                    "currency": payment_data.currency,
                    "status": new_status.value,
                    "processed_at": datetime.utcnow().isoformat(),
                    "message": message,
                },
            }
            await send_webhook(url=str(payment_data.webhook_url), payload=payload, payment_id=payment_id)
            await msg.ack()
    except Exception as e:
        logger.exception(f"[Consumer] Proccess payment error{event.get('payment_id', 'unknown')}: {e}")
        await msg.nack(requeue=False)


@broker.subscribe(settings.DEAD_LETTER_QUEUE, ack_policy=AckPolicy.MANUAL)
async def process_dlq_message(
    event: dict,
    msg: RabbitMessage,
):
    logger.info(f"[DLQ] Received msg from DLQ: {event}")
    await msg.ack()
