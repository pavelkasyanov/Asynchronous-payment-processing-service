import logging
import uuid
from typing import Annotated

from fastapi import APIRouter, Header, Path

from api.deps.services import PaymentServiceDep
from core.config import get_settings
from core.schemas.payment import PaymentCreate, PaymentDetailResponse, PaymentCreateResponse

logger = logging.getLogger(__name__)

router = APIRouter()
settings = get_settings()


@router.post(
    "/",
    status_code=202,
    response_model=PaymentCreateResponse,
    summary="Create a new payment",
    description="Creating a new payment with idempotency verification",
)
async def create_payment(
    payment_data: PaymentCreate,
    idempotency_key: Annotated[
        uuid.UUID,
        Header(description="Unique key for duplicate prevention"),
    ],
    service: PaymentServiceDep,
):
    return await service.create_payment(payment_data, idempotency_key)


@router.get(
    "/{payment_id}",
    response_model=PaymentDetailResponse,
    summary="Get payment info",
    description="Returns detailed information about the payment",
)
async def get_payment(
    payment_id: Annotated[
        uuid.UUID,
        Path(description="Payment ID"),
    ],
    service: PaymentServiceDep,
):
    result = await service.get_payment(payment_id)
    return result
