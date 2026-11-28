import asyncio

from faststream import FastStream

from core.logger import setup_logging
from core.messaging.connection import rabbitmq_connection
from workers import consumer  # noqa

setup_logging()

app = FastStream(rabbitmq_connection.broker)


async def main():
    await app.run()


if __name__ == "__main__":
    asyncio.run(main())
