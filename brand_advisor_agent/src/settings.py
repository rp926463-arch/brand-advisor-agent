import json
import os

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    agent_host: str = Field(default="localhost", alias="AGENT_HOST")
    agent_port: int = Field(default=8081, alias="AGENT_PORT")

    # LLM — Gemini Pro
    google_api_key: str = Field(default="", alias="GOOGLE_API_KEY")
    llm_model: str = Field(default="gemini-3.1-flash-lite-preview", alias="LLM_MODEL")
    llm_temperature: float = Field(default=0.3, alias="LLM_TEMPERATURE")

    # Platform MCP servers — JSON array supporting two transport types:
    #
    # HTTP (for custom FastMCP servers like Medium):
    #   {"name":"medium", "url":"http://...", "transport":"streamable_http"}
    #
    # Stdio (for npm/CLI-based MCP servers like quinnjr/linkedin-mcp):
    #   {"name":"linkedin", "transport":"stdio",
    #    "command":"npx", "args":["-y","@pegasusheavy/linkedin-mcp"],
    #    "env":{"LINKEDIN_ACCESS_TOKEN":"..."}}
    #
    # To add a new platform, append to this list and deploy its MCP server.
    mcp_servers: str = Field(
        default='[{"name":"medium","url":"http://localhost:5001/mcp/","transport":"streamable_http"}]',
        alias="MCP_SERVERS",
    )

    # LinkedIn (quinnjr/linkedin-mcp) — used to build the stdio config
    linkedin_client_id: str = Field(default="", alias="LINKEDIN_CLIENT_ID")
    linkedin_client_secret: str = Field(default="", alias="LINKEDIN_CLIENT_SECRET")
    linkedin_access_token: str = Field(default="", alias="LINKEDIN_ACCESS_TOKEN")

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

    def get_mcp_server_configs(self) -> dict[str, dict[str, object]]:
        """Parse MCP_SERVERS JSON into MultiServerMCPClient config dict.

        Supports two transport types:
        - "streamable_http": connects to an HTTP MCP server (url required)
        - "stdio": spawns a CLI MCP server as a subprocess (command required)
        """
        servers = json.loads(self.mcp_servers)
        configs: dict[str, dict[str, object]] = {}

        for s in servers:
            name = s["name"]
            transport = s.get("transport", "streamable_http")

            if transport == "stdio":
                env = dict(os.environ)
                env.update(s.get("env", {}))
                configs[name] = {
                    "command": s["command"],
                    "args": s.get("args", []),
                    "transport": "stdio",
                    "env": env,
                }
            else:
                configs[name] = {
                    "url": s["url"],
                    "transport": "streamable_http",
                }

        return configs

    def get_platform_names(self) -> list[str]:
        """Return list of configured platform names."""
        servers = json.loads(self.mcp_servers)
        return [s["name"] for s in servers]

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()  # type: ignore[call-arg]
