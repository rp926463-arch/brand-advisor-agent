from typing import Any

import structlog

from medium_mcp_server.src.client.medium_api import medium_client

logger = structlog.get_logger(__name__)


async def get_article_stats(article_id: str) -> dict[str, Any]:
    """Get detailed stats for a specific Medium article including claps, views, and reads.

    Args:
        article_id: The Medium article ID.
    """
    try:
        article = await medium_client.get_article(article_id)
        views = article.get("views", 0)
        reads = article.get("reads", 0)
        return {
            "status": "success",
            "article_id": article_id,
            "title": article.get("title", ""),
            "subtitle": article.get("subtitle"),
            "claps": article.get("claps", 0),
            "voters": article.get("voters", 0),
            "views": views,
            "reads": reads,
            "read_ratio": round(reads / views, 3) if views > 0 else 0.0,
            "responses_count": article.get("responses_count", 0),
            "word_count": article.get("word_count", 0),
            "reading_time": article.get("reading_time", 0),
            "tags": article.get("tags", []),
            "published_at": article.get("published_at", ""),
            "url": article.get("url", ""),
            "is_locked": article.get("is_locked", False),
            "message": f"Stats for '{article.get('title', article_id)}'",
        }
    except Exception as e:
        logger.error("Failed to get article stats", article_id=article_id, error=str(e))
        return {"status": "error", "message": f"Failed to get article stats: {e}"}
