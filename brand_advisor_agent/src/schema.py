from typing import Any, Literal

from pydantic import BaseModel, Field


class StreamRequest(BaseModel):
    message: str = Field(description="User message to the brand advisor")
    thread_id: str | None = Field(default=None, description="Conversation thread ID")
    user_id: str = Field(default="roshan", description="User identifier")
    stream_tokens: bool = Field(default=True, description="Whether to stream tokens")


class ChatMessage(BaseModel):
    role: str
    content: str
    tool_calls: list[dict[str, Any]] | None = None


class ThreadSummary(BaseModel):
    thread_id: str
    title: str
    created_at: str
    user_id: str
