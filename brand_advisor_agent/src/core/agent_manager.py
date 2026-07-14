import json
import uuid
from collections.abc import AsyncGenerator
from typing import Any

import structlog
from langchain_core.messages import HumanMessage

from brand_advisor_agent.src.core.agent import get_brand_advisor_agent
from brand_advisor_agent.src.core.storage import thread_registry
from brand_advisor_agent.src.schema import StreamRequest

logger = structlog.get_logger(__name__)


class AgentManager:
    async def stream_response(self, request: StreamRequest) -> AsyncGenerator[str, None]:
        thread_id = request.thread_id or str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        chunk_id = 0

        thread_registry.register(thread_id, request.user_id, request.message[:60])

        try:
            async with get_brand_advisor_agent() as agent:
                async for event in agent.astream_events(
                    {"messages": [HumanMessage(content=request.message)]},
                    config=config,
                    version="v2",
                ):
                    kind = event.get("event", "")

                    if kind == "on_chat_model_stream":
                        chunk = event.get("data", {}).get("chunk")
                        if chunk is None:
                            continue
                        content = chunk.content
                        if isinstance(content, list):
                            text = "".join(
                                p.get("text", "") if isinstance(p, dict) else str(p)
                                for p in content
                            )
                        else:
                            text = content or ""

                        if not text:
                            continue

                        if chunk.tool_call_chunks:
                            continue

                        chunk_id += 1
                        yield self._format_event(
                            "token", text, chunk_id, thread_id
                        )

                    elif kind == "on_tool_start":
                        tool_name = event.get("name", "unknown")
                        tool_input = event.get("data", {}).get("input", {})
                        run_id = event.get("run_id", "")
                        chunk_id += 1
                        yield self._format_event(
                            "message",
                            {
                                "type": "tool_call",
                                "tool_call_id": run_id,
                                "name": tool_name,
                                "args": _safe_serialize(tool_input),
                            },
                            chunk_id,
                            thread_id,
                        )

                    elif kind == "on_tool_end":
                        tool_name = event.get("name", "unknown")
                        run_id = event.get("run_id", "")
                        output = event.get("data", {}).get("output")
                        result_text = ""
                        if output is not None:
                            if hasattr(output, "content"):
                                result_text = str(output.content)
                            else:
                                result_text = str(output)
                        chunk_id += 1
                        yield self._format_event(
                            "message",
                            {
                                "type": "tool_result",
                                "tool_call_id": run_id,
                                "name": tool_name,
                                "content": result_text[:2000],
                            },
                            chunk_id,
                            thread_id,
                        )

        except Exception as e:
            logger.error("Stream error", error=str(e))
            chunk_id += 1
            yield self._format_event(
                "error", {"message": str(e)}, chunk_id, thread_id
            )

        yield "data: [DONE]\n\n"

    def _format_event(
        self,
        event_type: str,
        content: Any,
        chunk_id: int,
        thread_id: str,
    ) -> str:
        payload = json.dumps({
            "type": event_type,
            "content": content,
            "chunk_id": chunk_id,
            "thread_id": thread_id,
        })
        return f"data: {payload}\n\n"


def _safe_serialize(obj: Any) -> Any:
    try:
        json.dumps(obj)
        return obj
    except (TypeError, ValueError):
        return str(obj)
