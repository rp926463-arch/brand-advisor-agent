from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str = Field(default="", alias="TELEGRAM_CHAT_ID")

    postgres_user: str = Field(default="brand_advisor", alias="POSTGRES_USER")
    postgres_password: str = Field(default="brand_advisor_dev", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="brand_advisor", alias="POSTGRES_DB")
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")

    medium_mcp_url: str = Field(
        default="http://localhost:5001/mcp/", alias="MEDIUM_MCP_SERVER_URL"
    )
    linkedin_mcp_url: str = Field(
        default="http://localhost:5002/mcp/", alias="LINKEDIN_MCP_SERVER_URL"
    )

    python_log_level: str = Field(default="INFO", alias="PYTHON_LOG_LEVEL")

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()  # type: ignore[call-arg]
