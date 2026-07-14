import uvicorn

from brand_advisor_agent.src.settings import settings


def main() -> None:
    uvicorn.run(
        "brand_advisor_agent.src.api:app",
        host=settings.agent_host,
        port=settings.agent_port,
        log_level=settings.python_log_level.lower(),
    )


if __name__ == "__main__":
    main()
