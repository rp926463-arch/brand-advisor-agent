.PHONY: install local test lint format container clean

install:
	uv sync --all-groups
	@echo "Installed. Copy .env.example to .env and fill in your keys."

local-medium:
	uv run python -m medium_mcp_server.src.main

local-linkedin:
	uv run python -m linkedin_mcp_server.src.main

local-agent:
	uv run python -m brand_advisor_agent.src.main

local-notifier:
	uv run python -m notification_service.main

install-ui:
	cd brand_advisor_ui && npm install

local-ui:
	cd brand_advisor_ui && npm run dev

container:
	podman compose up --build

container-down:
	podman compose down

test:
	uv run pytest tests/ -v

lint:
	uv run ruff check .
	uv run mypy .

format:
	uv run ruff format .
	uv run ruff check --fix .

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf dist/ *.egg-info/ .ruff_cache/ .mypy_cache/ .pytest_cache/
