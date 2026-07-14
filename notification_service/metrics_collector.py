import json
from datetime import date

import httpx
import psycopg
import structlog

from notification_service.settings import settings

logger = structlog.get_logger(__name__)


async def _call_mcp_tool(server_url: str, tool_name: str, args: dict) -> dict | None:  # type: ignore[type-arg]
    """Call an MCP tool via the server's HTTP endpoint."""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                server_url,
                json={
                    "jsonrpc": "2.0",
                    "method": "tools/call",
                    "params": {"name": tool_name, "arguments": args},
                    "id": 1,
                },
            )
            resp.raise_for_status()
            result = resp.json()
            if "result" in result:
                content = result["result"].get("content", [])
                if content and isinstance(content[0], dict):
                    text = content[0].get("text", "{}")
                    return json.loads(text)
            return None
    except Exception as e:
        logger.error("MCP tool call failed", tool=tool_name, error=str(e))
        return None


async def snapshot_metrics() -> dict[str, dict]:  # type: ignore[type-arg]
    """Fetch metrics from both platforms and store daily snapshots."""
    today = date.today().isoformat()
    results: dict[str, dict] = {}  # type: ignore[type-arg]

    medium_profile = await _call_mcp_tool(
        settings.medium_mcp_url, "get_user_profile", {}
    )
    if medium_profile and medium_profile.get("status") == "success":
        results["medium"] = medium_profile

    linkedin_profile = await _call_mcp_tool(
        settings.linkedin_mcp_url, "get_linkedin_follower_count", {}
    )
    if linkedin_profile and linkedin_profile.get("status") == "success":
        results["linkedin"] = linkedin_profile

    try:
        with psycopg.connect(settings.postgres_dsn) as conn:
            with conn.cursor() as cur:
                if "medium" in results:
                    cur.execute(
                        """INSERT INTO metrics_snapshots
                           (snapshot_date, platform, total_followers, raw_data)
                           VALUES (%s, 'medium', %s, %s)
                           ON CONFLICT (snapshot_date, platform) DO UPDATE
                           SET total_followers = EXCLUDED.total_followers,
                               raw_data = EXCLUDED.raw_data""",
                        (
                            today,
                            results["medium"].get("followers_count", 0),
                            json.dumps(results["medium"]),
                        ),
                    )
                if "linkedin" in results:
                    cur.execute(
                        """INSERT INTO metrics_snapshots
                           (snapshot_date, platform, total_followers, raw_data)
                           VALUES (%s, 'linkedin', %s, %s)
                           ON CONFLICT (snapshot_date, platform) DO UPDATE
                           SET total_followers = EXCLUDED.total_followers,
                               raw_data = EXCLUDED.raw_data""",
                        (
                            today,
                            results["linkedin"].get("followers", 0),
                            json.dumps(results["linkedin"]),
                        ),
                    )
                conn.commit()
        logger.info("Metrics snapshot saved", date=today, platforms=list(results.keys()))
    except Exception as e:
        logger.error("Failed to save metrics snapshot", error=str(e))

    return results
