from typing import Any

import structlog

from linkedin_mcp_server.src.client.linkedin_api import linkedin_client
from linkedin_mcp_server.src.settings import settings

logger = structlog.get_logger(__name__)


async def get_linkedin_recent_posts(profile_url: str = "", count: int = 10) -> dict[str, Any]:
    """Get recent LinkedIn posts with engagement metrics (reactions, comments, shares).

    Args:
        profile_url: LinkedIn profile vanity URL slug.
            Defaults to configured LINKEDIN_PROFILE_URL.
        count: Number of posts to retrieve. Defaults to 10.
    """
    profile_url = profile_url or settings.linkedin_profile_url
    try:
        data = await linkedin_client.get_posts(profile_url, count=count)
        raw_posts = data if isinstance(data, list) else data.get("data", [])

        posts = []
        for p in raw_posts[:count]:
            post_content = p.get("text", "") or p.get("commentary", "")
            total_reactions = p.get("totalReactionCount", 0) or p.get("numLikes", 0)
            posts.append({
                "post_id": p.get("urn", ""),
                "text_preview": post_content[:300] if post_content else "",
                "published_at": p.get("postedAt", "") or p.get("postedDate", ""),
                "reactions": total_reactions,
                "comments": p.get("numComments", 0),
                "shares": p.get("numShares", 0) or p.get("repostCount", 0),
                "impressions": p.get("numImpressions", 0),
            })

        return {
            "status": "success",
            "total_count": len(posts),
            "posts": posts,
            "message": f"Found {len(posts)} recent posts",
        }
    except Exception as e:
        logger.error("Failed to get LinkedIn posts", profile_url=profile_url, error=str(e))
        return {"status": "error", "message": f"Failed to get posts: {e}"}
