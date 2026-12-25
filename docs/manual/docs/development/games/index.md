# Game Server Development

Notes on developing PEON game server recipes (war plans).

## Resources

- [Steam dedicated servers list](https://developer.valvesoftware.com/wiki/Dedicated_Servers_List)
  — active list of Steam dedicated servers

## Development Guidelines

### Standardization

The aim is to standardize server deployment so that creating and deploying
new servers is as simple as possible.

### Decision Hierarchy

When a technical decision needs to be made, weigh these in order:

1. **User simplicity** — what makes the experience better for the user.
2. **Developer simplicity** — how easy the change is to extend and maintain.
3. **Default builds** — prefer the PEON-oriented container images
   (`umlatt/steamcmd`, `umlatt/steamcmd-winehq`, `umlatt/steamcmd-proton`);
   open tickets against those projects to improve them rather than forking.

### Rollout Stages

The game catalog uses explicit rollout stages (`working`, `untested`,
`planned`):

- Product-facing list: [game catalog](../../games.md)
- Before a title is promoted to `working`, its dedicated-server app id,
  startup command and game-specific port/storage behaviour need
  validation.
- Product docs list self-hostable servers only.

## War Plan Structure

Each war plan lives in its own directory under `warplans/`:

```
warplans/<game_uid>/
├── plan.json      # the recipe
├── README.md      # stand-alone usage guide
├── actions/       # lifecycle scripts (server_start, init_custom, ...)
└── logo.png       # game logo (hydrated into the Web UI catalog)
```

### plan.json

The recipe the orchestrator uses to generate the server's
docker-compose manifest. Example (Valheim):

```json
{
    "metadata": {
        "game_uid": "valheim",
        "warcamp": "default",
        "version": "1.0.0",
        "description": "A Valheim game server for PEON.",
        "mode": "steamcmd",
        "hostname": "peon.warcamp.valheim",
        "image": "umlatt/steamcmd"
    },
    "ports": [
        [{ "PORT": ["2456", "udp"] }],
        [{ "PORT": ["2457", "udp"] }],
        [{ "PORT": ["2458", "udp"] }]
    ],
    "environment": {
        "STEAM_ID": "896660",
        "SERVER_NAME": null,
        "WORLD_NAME": null,
        "PASSWORD": null
    },
    "volumes": {
        "~!/actions": "/actions",
        "~!/data": "/home/steam/steamcmd/data",
        "~!/config": "/home/steam/config",
        "~!/user": "/home/steam/.config/unity3d/IronGate/Valheim"
    }
}
```

| Section | Purpose |
|---------|---------|
| `metadata` | Plan identity and deployment paradigm: `game_uid` (the PEON game id), `version`, `description`, `mode` (see [War Table modes](../02_wartable.md#modes)), `hostname`, `image` |
| `ports` | Port groups exposed by the server. Each entry maps a key to `[value, protocol]`; the key name doubles as an environment variable. Use `tcp/udp` to map both protocols |
| `environment` | Default environment variables for the container. Values left `null` are supplied by the user at deploy time |
| `volumes` | Host-to-container path mappings. A `~!` prefix resolves against the server's directory on the host |

### Deployed Server Layout

When the orchestrator creates a server it builds
`servers/<game_uid>/<server_name>/` containing:

| Path | Purpose |
|------|---------|
| `actions/` | Lifecycle scripts copied from the plan |
| `config/` | Server configuration files |
| `data/` | Game server binaries and files |
| `user/` | User data to retain (e.g. world saves) |

Customization should go through the plan's environment variables and config
files rather than hard-coded settings in the generated compose file.