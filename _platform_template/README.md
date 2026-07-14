# Adding a New Platform

Follow these steps to add a new social platform (e.g., YouTube, Instagram, GitHub).

## 1. Copy this template

```bash
cp -r _platform_template youtube_mcp_server
```

## 2. Rename and implement

Replace `{{platform}}` with your platform name in all files:

```
youtube_mcp_server/
├── __init__.py
├── src/
│   ├── __init__.py
│   ├── main.py              # Entry point (update module name)
│   ├── api.py                # FastAPI app (update title)
│   ├── mcp.py                # Register your tools here
│   ├── settings.py           # Platform-specific config (API keys, usernames)
│   ├── client/
│   │   ├── __init__.py
│   │   └── youtube_api.py    # API client for the platform
│   └── tools/
│       ├── __init__.py
│       ├── get_channel_stats.py
│       ├── get_recent_videos.py
│       └── get_video_analytics.py
```

## 3. Tool conventions

Every tool must:
- Be an `async def` function with type hints
- Have a docstring (used by the LLM to decide when to call it)
- Return `Dict[str, Any]` with at least `status` and `message` keys
- Never raise exceptions — catch and return `{"status": "error", "message": "..."}`

```python
async def get_channel_stats(channel_id: str = "") -> dict[str, Any]:
    """Get YouTube channel statistics including subscribers, views, and video count."""
    try:
        data = await youtube_client.get_channel(channel_id)
        return {
            "status": "success",
            "subscribers": data["subscriberCount"],
            "total_views": data["viewCount"],
            "message": f"Channel has {data['subscriberCount']} subscribers",
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed: {e}"}
```

## 4. Register in pyproject.toml

Add your package to the wheel build targets:

```toml
[tool.hatch.build.targets.wheel]
packages = [
    "brand_advisor_agent",
    "medium_mcp_server",
    "linkedin_mcp_server",
    "youtube_mcp_server",      # <-- add this
    "notification_service",
]
```

## 5. Add to compose.yaml

```yaml
  youtube-mcp-server:
    build:
      context: .
      dockerfile: Containerfile.mcp
      args:
        MCP_PACKAGE: youtube_mcp_server
    env_file: .env
    environment:
      YOUTUBE_MCP_HOST: "0.0.0.0"
      YOUTUBE_MCP_PORT: "5003"
    ports:
      - "5003:5003"
    depends_on:
      postgres:
        condition: service_healthy
```

## 6. Register with the agent

Update `MCP_SERVERS` in `.env` to include the new platform:

```
MCP_SERVERS=[{"name":"medium","url":"http://medium-mcp-server:5001/mcp/"},{"name":"linkedin","url":"http://linkedin-mcp-server:5002/mcp/"},{"name":"youtube","url":"http://youtube-mcp-server:5003/mcp/"}]
```

The agent auto-discovers all tools from connected MCP servers. No agent code changes needed.

## 7. (Optional) Add prompt hints

To give the agent platform-specific strategy tips, add entries to
`brand_advisor_agent/src/core/prompt.py`:

```python
PLATFORM_TOOL_HINTS["youtube"] = "**YouTube:** get_channel_stats, get_recent_videos, ..."
PLATFORM_STRATEGY_HINTS["youtube"] = "- YouTube: consistent weekly schedule\n- ..."
```

## 8. (Optional) Add to notification service

Update `notification_service/scheduler.py` to include the new platform in weekly reports
and `metrics_collector.py` to snapshot its metrics.

## That's it!

The architecture is designed so that:
- Each platform is an independent MCP server (own process, own API keys)
- The agent discovers tools dynamically via MCP protocol
- The system prompt adapts to whichever platforms are configured
- No changes to agent code required for new platforms
