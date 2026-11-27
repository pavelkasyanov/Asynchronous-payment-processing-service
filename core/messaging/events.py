import uuid

from core.schemas.payment import PaymentData


class PaymentEvent(PaymentData):
    payment_id: uuid.UUID
    idempotency_key: uuid.UUID
