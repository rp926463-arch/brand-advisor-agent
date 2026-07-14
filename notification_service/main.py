import asyncio

import structlog

from notification_service.scheduler import create_scheduler

logger = structlog.get_logger(__name__)


async def run() -> None:
    scheduler = create_scheduler()
    scheduler.start()
    logger.info("Notification service started", timezone="Asia/Kolkata")

    try:
        while True:
            await asyncio.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        logger.info("Notification service stopped")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
