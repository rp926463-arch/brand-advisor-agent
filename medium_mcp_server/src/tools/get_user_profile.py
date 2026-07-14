from typing import Any

import structlog

from medium_mcp_server.src.client.medium_api import medium_client
from medium_mcp_server.src.settings import settings

logger = structlog.get_logger(__name__)


async def get_user_profile(username: str = "") -> dict[str, Any]:
    """Retrieve Medium profile info including follower count, bio, and membership status.

    Args:
        username: Medium username. Defaults to the configured MEDIUM_USERNAME.
    """
    username = username or settings.medium_username
    try:
        user_id = await medium_client.get_user_id(username)
        user = await medium_client.get_user(user_id)
        return {
            "status": "success",
            "user_id": user_id,
            "username": user.get("username", username),
            "fullname": user.get("fullname", ""),
            "bio": user.get("bio", ""),
            "followers_count": user.get("followers_count", 0),
            "following_count": user.get("following_count", 0),
            "is_medium_member": user.get("is_medium_member", False),
            "top_writer_in": user.get("top_writer_in", []),
            "twitter_username": user.get("twitter_username"),
            "image_url": user.get("image_url", ""),
            "message": f"Profile for @{username}",
        }
    except Exception as e:
        logger.error("Failed to get Medium user profile", username=username, error=str(e))
        return {"status": "error", "message": f"Failed to get profile for @{username}: {e}"}
