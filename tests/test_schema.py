"""Tests for Pydantic schemas."""

from brand_advisor_agent.src.schema import ChatMessage, StreamRequest, ThreadSummary


def test_stream_request_defaults() -> None:
    req = StreamRequest(message="hello")
    assert req.message == "hello"
    assert req.thread_id is None
    assert req.user_id == "roshan"
    assert req.stream_tokens is True


def test_stream_request_custom_fields() -> None:
    req = StreamRequest(
        message="hi", thread_id="t-1", user_id="alice", stream_tokens=False
    )
    assert req.thread_id == "t-1"
    assert req.user_id == "alice"
    assert req.stream_tokens is False


def test_chat_message_minimal() -> None:
    msg = ChatMessage(role="user", content="hello")
    assert msg.role == "user"
    assert msg.content == "hello"
    assert msg.tool_calls is None


def test_chat_message_with_tool_calls() -> None:
    msg = ChatMessage(
        role="assistant",
        content="Let me check.",
        tool_calls=[{"id": "tc1", "name": "get_user_profile", "args": {}}],
    )
    assert msg.tool_calls is not None
    assert len(msg.tool_calls) == 1
    assert msg.tool_calls[0]["name"] == "get_user_profile"


def test_thread_summary() -> None:
    ts = ThreadSummary(
        thread_id="t-1",
        title="My chat",
        created_at="2026-07-15T00:00:00",
        user_id="roshan",
    )
    assert ts.thread_id == "t-1"
    assert ts.title == "My chat"
