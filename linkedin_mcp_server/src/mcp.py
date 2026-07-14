from fastmcp import FastMCP

from linkedin_mcp_server.src.tools.get_follower_count import get_linkedin_follower_count
from linkedin_mcp_server.src.tools.get_profile import get_linkedin_profile
from linkedin_mcp_server.src.tools.get_recent_posts import get_linkedin_recent_posts


class LinkedInMCPServer:
    def __init__(self) -> None:
        self.mcp = FastMCP("linkedin")
        self.mcp.tool()(get_linkedin_profile)
        self.mcp.tool()(get_linkedin_recent_posts)
        self.mcp.tool()(get_linkedin_follower_count)
