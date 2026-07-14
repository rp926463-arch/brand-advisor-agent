import structlog
from fastapi import APIRouter

from brand_advisor_agent.src.core.storage import thread_registry
from brand_advisor_agent.src.schema import ThreadSummary

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/v1")


@router.get("/threads/{user_id}")
async def list_threads(user_id: str) -> list[ThreadSummary]:
    return thread_registry.list_threads(user_id)
