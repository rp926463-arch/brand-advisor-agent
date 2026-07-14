from typing import Any, cast

import structlog
from fastapi import APIRouter
from langchain_core.runnables import RunnableConfig

from brand_advisor_agent.src.core.storage import memory_saver
from brand_advisor_agent.src.schema import ChatMessage
from brand_advisor_agent.src.settings import settings

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/v1")


@router.get("/history/{thread_id}")
async def get_history(thread_id: str) -> list[ChatMessage]:
    config = {"configurable": {"thread_id": thread_id}}

    if settings.use_inmemory_saver:
        return await _get_inmemory_history(config)

    return await _get_postgres_history(thread_id)


async def _get_inmemory_history(config: dict[str, Any]) -> list[ChatMessage]:
    try:
        checkpoint_tuple = await memory_saver.aget_tuple(cast(RunnableConfig, config))
        if checkpoint_tuple is None:
            return []
        checkpoint = checkpoint_tuple.checkpoint
        messages = checkpoint.get("channel_values", {}).get("messages", [])
        return _convert_messages(messages)
    except Exception as e:
        logger.warning("Failed to load in-memory history", error=str(e))
        return []


async def _get_postgres_history(thread_id: str) -> list[ChatMessage]:
    try:
        from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

        async with AsyncPostgresSaver.from_conn_string(settings.postgres_dsn) as saver:
            await saver.setup()
            pg_config = {"configurable": {"thread_id": thread_id}}
            checkpoint_tuple = await saver.aget_tuple(cast(RunnableConfig, pg_config))
            if checkpoint_tuple is None:
                return []
            checkpoint = checkpoint_tuple.checkpoint
            messages = checkpoint.get("channel_values", {}).get("messages", [])
            return _convert_messages(messages)
    except Exception as e:
        logger.warning("Failed to load postgres history", error=str(e))
        return []


def _convert_messages(messages: list[Any]) -> list[ChatMessage]:
    result = []
    for msg in messages:
        role = getattr(msg, "type", "unknown")
        if role == "human":
            role = "user"
        elif role in ("ai", "AIMessageChunk"):
            role = "assistant"

        content = msg.content if hasattr(msg, "content") else str(msg)
        if isinstance(content, list):
            content = "".join(
                p.get("text", "") if isinstance(p, dict) else str(p) for p in content
            )

        tool_calls = None
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            tool_calls = [
                {
                    "id": tc.get("id", ""),
                    "name": tc.get("name", ""),
                    "args": tc.get("args", {}),
                }
                for tc in msg.tool_calls
            ]

        if role == "tool":
            tool_calls = [{
                "id": getattr(msg, "tool_call_id", ""),
                "name": getattr(msg, "name", ""),
                "result": content,
            }]

        result.append(ChatMessage(role=role, content=content, tool_calls=tool_calls))
    return result
