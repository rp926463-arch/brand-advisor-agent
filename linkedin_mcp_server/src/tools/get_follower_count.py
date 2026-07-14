from typing import Any

import structlog

from linkedin_mcp_server.src.client.linkedin_api import linkedin_client
from linkedin_mcp_server.src.settings import settings

logger = structlog.get_logger(__name__)


async def get_linkedin_follower_count(profile_url: str = "") -> dict[str, Any]:
    """Quick check of current LinkedIn follower and connection counts.

    Args:
        profile_url: LinkedIn profile vanity URL slug.
            Defaults to configured LINKEDIN_PROFILE_URL.
    """
    profile_url = profile_url or settings.linkedin_profile_url
    try:
        data = await linkedin_client.get_profile(profile_url)
        followers = data.get("followersCount", 0)
        connections = data.get("connectionsCount", 0)
        return {
            "status": "success",
            "profile_url": profile_url,
            "followers": followers,
            "connections": connections,
            "message": f"{profile_url} has {followers} followers and {connections}+ connections",
        }
    except Exception as e:
        logger.error("Failed to get follower count", profile_url=profile_url, error=str(e))
        return {"status": "error", "message": f"Failed to get follower count: {e}"}
