import uvicorn

from _platform_template.src.settings import settings  # TODO: update import


def main() -> None:
    uvicorn.run(
        "_platform_template.src.api:app",  # TODO: update module path
        host=settings.mcp_host,
        port=settings.mcp_port,
        log_level=settings.python_log_level.lower(),
    )


if __name__ == "__main__":
    main()
