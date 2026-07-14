import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import structlog
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.prebuilt import create_react_agent

from brand_advisor_agent.src.core.prompt import get_system_prompt
from brand_advisor_agent.src.core.storage import memory_saver
from brand_advisor_agent.src.settings import settings

logger = structlog.get_logger(__name__)


def _build_chat_model() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        google_api_key=settings.google_api_key,
    )


@asynccontextmanager
async def _get_checkpointer() -> AsyncIterator[BaseCheckpointSaver]:  # type: ignore[type-arg]
    if settings.use_inmemory_saver:
        yield memory_saver
    else:
        from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

        async with AsyncPostgresSaver.from_conn_string(settings.postgres_dsn) as saver:
            await saver.setup()
            yield saver


@asynccontextmanager
async def get_brand_advisor_agent() -> AsyncIterator[Any]:
    mcp_configs = settings.get_mcp_server_configs()
    platform_names = settings.get_platform_names()

    async with _get_checkpointer() as checkpointer:
        tools = []
        try:
            client = MultiServerMCPClient(mcp_configs)  # type: ignore[arg-type]
            tools = await client.get_tools()
            logger.info(
                "MCP tools loaded",
                tool_count=len(tools),
                platforms=platform_names,
            )
        except Exception as e:
            logger.warning(
                "MCP connection failed, running without tools",
                error=str(e),
                platforms=platform_names,
            )

        llm = _build_chat_model()
        agent = create_react_agent(
            model=llm,
            tools=tools,
            prompt=get_system_prompt(platform_names),
            checkpointer=checkpointer,
        )
        yield agent


def new_thread_id() -> str:
    return str(uuid.uuid4())
