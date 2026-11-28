import logging
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions.payment import PaymentNotFoundError
from core.models import Outbox, Payment
from core.models.payment import PaymentStatus
from core.schemas.payment import PaymentCreate

logger = logging.getLogger(__name__)


class PaymentService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create_payment(self, payment_data: PaymentCreate, idempotency_key: UUID) -> Payment:
        async with self._db.begin():
            result = await self._db.execute(select(Payment).where(Payment.idempotency_key == idempotency_key))

            if (existing_payment := result.scalar_one_or_none()) is not None:
                logger.debug("Payment already exists: %s", idempotency_key)
                return existing_payment

            payment = Payment(
                **payment_data.model_dump(),
                status=PaymentStatus.PENDING,
                idempotency_key=idempotency_key,
                created_at=datetime.utcnow(),
            )
            self._db.add(payment)

            await self._db.flush()

            outbox_record = Outbox(
                payment_id=payment.id,
                event_type="payments.new",
                payload={
                    **payment_data.model_dump(mode="json"),
                    "payment_id": str(payment.id),
                    "idempotency_key": str(idempotency_key),
                },
                created_at=datetime.utcnow(),
            )
            self._db.add(outbox_record)

        await self._db.refresh(payment)

        return payment

    async def get_payment(self, payment_id: UUID) -> Payment | None:
        payment = await self._db.get(Payment, payment_id)

        if not payment:
            raise PaymentNotFoundError("Payment not found")

        return payment