from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mcp_host: str = Field(default="localhost", alias="LINKEDIN_MCP_HOST")
    mcp_port: int = Field(default=5002, alias="LINKEDIN_MCP_PORT")
    rapidapi_key: str = Field(default="", alias="RAPIDAPI_KEY")
    linkedin_profile_url: str = Field(default="", alias="LINKEDIN_PROFILE_URL")
    python_log_level: str = Field(default="INFO", alias="PYTHON_LOG_LEVEL")

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()  # type: ignore[call-arg]
