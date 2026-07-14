from pydantic import BaseModel, Field


class StreamRequest(BaseModel):
    message: str = Field(description="User message to the brand advisor")
    thread_id: str | None = Field(default=None, description="Conversation thread ID")
    user_id: str = Field(default="roshan", description="User identifier")


class ChatMessage(BaseModel):
    role: str
    content: str
    tool_calls: list[dict] | None = None  # type: ignore[type-arg]
