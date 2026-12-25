# The PEON Project

Open-source game server hosting, made simple.

![PEON Logo](./images/logo/PEON_L2R_large.png)

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/the-peon-project/peon/blob/main/LICENSE)
[![Orchestrator pulls](https://img.shields.io/docker/pulls/umlatt/peon.orc.svg)](https://hub.docker.com/r/umlatt/peon.orc)
[![Web UI pulls](https://img.shields.io/docker/pulls/umlatt/peon.webui.svg)](https://hub.docker.com/r/umlatt/peon.webui)
[![Bot pulls](https://img.shields.io/docker/pulls/umlatt/peon.bot.discord.svg)](https://hub.docker.com/r/umlatt/peon.bot.discord)

PEON is a Game Server as a Service (GSaaS) platform for self-hosted game
servers. It deploys and manages dedicated game servers as isolated Docker
containers, and lets you run them through Discord, a web dashboard, a
command-line tool, or a REST API.

> "Zug zug!" — how the PEON Discord bot answers when summoned.

## How It Works

```mermaid
graph LR
    A[Discord Bot] --> E[Orchestrator]
    B[Web UI] --> E
    C[CLI] --> E
    D[REST API] --> E
    E --> F[Docker Containers]
    F --> G[Game Servers]
```

| Component | Role |
|-----------|------|
| Orchestrator (Orc) | Core API that deploys, starts, stops, updates and removes game servers |
| Discord Bot | Slash-command and interactive-panel management from Discord |
| Web UI | Browser dashboard for server, user and orchestrator management |
| CLI | Command-line administration of a PEON host |
| War Table | Shared container images (SteamCMD, Wine, Proton) that game servers run on |
| War Plans | Per-game deployment recipes |

## Features

- A catalog of 100 self-hostable games, 28 confirmed working — see the
  [game catalog](games.md).
- Discord bot with slash commands, auto-completion and interactive panels.
- Web dashboard with server lifecycle controls, a live console, and
  per-server access delegation.
- REST API for automation, with OpenAPI docs and Postman/Bruno collections.
- Container isolation with resource limits; each game server runs in its own
  container.
- Game file updates, scheduled stops, and server backup downloads.
- Optional shared download cache for SteamCMD and proxy-aware downloads, and
  an optional HTTPS reverse proxy with automatic certificates.
- MIT-licensed; free for personal and commercial use.

## Quick Start

1. [Install PEON](quick-start/installation.md) — clone the repository,
   configure `.env`, run `./deploy_peon.sh`.
2. [Deploy your first server](quick-start/first-server.md) — create a game
   server from Discord or the web dashboard.
3. [Manage and invite players](guides/50_bot_discord.md) — control the
   server and share connection details.

## Documentation

| Section | Contents |
|---------|----------|
| [Quick Start](quick-start/index.md) | Installation and first server |
| [User Guides](guides/index.md) | Discord bot, REST API, per-game guides |
| [Game Catalog](games.md) | All listed games and their rollout stages |
| [Development](development/index.md) | Architecture, component docs, contributing |
| [API Reference](api/index.md) | REST API endpoints |
| [FAQ](faq.md) | Common questions |
| [About](about.md) | Project story, terminology, license |

## Community

- [Discord](https://discord.gg/KJFVyayH8g) — chat and support
- [GitHub Issues](https://github.com/the-peon-project/peon/issues) — bugs and feature requests
- [Docker Hub](https://hub.docker.com/u/umlatt) — container images
- [Ko-fi](https://ko-fi.com/umlatt) — support the project

## License

PEON is released under the MIT License. Free for personal and commercial use.