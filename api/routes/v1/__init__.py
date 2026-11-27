from fastapi import APIRouter, Depends

from api.deps.security import get_api_key

from .payments import router as payments_router

api_router = APIRouter(
    dependencies=[Depends(get_api_key)],
)

api_router.include_router(payments_router, prefix="/payments", tags=["Payments"])
