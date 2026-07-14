# Contributors

## How to Contribute

We welcome contributions! Here's how to get started.

### Reporting Issues

- Use [GitHub Issues](https://github.com/rp926463-arch/brand-advisor-agent/issues) for bug reports and feature requests.
- Include steps to reproduce, expected vs actual behavior, and relevant logs.

### Development Workflow

1. **Fork and clone** the repository.

2. **Create a branch** from `main`:
   ```bash
   git checkout -b feat/your-feature
   ```

3. **Set up your dev environment** — see [DEVELOPMENT.md](DEVELOPMENT.md) for prerequisites and local setup.

4. **Make your changes.** Follow the conventions below.

5. **Test locally:**
   ```bash
   make lint
   make test
   make container   # verify full stack
   ```

6. **Open a Pull Request** against `main` with a clear description of what changed and why.

### Conventions

- **Python**: Ruff for linting and formatting, mypy for type checking. All functions should have type hints.
- **TypeScript**: Follow existing patterns in `brand_advisor_ui/`. Use functional components and hooks.
- **Commits**: Use imperative mood, keep subject line under 72 characters.
  - `Fix Medium API returning 0 articles for configured user`
  - `Add YouTube MCP server with channel analytics tools`
- **Branch naming**: `feat/`, `fix/`, `docs/`, `refactor/` prefixes.

### Areas for Contribution

| Area | Description | Skill Level |
|------|-------------|-------------|
| New platform MCP servers | YouTube, GitHub, Twitter/X, Instagram | Beginner |
| UI improvements | Charts, analytics dashboard, mobile responsive | Intermediate |
| Agent capabilities | Multi-model support, RAG for content ideas | Intermediate |
| LinkedIn OAuth flow | Complete the OAuth 2.0 integration | Advanced |
| Testing | Unit tests for MCP tools, integration tests | Beginner-Intermediate |
| Documentation | Tutorials, architecture deep-dives | Beginner |

### Adding a New Platform

The fastest way to contribute is adding a new platform. Copy `_platform_template/`, implement your tools, and submit a PR. See [DEVELOPMENT.md](DEVELOPMENT.md#adding-a-new-platform-mcp-server) for the full guide.

## Project Maintainer

- **Roshan Patil** — [@rp926463-arch](https://github.com/rp926463-arch)

## Contributors

Thanks to everyone who has contributed to this project.

<!-- Add yourself here when your PR is merged -->

| Name | Contribution |
|------|-------------|
| Roshan Patil | Project creator, architecture, agent, MCP servers, UI |
