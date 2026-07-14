"""Tests for agent settings MCP config parsing."""

import json
import os
from unittest.mock import patch

from brand_advisor_agent.src.settings import Settings


def test_get_mcp_server_configs_http() -> None:
    servers = json.dumps([
        {"name": "medium", "url": "http://localhost:5001/mcp/", "transport": "streamable_http"}
    ])
    with patch.dict(os.environ, {"MCP_SERVERS": servers}, clear=False):
        s = Settings()
        configs = s.get_mcp_server_configs()
    assert "medium" in configs
    assert configs["medium"]["url"] == "http://localhost:5001/mcp/"
    assert configs["medium"]["transport"] == "streamable_http"


def test_get_mcp_server_configs_stdio() -> None:
    servers = json.dumps([{
        "name": "linkedin",
        "transport": "stdio",
        "command": "npx",
        "args": ["-y", "@pegasusheavy/linkedin-mcp"],
        "env": {"LINKEDIN_ACCESS_TOKEN": "tok123"},
    }])
    with patch.dict(os.environ, {"MCP_SERVERS": servers}, clear=False):
        s = Settings()
        configs = s.get_mcp_server_configs()
    assert "linkedin" in configs
    assert configs["linkedin"]["transport"] == "stdio"
    assert configs["linkedin"]["command"] == "npx"
    env = configs["linkedin"]["env"]
    assert isinstance(env, dict)
    assert env["LINKEDIN_ACCESS_TOKEN"] == "tok123"


def test_get_platform_names() -> None:
    servers = json.dumps([
        {"name": "medium", "url": "http://localhost:5001/mcp/"},
        {"name": "youtube", "url": "http://localhost:5003/mcp/"},
    ])
    with patch.dict(os.environ, {"MCP_SERVERS": servers}, clear=False):
        s = Settings()
        assert s.get_platform_names() == ["medium", "youtube"]


def test_postgres_dsn() -> None:
    s = Settings()
    assert s.postgres_dsn.startswith("postgresql://")
    assert "brand_advisor" in s.postgres_dsn
