from enum import IntEnum


class AppExceptionCode(IntEnum):
    AGENT_ERROR = 500
    MCP_CONNECTION_ERROR = 502
    LLM_ERROR = 503
    NOT_FOUND = 404
    BAD_REQUEST = 400


class AppException(Exception):
    def __init__(
        self,
        code: AppExceptionCode = AppExceptionCode.AGENT_ERROR,
        detail: str = "An unexpected error occurred",
    ) -> None:
        self.code = code
        self.detail = detail
        super().__init__(detail)
