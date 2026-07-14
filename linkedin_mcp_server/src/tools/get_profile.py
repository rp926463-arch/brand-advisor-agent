from typing import Any

import structlog

from linkedin_mcp_server.src.client.linkedin_api import linkedin_client
from linkedin_mcp_server.src.settings import settings

logger = structlog.get_logger(__name__)


async def get_linkedin_profile(profile_url: str = "") -> dict[str, Any]:
    """Retrieve LinkedIn profile information including headline, location, and follower count.

    Args:
        profile_url: LinkedIn profile vanity URL slug.
            Defaults to configured LINKEDIN_PROFILE_URL.
    """
    profile_url = profile_url or settings.linkedin_profile_url
    try:
        data = await linkedin_client.get_profile(profile_url)
        return {
            "status": "success",
            "name": f"{data.get('firstName', '')} {data.get('lastName', '')}".strip(),
            "headline": data.get("headline", ""),
            "location": data.get("geo", {}).get("full", ""),
            "followers": data.get("followersCount", 0),
            "connections": data.get("connectionsCount", 0),
            "about": data.get("summary", ""),
            "profile_url": f"https://linkedin.com/in/{profile_url}",
            "message": f"Profile for {profile_url}",
        }
    except Exception as e:
        logger.error("Failed to get LinkedIn profile", profile_url=profile_url, error=str(e))
        return {"status": "error", "message": f"Failed to get profile: {e}"}
