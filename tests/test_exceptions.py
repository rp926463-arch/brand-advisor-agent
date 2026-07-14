"""Tests for AppException."""

from brand_advisor_agent.src.core.exceptions import AppException, AppExceptionCode


def test_default_exception() -> None:
    exc = AppException()
    assert exc.code == 500
    assert exc.detail == "An unexpected error occurred"
    assert str(exc) == "An unexpected error occurred"


def test_custom_exception() -> None:
    exc = AppException(
        code=AppExceptionCode.NOT_FOUND, detail="Thread not found"
    )
    assert exc.code == 404
    assert exc.detail == "Thread not found"


def test_exception_codes() -> None:
    assert int(AppExceptionCode.AGENT_ERROR) == 500
    assert int(AppExceptionCode.MCP_CONNECTION_ERROR) == 502
    assert int(AppExceptionCode.LLM_ERROR) == 503
    assert int(AppExceptionCode.NOT_FOUND) == 404
    assert int(AppExceptionCode.BAD_REQUEST) == 400


def test_exception_is_exception() -> None:
    exc = AppException(detail="test")
    assert isinstance(exc, Exception)
