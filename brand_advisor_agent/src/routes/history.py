from fastapi import APIRouter

router = APIRouter(prefix="/v1")


@router.get("/history/{thread_id}")
async def get_history(thread_id: str) -> dict[str, str]:
    return {"thread_id": thread_id, "message": "History endpoint — coming soon"}
