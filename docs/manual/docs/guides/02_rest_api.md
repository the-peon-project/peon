# REST API

All orchestrator operations go through the REST API. The Discord bot, web
dashboard and CLI are clients of this same API.

## Interactive Documentation

The orchestrator exposes FastAPI OpenAPI docs:

- Directly: `http://<orchestrator-host>:5000/docs`
- Through the Web UI (default deployments):
  `/api/proxy/{orchestrator_id}/docs`

A [Postman collection](https://github.com/the-peon-project/peon/blob/main/docs/api/v1/peon-api-v1.0-postman.json)
and [Swagger specification](https://github.com/the-peon-project/peon/blob/main/docs/api/v1/peon-api-v1.0-swagger.json)
ship with the repository, along with a
[Bruno collection](https://github.com/the-peon-project/peon/tree/main/docs/api/v1/bruno).
The complete endpoint reference is in the [API Reference](../api/index.md).

## Conventions

- **Base URL**: `{{orchestrator_url}}:5000/api/v1/` — for example
  `http://localhost:5000/api/v1/`
- **Authentication**: every request carries the orchestrator's API key in
  the `X-Api-Key` header. The key is set with `PEON_API_KEY` in the
  orchestrator's `.env`.
- **Payloads**: JSON.
- **Server identifiers**: `GAME_UID.SERVERNAME` (for example
  `valheim.myvalheim`). The game UID must exist in the orchestrator's plan
  list; the server name is how the server is referenced afterwards.
- **Versioning**: the API is at v1. Endpoints are kept stable; breaking
  changes would be released as a new version.

### Authentication Example

```bash
curl -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/orchestrator
```

## Endpoints at a Glance

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/orchestrator` | Orchestrator info |
| GET | `/servers` | List all registered game servers |
| PUT | `/servers` | Scan the servers folder and import available servers |
| GET | `/server/{action}/{server_uid}` | Server details, stats, backup download, logs |
| PUT | `/server/{action}/{server_uid}` | Create, update, start, stop, restart, describe |
| DELETE | `/server/{action}/{server_uid}` | Destroy or eradicate a server |
| GET | `/plans` | List local game plans |
| PUT | `/plans` | Download the latest plan list from the project |
| GET | `/plan/{game_uid}` | Get one plan's settings |

## Examples

### List Servers

```bash
curl -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/servers
```

### Create a Server

First query the game's plan to see which settings it exposes
(`GET /api/v1/plan/valheim`). Settings without a default value are the ones
you need to provide; the rest are optional.

```bash
curl -X PUT \
  -H "X-Api-Key: ***" \
  -H "Content-Type: application/json" \
  -d '{
        "SERVER_NAME": "",
        "WORLD_NAME": "",
        "PASSWORD": "",
        "description": "A PEON game server for valheim."
      }' \
  http://localhost:5000/api/v1/server/create/valheim.myvalheim
```

Useful optional payload flags:

- `start_later: true` — create the server files without starting
- `noclean: true` — keep the server folder if creation fails (otherwise it
  is cleaned up automatically)

### Server Lifecycle

```bash
# Start (optionally schedule a stop)
curl -X PUT -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/server/start/valheim.myvalheim

# Stop
curl -X PUT -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/server/stop/valheim.myvalheim

# Restart
curl -X PUT -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/server/restart/valheim.myvalheim

# Update (mode: server | image | full | reinit)
curl -X PUT -H "X-Api-Key: ***" \
  -H "Content-Type: application/json" \
  -d '{"mode": "server"}' \
  http://localhost:5000/api/v1/server/update/valheim.myvalheim
```

### Get Details, Stats and Logs

```bash
# Details
curl -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/server/get/valheim.myvalheim

# Details with performance statistics
curl -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/server/stats/valheim.myvalheim

# Container logs (query params: lines, session_only)
curl -H "X-Api-Key: ***" \
  "http://localhost:5000/api/v1/server/logs/valheim.myvalheim?lines=100"
```

### Download a Backup

```bash
curl -H "X-Api-Key: ***" \
  -OJ http://localhost:5000/api/v1/server/save/valheim.myvalheim
```

This packages the server's config and user files for download.

### Delete a Server

```bash
# Remove the container, keep server and config files
curl -X DELETE -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/server/destroy/valheim.myvalheim

# Remove the container and all data files
curl -X DELETE -H "X-Api-Key: ***" \
  http://localhost:5000/api/v1/server/eradicate/valheim.myvalheim
```

## See Also

- [API Reference](../api/index.md) — full endpoint and action table
- [Discord Bot Guide](50_bot_discord.md) — the same operations from Discord
- [Web UI](../development/04_webui.md) — the same operations in the browser