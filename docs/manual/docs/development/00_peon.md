# Architecture

PEON is a modular platform in which every game server operation flows
through the orchestrator's REST API.

> "Ready to work." — the orchestrator, in two words.

![PEON Architecture](../images/diagrams/architecture_master.png)

## Components

| Component | Technology | Role |
|-----------|-----------|------|
| Orchestrator (Orc) | Python, FastAPI | Core API: deploys and controls game server containers through Docker |
| Web UI | FastAPI, React, nginx | Browser dashboard; proxies the orchestrator API |
| Discord Bot | Python, discord.py v2 | Discord interface to the same API |
| CLI | Bash | Host-side administration |
| War Table | Docker images | Shared container bases (SteamCMD, Wine, Proton) |
| War Plans | JSON recipes | Per-game deployment definitions |

## Request Flow

1. A user acts through Discord, the web dashboard, the CLI or the API.
2. The orchestrator validates the request (API key) and processes it.
3. The orchestrator generates a docker-compose manifest from the game's war
   plan and drives Docker to create, start, stop or update the container.
4. Game server state and statistics are reported back through the
   orchestrator API.

## Networking

Containers join a shared Docker network (`zugnet`) and address each other
by their Compose service names. Published ports:

| Service | Port |
|---------|------|
| Orchestrator | 5000 |
| Web UI | `PEON_WEBUI_HOST_PORT` (default 80) |
| Cache proxy | 3128 |
| Documentation | 8000 |
| Reverse proxy | 80 / 443 |

## Data Layout

Under the deployment directory (`PEON_DIRECTORY`):

| Path | Purpose |
|------|---------|
| `servers/<game_uid>/<server_name>/` | Per-server files: `actions/`, `config/`, `data/`, `user/` |
| `plans/` | Local war plans |
| `backup/` | Staged backup downloads |
| `config/` | PEON configuration, including `peon.orchestrators.json` (the bot's orchestrator list) |
| `certs/` | Reverse proxy certificates |