# API Reference

Reference for the PEON orchestrator REST API (v1). For concepts and worked
examples, see the [REST API guide](../guides/02_rest_api.md).

- **Base URL**: `{{orchestrator_url}}:5000/api/v1/`
- **Authentication**: `X-Api-Key` header on every request (key set via
  `PEON_API_KEY` in the orchestrator's `.env`)
- **Payloads**: JSON
- **Interactive docs**: FastAPI OpenAPI at `/docs` on the orchestrator, or
  through the Web UI at `/api/proxy/{orchestrator_id}/docs`

## Server Identifiers

A server UID has the form `GAME_UID.SERVERNAME`, e.g. `valheim.myvalheim`.
The game UID must exist in the orchestrator's plan list. Providing only
`GAME_UID` on create uses the host's default war camp name.

## Endpoints

### Orchestrator

| Method | Path | Description |
|--------|------|-------------|
| GET | `/orchestrator` | Orchestrator info |

### Servers (collection)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/servers` | List all game servers registered to the orchestrator |
| PUT | `/servers` | Scan the servers folder and import any available servers |

### Server (single)

`/server/{action}/{server_uid}`

**GET actions**

| Action | Description |
|--------|-------------|
| `get` | Server details |
| `stats` | Server details with performance statistics |
| `save` | Download a copy of the server's config and user files |
| `logs` | Container logs. Query params: `lines` (default 200), `session_only` (default true) |

**PUT actions**

| Action | Description |
|--------|-------------|
| `create` | Create a new game server, then start it unless `start_later` is set |
| `update` | Update the server. Payload `{"mode": "server\|image\|full\|reinit"}` (default `full`) |
| `start` | Start the server; can schedule an automated stop |
| `stop` | Stop the server, or schedule a delayed stop |
| `restart` | Restart the server |
| `description` | Update the description. Payload `{"description": "..."}` |
| `skip` | No-op; bypass additional actions when required |

**DELETE actions**

| Action | Description |
|--------|-------------|
| `destroy` | Remove the server container, keeping server and config files. Payload `{"eradicate": true}` also deletes the files |
| `eradicate` | Remove the container and all game data and config files |

### Plans

| Method | Path | Description |
|--------|------|-------------|
| GET | `/plans` | List local game plans |
| PUT | `/plans` | Download the latest plan list from the PEON project (git sparse-checkout of the monorepo's `warplans/` directory) |
| GET | `/plan/{game_uid}` | Get one plan, including its settings |

## Create Payload

Settings come from the game's plan (`GET /plan/{game_uid}`). Settings the
plan exposes without a default are required; the rest are optional.

```json
{
    "SERVER_NAME": "",
    "WORLD_NAME": "",
    "PASSWORD": "",
    "description": "A PEON game server for valheim."
}
```

Optional flags accepted by `create`:

| Flag | Effect |
|------|--------|
| `start_later` | Create the server files without starting the server |
| `noclean` | Keep the server folder if creation fails (default: clean up) |

## Update Modes

| Mode | Effect |
|------|--------|
| `server` | Update game files only |
| `image` | Update the container image only |
| `full` | Update both image and game files |
| `reinit` | Delete server data (not user data), then run `full` |

## Errors

Errors are returned as JSON with an HTTP status code:

| Code | Meaning |
|------|---------|
| `200` | Success |
| `400` | Bad request (invalid action, missing argument, failed operation) |
| `401` | Unauthorized (missing or wrong API key) |
| `404` | Server, plan or action not found |
| `500` | Internal server error |

## Client Resources

- [Postman collection](https://github.com/the-peon-project/peon/blob/main/docs/api/v1/peon-api-v1.0-postman.json)
- [Swagger specification](https://github.com/the-peon-project/peon/blob/main/docs/api/v1/peon-api-v1.0-swagger.json)
- [Bruno collection](https://github.com/the-peon-project/peon/tree/main/docs/api/v1/bruno)