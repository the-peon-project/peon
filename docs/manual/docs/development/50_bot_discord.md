# Discord Bot

The Discord Bot module provides a Discord interface for the PEON platform,
built on discord.py v2 with slash commands.

For user-facing documentation (commands, timers, troubleshooting), see the
[Discord bot guide](../guides/50_bot_discord.md).

## Design Objectives

- **Accessible** — usable by non-programmers
- **Modern** — discord.py v2 slash commands, buttons, modals and persistent
  views
- **Context-aware** — auto-completion and channel-based detection
- **Safe** — confirmation dialogs for destructive actions; admin-only
  actions restricted to the control channel

## Software Stack

![Software Stack](../images/diagrams/diagram_bot_discord.png)

- **discord.py v2** — Discord API interaction
- **requests** — HTTP communication with the orchestrator
- **asyncio** — asynchronous operations
- **Python 3.14** — container runtime

## Architecture

```mermaid
graph TB
    subgraph "Discord Bot"
        A[Command Handler]
        B[UI Components]
        C[Event System]
    end

    subgraph "Core Modules"
        D[Administrator]
        E[User Interface]
        F[Orchestrator Client]
        G[Shared Components]
    end

    subgraph "External Services"
        H[Discord API]
        I[PEON Orchestrator]
        J[Container Runtime]
    end

    A --> D
    A --> E
    B --> G
    C --> G
    D --> F
    E --> F
    F --> I
    A --> H
    I --> J
```

| Module | Responsibility |
|--------|----------------|
| `main.py` | Slash command registration and routing, auto-completion, error handling |
| `administrator.py` | Administrative context (historically held the admin button panel; now informational — admin actions run through `/server`, `/create`, `/list`, `/debug`) |
| `user.py` | Server-specific controls: the persistent per-server panel (start/stop/restart/info/update/backup/edit description/delete/about) |
| `orchestrator.py` | REST client: orchestrator registry, plan and server operations, connectivity testing |
| `shared.py` | Common UI builders, channel parsing, admin checks, interaction cleanup |

Orchestrators are read from the bot's config directory
(`peon.orchestrators.json`, mounted at `/app/config`); the
`LOCAL_API_KEY` environment variable keeps the local orchestrator entry's
key in sync.

## Development Setup

### Local Development

```bash
git clone https://github.com/the-peon-project/peon.git
cd peon/services/bot-discord

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

# Configure via environment (see the guide's environment table), then run:
python app/main.py
```

### Testing

1. Create a test application in the
   [Discord Developer Portal](https://discord.com/developers/applications)
   and a test Discord server.
2. Invite the bot with the required permissions.
3. Exercise the command flow:

```
/peon admin
/create valheim test
/server action:info server:valheim.test
/debug test_connectivity
```

## API Integration

The bot communicates with the orchestrator over REST:

```python
def server_create(url, api_key, game_uid, warcamp_name, user_settings={}):
    server_uid = f"{game_uid}.{warcamp_name}"
    endpoint_url = f"{url}/api/v1/server/create/{server_uid}"
    headers = {'Accept': 'application/json', 'X-Api-Key': api_key}
    body = {"game_uid": game_uid, "warcamp": warcamp_name, **user_settings}

    response = requests.put(endpoint_url, headers=headers, json=body)
    response.raise_for_status()
    return {"status": "success", "data": response.json()}
```

See the [API Reference](../api/index.md) for the full endpoint contract.

## Security Notes

- The API key is read from the environment (`LOCAL_API_KEY`) and injected
  per request; it is never hardcoded.
- Server names are validated against a plain-identifier pattern; command
  parameters are normalised (lowercased, trimmed).
- Privileged actions (e.g. `/create`) require the invoking channel to be
  the configured control channel.

## Navigation

[![GitHub](../images/buttons/button_github.svg)](https://github.com/the-peon-project/peon/tree/main/services/bot-discord)
[![GitHub](../images/buttons/button_bug.svg)](https://github.com/the-peon-project/peon/issues/new/choose)
[![GitHub](../images/buttons/button_docker.svg)](https://hub.docker.com/repository/docker/umlatt/peon.bot.discord)

## Release Notes

The bot was rewritten around discord.py v2 slash commands — the
modernisation release that introduced interactive panels with persistent
views, auto-completion, confirmation dialogs for destructive actions,
debug tooling, and graceful legacy-command migration. Subsequent
releases:

**2.2.0** — base image Python 3.11 → 3.14 (`python:3.14-slim`, Debian
trixie); dependencies (discord.py, aiohttp, requests, pytz) re-resolve
fresh at build.

**1.2.x** — API key management; container version/type reporting; port
usage tracking; dynamic plan fetching; timer improvements; better error
messages.

**1.0.x** — core server control (start/stop/restart), multi-server
support, scheduled operations, message-based interface.

**0.x** — first bot versions: get/get-all functionality, start/stop/
restart control, shutdown scheduler, command aliases, message formatting,
language localisation, `DEV_MODE` flag.