import httpx
import structlog

from notification_service.settings import settings

logger = structlog.get_logger(__name__)

TELEGRAM_API = "https://api.telegram.org"


async def send_telegram_message(text: str, parse_mode: str = "Markdown") -> bool:
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        logger.warning("Telegram not configured, skipping notification")
        return False

    url = f"{TELEGRAM_API}/bot{settings.telegram_bot_token}/sendMessage"
    payload = {
        "chat_id": settings.telegram_chat_id,
        "text": text,
        "parse_mode": parse_mode,
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            logger.info("Telegram message sent")
            return True
    except Exception as e:
        logger.error("Failed to send Telegram message", error=str(e))
        return False
