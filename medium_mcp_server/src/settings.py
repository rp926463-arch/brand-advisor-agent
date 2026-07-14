from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mcp_host: str = Field(default="localhost", alias="MEDIUM_MCP_HOST")
    mcp_port: int = Field(default=5001, alias="MEDIUM_MCP_PORT")
    rapidapi_key: str = Field(default="", alias="RAPIDAPI_KEY")
    medium_username: str = Field(default="", alias="MEDIUM_USERNAME")
    python_log_level: str = Field(default="INFO", alias="PYTHON_LOG_LEVEL")

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()  # type: ignore[call-arg]
