# Development

Guide to the PEON codebase: architecture, components, and contributing.

## Repository Layout

PEON is developed as a monorepo at
[github.com/the-peon-project/peon](https://github.com/the-peon-project/peon):

| Path | Contents |
|------|----------|
| `services/orc` | Orchestrator — the core API service (Python, FastAPI) |
| `services/webui` | Web dashboard (FastAPI backend, React frontend) |
| `services/bot-discord` | Discord bot (Python, discord.py v2) |
| `cli` | Host administration CLI (Bash) |
| `warplans` | Game server recipes |
| `wartable` | Shared container images and tooling |
| `docs` | This documentation (built with Zensical) |

## Architecture

![PEON Architecture](../images/diagrams/architecture_master.png)

Every game server operation goes through the orchestrator's REST API. The
Discord bot, web dashboard and CLI are clients of that API; the
orchestrator drives Docker to create and manage game server containers,
built on War Table images from War Plan recipes.

Component pages:

- [Architecture overview](00_peon.md)
- [Orchestrator](01_orchestrator.md)
- [War Table](02_wartable.md)
- [War Plans](03_warplans.md)
- [Web UI](04_webui.md)
- [CLI](05_cli.md)
- [Discord Bot](50_bot_discord.md)

## Development Environment

Docker and Docker Compose are required. Clone the repository and deploy the
stack:

```bash
git clone https://github.com/the-peon-project/peon.git
cd peon
./deploy_peon.sh
```

Then access the services:

- Orchestrator API: `http://localhost:5000` (OpenAPI docs at `/docs`)
- Web UI: `http://localhost` (port per `PEON_WEBUI_HOST_PORT`, default 80)
- Documentation container: port 8000, when enabled with `--documentation`

For per-service source development, see the component pages above.

## Testing

The orchestrator ships a committed pytest suite (`services/orc/tests/`):

```bash
cd services/orc
pip install -r requirements-dev.txt
python -m pytest tests/
```

## Code Standards

- Python follows PEP 8, with type hints on public functions and
  Google-style docstrings.
- Commit messages use the `type(scope): description` form, e.g.
  `feat(api): add server update modes`.
- Changelog entries on the component pages use the prefixes Added,
  Changed, Fixed and Removed.

## Contributing

1. Join the conversation on [Discord](https://discord.gg/KJFVyayH8g) or
   [GitHub Issues](https://github.com/the-peon-project/peon/issues).
2. Pick an issue, or open one first for larger changes.
3. Create a feature branch, make the change, and test it.
4. Open a pull request with a clear description of what and why.

Useful contribution areas: bug fixes, new game plans
(see [game server development](games/index.md)), features, and
documentation.

## Terminology

| Term | Meaning |
|------|---------|
| War Party | The host server where game servers are deployed |
| War Camp | A containerized game server |
| War Plan | The recipe used to deploy a game server |
| Orc | The orchestrator service |
| War Table | The shared container tooling that game servers run on |

## Changelog Conventions

Component pages record releases with these prefixes:

- **Added** — new functionality
- **Changed** — modification to existing behaviour or architecture
- **Fixed** — bug resolved
- **Removed** — something cut from the codebase
- **Security**, **Logging**, **Tested** — as the names suggest

Releases that change interfaces across multiple components are marked
**Impact Release**.