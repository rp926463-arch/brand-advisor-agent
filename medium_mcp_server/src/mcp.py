from fastmcp import FastMCP

from medium_mcp_server.src.tools.get_all_articles import get_all_articles
from medium_mcp_server.src.tools.get_article_stats import get_article_stats
from medium_mcp_server.src.tools.get_follower_count import get_follower_count
from medium_mcp_server.src.tools.get_user_profile import get_user_profile


class MediumMCPServer:
    def __init__(self) -> None:
        self.mcp = FastMCP("medium")
        self.mcp.tool()(get_user_profile)
        self.mcp.tool()(get_all_articles)
        self.mcp.tool()(get_article_stats)
        self.mcp.tool()(get_follower_count)
