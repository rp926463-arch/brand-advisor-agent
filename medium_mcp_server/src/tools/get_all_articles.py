import asyncio

import structlog
from typing import Any

from medium_mcp_server.src.client.medium_api import medium_client
from medium_mcp_server.src.settings import settings

logger = structlog.get_logger(__name__)


async def get_all_articles(username: str = "", limit: int = 10) -> dict[str, Any]:
    """List all articles by a Medium user with basic metadata and engagement stats.

    Args:
        username: Medium username. Defaults to the configured MEDIUM_USERNAME.
        limit: Maximum number of articles to return. Defaults to 10.
    """
    username = username or settings.medium_username
    try:
        user_id = await medium_client.get_user_id(username)
        article_ids = await medium_client.get_user_articles(user_id)
        article_ids = article_ids[:limit]

        async def _fetch(aid: str) -> dict[str, Any] | None:
            try:
                return await medium_client.get_article(aid)
            except Exception as e:
                logger.warning("Skipping article", article_id=aid, error=str(e))
                return None

        raw = await asyncio.gather(*[_fetch(aid) for aid in article_ids])
        articles = []
        for a in raw:
            if a is None:
                continue
            views = a.get("views", 0)
            reads = a.get("reads", 0)
            articles.append({
                "article_id": a.get("id", ""),
                "title": a.get("title", ""),
                "published_at": a.get("published_at", ""),
                "url": a.get("url", ""),
                "claps": a.get("claps", 0),
                "voters": a.get("voters", 0),
                "views": views,
                "reads": reads,
                "read_ratio": round(reads / views, 3) if views > 0 else 0.0,
                "tags": a.get("tags", []),
                "word_count": a.get("word_count", 0),
                "reading_time": a.get("reading_time", 0),
            })

        articles.sort(key=lambda x: x.get("published_at", ""), reverse=True)
        return {
            "status": "success",
            "total_count": len(articles),
            "articles": articles,
            "message": f"Found {len(articles)} articles for @{username}",
        }
    except Exception as e:
        logger.error("Failed to get articles", username=username, error=str(e))
        return {"status": "error", "message": f"Failed to get articles: {e}"}
