# Quick Start

Get your first game server running with PEON.

## What Is PEON?

PEON is a Game Server as a Service (GSaaS) platform. It runs dedicated game
servers as Docker containers and manages them through an orchestrator
service, which you can drive from Discord, a web dashboard, the command
line, or the REST API.

> "Something need doing?" — the orchestrator's entire service pitch.

### Key Points

- Simple setup with Docker Compose
- Discord integration with slash commands and interactive panels
- A catalog of 100 self-hostable games, 28 confirmed working — see the
  [game catalog](../games.md)
- Resource-efficient container architecture

## Architecture Overview

```mermaid
graph TB
    A[Discord Bot] --> B[Orchestrator]
    C[Web UI] --> B
    D[CLI] --> B
    B --> E[Container Runtime]
    E --> F[Game Server 1]
    E --> G[Game Server 2]
    E --> H[Game Server N]
```

- **Discord Bot** — slash-command interface for server management
- **Orchestrator** — core API that manages all game servers
- **Container runtime** — Docker, one isolated container per game server
- **Web UI** — browser-based management dashboard
- **CLI** — command-line tools for the host

## Next Steps

- [Installation](installation.md) — deploy PEON with Docker Compose
- [First Server](first-server.md) — deploy your first game server