from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.handlers.exceptions import app_exception_handler
from core.config import get_settings
from core.database.session import engine
from core.exceptions.base import AppError

settings = get_settings()


def create_app() -> FastAPI:

    app = FastAPI(
        title=settings.APP_NAME,
        description="Payment processing service",
        version="1.0.0",
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):

        async with engine.begin() as conn:
            from core.models.outbox import Outbox
            from core.models.payment import Payment

            await conn.run_sync(Payment.metadata.create_all)
            await conn.run_sync(Outbox.metadata.create_all)
        yield

    app.router.lifespan_context = lifespan

    app.add_exception_handler(
        AppError,
        app_exception_handler,
    )

    @app.get("/")
    async def root():
        return {
            "service": settings.APP_NAME,
            "status": "healthy",
            "docs": "/docs",
        }

    @app.get("/health")
    async def health_check():

        return {"status": "ok"}

    from api.routes.v1 import api_router

    app.include_router(api_router, prefix="/api/v1")

    return app


app = create_app()
