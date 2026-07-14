from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from medium_mcp_server.src.mcp import MediumMCPServer

server = MediumMCPServer()
mcp_app = server.mcp.http_app(path="/mcp")

app = FastAPI(title="Medium MCP Server", lifespan=mcp_app.lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "healthy", "service": "Medium MCP Server"}


app.mount("/", mcp_app)
