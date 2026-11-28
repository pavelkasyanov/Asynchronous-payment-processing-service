from uvicorn import Config, Server

from api.main import app
from core.config import get_settings
from core.logger import setup_logging

setup_logging()

if __name__ == "__main__":
    settings = get_settings()

    config = Config(
        app=app,
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        log_level=settings.LOG_LEVEL.lower(),
        reload=True,

    )

    server = Server(config=config)
    print("Starting Payment Processing API Server...")

    server.run()
