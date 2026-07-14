from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # TODO: Rename PLATFORM to your platform name (e.g., YOUTUBE_MCP_HOST)
    mcp_host: str = Field(default="localhost", alias="PLATFORM_MCP_HOST")
    mcp_port: int = Field(default=5003, alias="PLATFORM_MCP_PORT")

    # TODO: Add platform-specific settings
    api_key: str = Field(default="", alias="PLATFORM_API_KEY")

    python_log_level: str = Field(default="INFO", alias="PYTHON_LOG_LEVEL")

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()  # type: ignore[call-arg]
