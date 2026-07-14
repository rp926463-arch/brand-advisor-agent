# Brand Advisor Agent

AI-powered personal brand growth system that monitors your LinkedIn and Medium presence, suggests content, drafts posts, and sends timely reminders — all through a pluggable MCP architecture that anyone can extend with new platforms.

## Architecture

```
┌──────────────────────┐
│   Brand Advisor UI    │ :8080
│  React 19 + Fastify  │
│  (Chat, Tool Cards)  │
└─────────┬────────────┘
          │ /api/* proxy
          v
┌──────────────────────┐      MCP (HTTP)       ┌──────────────────┐
│  Brand Advisor Agent  │─────────────────────►│ Medium MCP Server │ :5001
│  (LangGraph + Gemini) │                       │ (FastMCP)         │
│  Port 8081            │                       └────────┬──────────┘
│                       │                                │ RapidAPI
│  ┌─────────────────┐  │                                v
│  │  linkedin-mcp   │  │                    Unofficial Medium API
│  │  (stdio, npx)   │  │
│  └─────────────────┘  │
└─────────┬─────────────┘
          │ PostgreSQL
          v
┌──────────────────────┐     ┌──────────────────┐
│     PostgreSQL        │     │ Notification Svc  │
│  - checkpoints        │     │ APScheduler +     │
│  - metrics_snapshots  │     │ Telegram Bot API  │
│  - article_metrics    │     └──────────────────┘
│  - content_calendar   │
└──────────────────────┘
```

Five services orchestrated by Docker Compose:

| Service | Port | Purpose |
|---------|------|---------|
| **Brand Advisor UI** | 8080 | React chat interface with Fastify BFF — streaming messages, tool call visualization, thread history |
| **Brand Advisor Agent** | 8081 | LangGraph ReAct agent with Gemini, SSE streaming. Runs [linkedin-mcp](https://github.com/quinnjr/linkedin-mcp) as stdio subprocess for LinkedIn access via official API. |
| **Medium MCP Server** | 5001 | 4 MCP tools for Medium analytics via RapidAPI |
| **Notification Service** | — | Telegram reminders (daily post/engage, weekly report) |
| **PostgreSQL** | 5432 | Conversation checkpoints + metrics tracking |

## Quick Start

### Prerequisites

- Python 3.12+, [uv](https://docs.astral.sh/uv/)
- Node.js 22+, npm
- Docker ([install](https://docs.docker.com/get-docker/)) or Podman ([install](https://podman.io/docs/installation))
  - **macOS Podman users:** run `podman machine start` before `make container`

### 1. Clone and install

```bash
git clone https://github.com/rp926463-arch/brand-advisor-agent.git
cd brand-advisor-agent
make install       # Python dependencies
make install-ui    # UI dependencies
```

### 2. Configure API keys

```bash
cp .env.example .env
```

Edit `.env` and fill in:

| Key | Where to get it |
|-----|----------------|
| `GOOGLE_API_KEY` | [Google AI Studio](https://aistudio.google.com) |
| `RAPIDAPI_KEY` | [RapidAPI](https://rapidapi.com) — subscribe to [Medium API](https://rapidapi.com/nishujain199719-vgIfuFHZxVZ/api/medium2) (free tier) |
| `LINKEDIN_CLIENT_ID` | Create app at [linkedin.com/developers](https://linkedin.com/developers/) — request "Sign In with LinkedIn using OpenID Connect" and "Share on LinkedIn" products |
| `LINKEDIN_CLIENT_SECRET` | From the same LinkedIn Developer app |
| `TELEGRAM_BOT_TOKEN` | Create a bot via [@BotFather](https://t.me/BotFather) on Telegram |
| `TELEGRAM_CHAT_ID` | Send a message to your bot, then visit `https://api.telegram.org/bot<TOKEN>/getUpdates` |

### 3. Run

**Option A — Docker Compose (recommended)**

```bash
# Docker
docker compose up --build

# Podman (start the VM first on macOS)
podman machine start        # macOS only
make container              # podman compose up --build
```

Open **http://localhost:8080** to use the chat UI.

**Option B — Run services locally**

```bash
# Terminal 1 — Medium MCP server
make local-medium       # :5001

# Terminal 2 — Agent
make local-agent        # :8081

# Terminal 3 — UI (Vite + Fastify BFF)
make local-ui           # Vite on :5173, BFF on :8080

# Terminal 4 (optional) — Notification service
make local-notifier
```

Open **http://localhost:5173** for the dev UI.

### 4. Chat with your advisor

The UI provides quick-action buttons for common tasks, or type any question. You can also use the CLI or API directly:

```bash
# CLI client
uv run python examples/client_python.py

# Direct API call
curl -N -X POST http://localhost:8081/v1/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "How are my Medium articles performing?", "user_id": "roshan"}'
```

## What the Agent Can Do

| Ask it to... | What happens |
|-------------|-------------|
| "Give me a performance review" | Fetches real metrics from Medium + LinkedIn, analyzes trends, gives action items |
| "Suggest content ideas for this week" | Checks existing articles to avoid repeats, suggests topics aligned to your brand pillars |
| "Draft a LinkedIn post about Spark tuning" | Writes a hook-story-insight post under 1300 chars with hashtags |
| "How's my Medium follower growth?" | Pulls current follower count and compares with tracked history |
| "What's trending in data engineering?" | Searches platform data for high-performing content in your niche |

## MCP Tools

### Medium MCP Server

| Tool | Description |
|------|------------|
| `get_user_profile` | Followers, bio, membership status |
| `get_all_articles` | List articles with claps, views, reads, tags |
| `get_article_stats` | Deep stats for a single article |
| `get_follower_count` | Quick follower/following check |

### LinkedIn ([quinnjr/linkedin-mcp](https://github.com/quinnjr/linkedin-mcp))

Uses LinkedIn's official API via OAuth 2.0. Runs as stdio subprocess inside the agent.

| Tool | Description |
|------|------------|
| `get_linkedin_profile` | Full profile data |
| `get_linkedin_posts` | Posts with engagement metrics |
| `get_linkedin_connections` | Network connections |
| `share_linkedin_post` | Create new LinkedIn posts |
| `search_linkedin_people` | Find professionals by keyword |
| + 13 profile management tools | Skills, positions, education, certifications |

## Notifications

The notification service sends Telegram messages on a schedule (IST):

| When | What |
|------|------|
| Weekdays 7:30 AM | Post reminder with today's content pillar |
| Weekdays 12:30 PM | Engagement reminder (comment on 5 posts) |
| Saturday 10:00 AM | Weekly metrics report |
| Daily 11:55 PM | Automated metrics snapshot to database |

## Adding a New Platform

The architecture is designed so new platforms (YouTube, Instagram, GitHub, Twitter/X) can be added without touching agent code.

### Steps

1. **Copy the template**
   ```bash
   cp -r _platform_template youtube_mcp_server
   ```

2. **Implement your tools** in `youtube_mcp_server/src/tools/` — each tool is an async function returning `{"status": "success", ...}`

3. **Register with the agent** — add to `MCP_SERVERS` in `.env`:
   ```
   MCP_SERVERS=[...,{"name":"youtube","url":"http://youtube-mcp:5003/mcp/"}]
   ```

4. **Add to compose.yaml**:
   ```yaml
   youtube-mcp-server:
     build:
       context: .
       dockerfile: Containerfile.mcp
       args:
         MCP_PACKAGE: youtube_mcp_server
     env_file: .env
     ports:
       - "5003:5003"
   ```

That's it. The agent auto-discovers all tools via MCP protocol and the system prompt dynamically adapts.

See [`_platform_template/README.md`](_platform_template/README.md) for the full step-by-step guide.

## Project Structure

```
brand-advisor/
├── brand_advisor_agent/       # LangGraph ReAct agent service
│   └── src/
│       ├── core/
│       │   ├── agent.py           # Agent factory, MCP client, checkpointer
│       │   ├── agent_manager.py   # Stream orchestration, SSE emitter
│       │   ├── prompt.py          # Dynamic system prompt
│       │   ├── storage.py         # ThreadRegistry, checkpointer helpers
│       │   └── exceptions.py      # Structured error types
│       └── routes/
│           ├── stream.py          # POST /v1/stream
│           ├── history.py         # GET  /v1/history/:threadId
│           └── threads.py         # GET  /v1/threads/:userId
├── brand_advisor_ui/          # React chat UI + Fastify BFF
│   ├── server/                    # BFF — proxies to agent backend
│   └── src/
│       ├── components/            # AppLayout, Sidebar, MessageBubble, etc.
│       ├── hooks/                 # useDataStream (SSE), useChatHistory
│       ├── context/               # ChatContext (useReducer state)
│       └── pages/                 # HomePage, ChatPage
├── medium_mcp_server/         # Medium analytics MCP server
│   └── src/
│       ├── client/                # RapidAPI client wrapper
│       └── tools/                 # 4 MCP tools
├── notification_service/      # Telegram bot + APScheduler
├── _platform_template/        # Copy this to add a new platform
├── db/migrations/             # PostgreSQL schema
├── examples/                  # CLI client + Streamlit UI
├── compose.yaml               # All 5 services
└── pyproject.toml             # Python monorepo build config
```

## Configuration

All config is via environment variables (see [`.env.example`](.env.example)):

| Variable | Default | Description |
|----------|---------|-------------|
| `GOOGLE_API_KEY` | — | Gemini API key |
| `LLM_MODEL` | `gemini-3.1-flash-lite-preview` | Gemini model ID |
| `MCP_SERVERS` | Medium + LinkedIn | JSON array of `{"name", "url"}` for platform MCP servers |
| `RAPIDAPI_KEY` | — | Shared key for Medium and LinkedIn APIs |
| `MEDIUM_USERNAME` | — | Your Medium username |
| `LINKEDIN_PROFILE_URL` | — | Your LinkedIn vanity URL slug |
| `TELEGRAM_BOT_TOKEN` | — | Telegram bot token |
| `TELEGRAM_CHAT_ID` | — | Your Telegram chat ID |
| `USE_INMEMORY_SAVER` | `true` | Set `false` for PostgreSQL persistence |

## Tech Stack

- **Agent:** [LangGraph](https://github.com/langchain-ai/langgraph) + [Gemini](https://ai.google.dev/)
- **MCP:** [FastMCP](https://github.com/jlowin/fastmcp) + [langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters)
- **Agent API:** [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/)
- **UI:** React 19 + Vite 6 + TypeScript + Tailwind CSS
- **BFF:** [Fastify](https://fastify.dev/) 5
- **Notifications:** [APScheduler](https://apscheduler.readthedocs.io/) + Telegram Bot API
- **Database:** PostgreSQL 16
- **Build:** [Hatchling](https://hatch.pypa.io/) + [uv](https://docs.astral.sh/uv/) (Python), npm (UI)

## Documentation

- [DEVELOPMENT.md](DEVELOPMENT.md) — Local setup, architecture details, streaming protocol, gotchas
- [CONTRIBUTORS.md](CONTRIBUTORS.md) — How to contribute, conventions, areas for contribution

## License

Apache 2.0
