from typing import Any

import structlog

from medium_mcp_server.src.client.medium_api import medium_client
from medium_mcp_server.src.settings import settings

logger = structlog.get_logger(__name__)


async def get_follower_count(username: str = "") -> dict[str, Any]:
    """Quick check of current Medium follower and following counts.

    Args:
        username: Medium username. Defaults to the configured MEDIUM_USERNAME.
    """
    username = username or settings.medium_username
    try:
        user_id = await medium_client.get_user_id(username)
        user = await medium_client.get_user(user_id)
        return {
            "status": "success",
            "username": username,
            "followers_count": user.get("followers_count", 0),
            "following_count": user.get("following_count", 0),
            "message": f"@{username} has {user.get('followers_count', 0)} followers",
        }
    except Exception as e:
        logger.error("Failed to get follower count", username=username, error=str(e))
        return {"status": "error", "message": f"Failed to get follower count: {e}"}
