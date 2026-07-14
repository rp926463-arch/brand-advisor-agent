import json
from collections.abc import AsyncGenerator

import structlog
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

from brand_advisor_agent.src.core.agent import get_brand_advisor_agent, new_thread_id
from brand_advisor_agent.src.schema import StreamRequest

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/v1")


async def _message_generator(request: StreamRequest) -> AsyncGenerator[str, None]:
    thread_id = request.thread_id or new_thread_id()
    config = {"configurable": {"thread_id": thread_id}}

    try:
        async with get_brand_advisor_agent() as agent:
            async for event in agent.astream(
                {"messages": [HumanMessage(content=request.message)]},
                config=config,
                stream_mode="messages",
            ):
                msg, metadata = event
                if not msg.content or not hasattr(msg, "type"):
                    continue
                if msg.type not in ("ai", "AIMessageChunk"):
                    continue
                content = msg.content
                if isinstance(content, list):
                    content = "".join(
                        part.get("text", "") if isinstance(part, dict) else str(part)
                        for part in content
                    )
                if content:
                    chunk = json.dumps({
                        "type": "token",
                        "content": content,
                        "thread_id": thread_id,
                    })
                    yield f"data: {chunk}\n\n"

        done = json.dumps({"type": "done", "thread_id": thread_id})
        yield f"data: {done}\n\n"
    except Exception as e:
        logger.error("Stream error", error=str(e))
        error = json.dumps({"type": "error", "content": str(e)})
        yield f"data: {error}\n\n"


@router.post("/stream")
async def stream(request: StreamRequest) -> StreamingResponse:
    return StreamingResponse(
        _message_generator(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
