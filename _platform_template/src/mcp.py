from fastmcp import FastMCP

from _platform_template.src.tools.get_profile import get_platform_profile

# TODO: Import your tools and update the class name


class PlatformMCPServer:
    def __init__(self) -> None:
        self.mcp = FastMCP("platform")  # TODO: rename to your platform
        self.mcp.tool()(get_platform_profile)
        # self.mcp.tool()(get_recent_posts)  # TODO: add more tools
