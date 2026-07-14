import json

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    agent_host: str = Field(default="localhost", alias="AGENT_HOST")
    agent_port: int = Field(default=8081, alias="AGENT_PORT")

    # LLM — Gemini Pro
    google_api_key: str = Field(default="", alias="GOOGLE_API_KEY")
    llm_model: str = Field(default="gemini-2.5-flash", alias="LLM_MODEL")
    llm_temperature: float = Field(default=0.3, alias="LLM_TEMPERATURE")

    # Platform MCP servers — JSON string: [{"name": "medium", "url": "http://..."}]
    # Each entry becomes a connection in MultiServerMCPClient.
    # To add a new platform, just append to this list and deploy its MCP server.
    mcp_servers: str = Field(
        default='[{"name":"medium","url":"http://localhost:5001/mcp/"},{"name":"linkedin","url":"http://localhost:5002/mcp/"}]',
        alias="MCP_SERVERS",
    )

    postgres_user: str = Field(default="brand_advisor", alias="POSTGRES_USER")
    postgres_password: str = Field(default="brand_advisor_dev", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="brand_advisor", alias="POSTGRES_DB")
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")

    use_inmemory_saver: bool = Field(default=True, alias="USE_INMEMORY_SAVER")
    python_log_level: str = Field(default="INFO", alias="PYTHON_LOG_LEVEL")

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    def get_mcp_server_configs(self) -> dict[str, dict[str, str]]:
        """Parse MCP_SERVERS JSON into MultiServerMCPClient config dict."""
        servers = json.loads(self.mcp_servers)
        return {
            s["name"]: {"url": s["url"], "transport": "streamable_http"}
            for s in servers
        }

    def get_platform_names(self) -> list[str]:
        """Return list of configured platform names (e.g. ['medium', 'linkedin'])."""
        servers = json.loads(self.mcp_servers)
        return [s["name"] for s in servers]

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()  # type: ignore[call-arg]
