from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from brand_advisor_agent.src.core.agent_manager import AgentManager
from brand_advisor_agent.src.schema import StreamRequest

router = APIRouter(prefix="/v1")
agent_manager = AgentManager()


@router.post("/stream")
async def stream(request: StreamRequest) -> StreamingResponse:
    return StreamingResponse(
        agent_manager.stream_response(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
