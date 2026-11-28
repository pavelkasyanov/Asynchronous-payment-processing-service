import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, field_serializer


class PaymentData(BaseModel):
    amount: Decimal = Field(gt=0)
    currency: str = Field(..., pattern="^(RUB|USD|EUR)$")
    description: str
    meta: dict = Field(default_factory=dict)
    webhook_url: AnyHttpUrl

    @field_serializer("webhook_url")
    def serialize_webhook_url(self, value: AnyHttpUrl) -> str:
        return str(value)


class PaymentCreate(PaymentData):
    pass


class PaymentCreateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, serialization_alias="payment_id")
    status: str = Field(default="pending")
    created_at: datetime

class PaymentDetailResponse(PaymentCreateResponse, PaymentData):
    processed_at: datetime
    idempotency_key: uuid.UUID
