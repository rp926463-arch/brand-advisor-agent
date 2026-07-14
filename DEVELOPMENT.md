# Development Guide

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (Python package manager)
- Node.js 22+ and npm (for the UI)
- Docker or Podman (for containerized setup)
- PostgreSQL 16 (if running locally without containers)

## Repository Layout

```
brand-advisor/
├── brand_advisor_agent/      # LangGraph ReAct agent service
│   └── src/
│       ├── core/
│       │   ├── agent.py          # Agent factory, MCP client, checkpointer
│       │   ├── agent_manager.py  # Stream orchestration, SSE event emitter
│       │   ├── prompt.py         # Dynamic system prompt
│       │   ├── storage.py        # ThreadRegistry, checkpointer helpers
│       │   └── exceptions.py     # Structured error types
│       ├── routes/
│       │   ├── stream.py         # POST /v1/stream — SSE endpoint
│       │   ├── history.py        # GET  /v1/history/:threadId
│       │   └── threads.py        # GET  /v1/threads/:userId
│       ├── api.py                # FastAPI app bootstrap
│       ├── schema.py             # Pydantic models
│       └── settings.py           # Env-based configuration
├── brand_advisor_ui/         # React chat UI + Fastify BFF
│   ├── server/                   # Fastify backend-for-frontend
│   │   ├── index.ts              # Bootstrap, static file serving
│   │   ├── config.ts             # AGENT_HOST, PORT env vars
│   │   └── routes/api.ts         # Proxy to agent: /api/stream, threads, history
│   └── src/                      # React 19 + Vite 6
│       ├── context/ChatContext.tsx
│       ├── hooks/
│       │   ├── useDataStream.ts  # Core SSE stream consumer
│       │   └── useChatHistory.ts # Thread and history fetcher
│       ├── components/           # AppLayout, Sidebar, MessageBubble, etc.
│       └── pages/                # HomePage (quick actions), ChatPage
├── medium_mcp_server/        # Medium analytics via RapidAPI
├── notification_service/     # Telegram reminders (APScheduler)
├── _platform_template/       # Scaffold for adding new platforms
├── db/migrations/            # PostgreSQL schema
├── examples/                 # CLI and Streamlit clients
├── compose.yaml              # All services orchestrated
└── pyproject.toml            # Python monorepo build config
```

## Getting Started

### 1. Install container runtime

You need either **Docker** or **Podman**. The Makefile defaults to `podman compose`; if you use Docker, edit the Makefile or run `docker compose` directly.

**Docker (recommended for most setups):**

```bash
# macOS
brew install --cask docker
# then launch Docker Desktop from Applications

# Linux (Ubuntu/Fedora)
sudo dnf install docker-ce docker-compose-plugin   # Fedora
sudo apt install docker.io docker-compose-v2        # Ubuntu
sudo systemctl start docker
sudo usermod -aG docker $USER                       # run without sudo (re-login required)
```

**Podman (rootless alternative, used in Red Hat/Fedora):**

```bash
# macOS
brew install podman podman-compose
podman machine init --cpus 4 --memory 4096          # create Linux VM (first time only)
podman machine start                                 # start VM (required before every session)

# Linux (Fedora — pre-installed, just add compose)
sudo dnf install podman-compose

# Linux (Ubuntu)
sudo apt install podman podman-compose
```

> **macOS Podman note:** Podman runs containers inside a Linux VM. If you see
> `Cannot connect to Podman`, run `podman machine start` first. The VM persists
> across reboots but doesn't auto-start — you need to start it each session.

**Verify your setup:**

```bash
# Docker
docker run --rm hello-world

# Podman
podman machine start        # macOS only
podman run --rm hello-world
```

### 2. Install Python dependencies

```bash
make install
```

### 3. Install UI dependencies

```bash
make install-ui
```

### 4. Configure environment

```bash
cp .env.example .env
# Fill in API keys — see README.md for details
```

### 5. Start development

**Full stack (containers):**

```bash
# Using Podman (default in Makefile)
podman machine start        # macOS only — start the VM first
make container              # podman compose up --build

# Using Docker
docker compose up --build
```

All 5 services start: PostgreSQL, Medium MCP, Agent, UI, Notifications.
Open **http://localhost:8080** for the chat UI.

**Local development (separate terminals):**

```bash
# Terminal 1 — Database (using docker or podman)
docker run -d --name ba-postgres -p 5432:5432 \
  -e POSTGRES_USER=brand_advisor \
  -e POSTGRES_PASSWORD=brand_advisor_dev \
  -e POSTGRES_DB=brand_advisor \
  postgres:16-alpine

# Terminal 2 — Medium MCP Server
make local-medium       # :5001

# Terminal 3 — Agent
make local-agent        # :8081

# Terminal 4 — UI (Vite + Fastify BFF)
make local-ui           # Vite on :5173, BFF on :8080

# Terminal 5 (optional) — Notification service
make local-notifier
```

Open **http://localhost:5173** for the dev UI (with hot reload).

### Stopping services

```bash
# Containers
docker compose down         # or: podman compose down
make container-down         # uses podman

# Local postgres
docker rm -f ba-postgres
```

## Service Architecture

```
Browser :5173 ──► Vite (dev proxy) ──► Fastify BFF :8080 ──► Agent :8081 ──► Medium MCP :5001
                                                                          └─► LinkedIn MCP (stdio)
                                                                          └─► PostgreSQL :5432
```

In production (Docker Compose), the UI container serves both the built React SPA and the BFF on port 8080.

## Streaming Protocol

The agent uses Server-Sent Events (SSE). Three event types:

| Type | Content | Description |
|------|---------|-------------|
| `token` | `{ content: "text chunk", chunk_id: N }` | Incremental AI text |
| `message` | `{ type: "tool_call", name, args, tool_call_id }` | Tool invocation |
| `message` | `{ type: "tool_result", content, tool_call_id }` | Tool response |

Stream terminates with `data: [DONE]\n\n`.

Example:
```
data: {"type":"token","content":"Let me ","chunk_id":0,"thread_id":"abc-123"}

data: {"type":"message","content":{"type":"tool_call","name":"get_all_articles","args":{},"tool_call_id":"tc_1"},"chunk_id":1,"thread_id":"abc-123"}

data: {"type":"message","content":{"type":"tool_result","name":"get_all_articles","content":"[{...}]","tool_call_id":"tc_1"},"chunk_id":2,"thread_id":"abc-123"}

data: {"type":"token","content":"You have 6 articles...","chunk_id":3,"thread_id":"abc-123"}

data: [DONE]
```

## Adding a New Platform MCP Server

1. Copy the template:
   ```bash
   cp -r _platform_template youtube_mcp_server
   ```

2. Implement tools in `youtube_mcp_server/src/tools/` — each tool is an async function registered via `@mcp.tool()`.

3. Add to `MCP_SERVERS` in `.env`:
   ```json
   [{"name":"youtube","url":"http://youtube-mcp:5003/mcp/","transport":"streamable_http"}]
   ```

4. Add the service to `compose.yaml` using `Containerfile.mcp` with `MCP_PACKAGE: youtube_mcp_server`.

The agent auto-discovers all MCP tools at startup.

## Key Decisions and Gotchas

- **`langchain-mcp-adapters` v0.3.0+**: `MultiServerMCPClient` is no longer a context manager. Use `client = MultiServerMCPClient(configs)` then `await client.get_tools()`.
- **FastMCP lifespan**: When mounting FastMCP in a FastAPI app, pass `lifespan=mcp_app.lifespan` to the FastAPI constructor.
- **`AsyncPostgresSaver.from_conn_string()`** returns an async context manager — wrap with `async with` and call `await saver.setup()`.
- **Gemini content format**: Returns `list[dict]` with `{'type': 'text', 'text': '...'}` instead of plain strings. The agent_manager handles both formats.
- **Docker Compose `environment:` overrides `.env`**: Values set directly in `compose.yaml` take precedence over the `.env` file.
- **Containerfile `ARG` vs `ENV`**: Build-time `ARG` values aren't available at runtime. Use `ENV VAR=${ARG_VAR}` to persist.

## Code Quality

```bash
make lint       # ruff + mypy
make format     # ruff auto-fix
make test       # pytest
```

## Useful Commands

```bash
# Test agent streaming directly
curl -N -X POST http://localhost:8081/v1/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "How are my articles?", "user_id": "roshan"}'

# List threads
curl http://localhost:8081/v1/threads/roshan

# Get thread history
curl http://localhost:8081/v1/history/<thread_id>

# Rebuild a single service
docker compose up --build brand-advisor-agent

# View container logs
docker compose logs -f brand-advisor-agent
```
