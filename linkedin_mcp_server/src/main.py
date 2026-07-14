import uvicorn

from linkedin_mcp_server.src.settings import settings


def main() -> None:
    uvicorn.run(
        "linkedin_mcp_server.src.api:app",
        host=settings.mcp_host,
        port=settings.mcp_port,
        log_level=settings.python_log_level.lower(),
    )


if __name__ == "__main__":
    main()
