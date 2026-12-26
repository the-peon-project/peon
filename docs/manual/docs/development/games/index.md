# Game Server Development

Notes on developing PEON game server recipes (war plans).

## Resources

- [Steam dedicated servers list](https://developer.valvesoftware.com/wiki/Dedicated_Servers_List)

## Development Guidelines

### Standardization

Goal: standardize server deployment so creating and deploying servers is as simple as possible.

### Decision Hierarchy

Weigh technical decisions in this order:

1. **User simplicity** — what improves the user experience.
2. **Developer simplicity** — how easy the change is to extend and maintain.
3. **Default builds** — prefer the PEON-oriented container images
   (`umlatt/steamcmd`, `umlatt/steamcmd-winehq`, `umlatt/steamcmd-proton`);
   open tickets against those projects rather than forking.

### Rollout Stages

The game catalog uses explicit rollout stages (`working`, `untested`,
`planned`):

- Product-facing list: [game catalog](../../games.md)
- Before promotion to `working`, validate the dedicated-server app id,
  startup command, and game-specific port/storage behaviour.
- Product docs list self-hostable servers only.

## War Plan Structure

Each war plan is a directory under `warplans/`:

```
warplans/<game_uid>/
├── plan.json      # the recipe
├── README.md      # stand-alone usage guide
├── actions/       # lifecycle scripts (server_start, init_custom, ...)
└── logo.png       # game logo (hydrated into the Web UI catalog)
```

### plan.json

The recipe the orchestrator uses to generate the server's docker-compose manifest. Example (Valheim):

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

The orchestrator builds `servers/<game_uid>/<server_name>/` containing:

| Path | Purpose |
|------|---------|
| `actions/` | Lifecycle scripts copied from the plan |
| `config/` | Server configuration files |
| `data/` | Game server binaries and files |
| `user/` | User data to retain (e.g. world saves) |

Customize via the plan's environment variables and config files, not hard-coded settings in the generated compose file.

## Per-Game Notes

User-facing guides live on the [Game Guides](../../guides/games/index.md)
page. Status and recipe links for each documented game:

### Valheim

[Official docs](https://valheim.fandom.com/wiki/Valheim_Dedicated_Server#Manual_Setup) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/valheim)
Released. Follows the standard `steamcmd` deployment pattern.

### Palworld

[Official docs](https://pimylifeup.com/ubuntu-palworld-dedicated-server/) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/palworld)
Released. Server settings can be modified through the plan.

### Counter-Strike 2

[Official docs](https://developer.valvesoftware.com/wiki/Counter-Strike_2/Dedicated_Servers) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/cs2)
Released. Environment-variable customization is supported; config-file customization (get/put) is not yet implemented.

### Enshrouded

[Official docs](https://pimylifeup.com/ubuntu-enshrouded-server/) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/enshrouded)
Released.

### Windrose

[Official docs](https://playwindrose.com/dedicated-server-guide/) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/windrose)
Released (2026-08-05). Steam app `4129620`, launch binary `WindroseServer.exe`, `steamcmd-proton` mode (keeps PEON runtime state files populated for the API), default port `7777` (tcp/udp).

### Sons of the Forest

[Official docs](https://steamcommunity.com/sharedfiles/filedetails/?id=2993525398) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/sof)
Released. Environment-variable customization is supported; config-file customization (get/put) is not yet implemented.

### V Rising

[Official docs](https://github.com/StunlockStudios/vrising-dedicated-server-instructions) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/vrising)
Released. Follows the standard `steamcmd-winehq` deployment pattern.

### Satisfactory

[Official docs](https://satisfactory.fandom.com/wiki/Dedicated_servers) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/satisfactory)
Released. Epic Games integration is not yet implemented.

### Duke Nukem 3D (EDuke32)

[Official docs](https://wiki.eduke32.com/wiki/Main_Page) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/dukenukem)
Released. `umlatt/steamcmd` image, Steam app `434050`, default port `23513/udp`, requires a legal copy of `DUKE3D.GRP` game data. Contributed by [dman1901](https://github.com/dman1901).

### Ark

[Official docs](https://ark.fandom.com/wiki/Dedicated_server_setup) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/ark)
Released.

### Assetto Corsa Competizione

[Server docs](https://steamdb.info/app/1430110/) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/assettocorsacompetizione)
In development — initial build not yet released.

### Quake 3 Arena

[Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/quake3) · [Steam store](https://store.steampowered.com/app/2200/)
Initial build; `ich777/ioquake3` image, Steam app `2200`, default port `27960` (tcp/udp). The source image still needs updating for PEON.

### Starbound

[Multiplayer setup](https://starbounder.org/Guide:Setting_Up_Multiplayer) · [Recipe](https://github.com/the-peon-project/peon/tree/main/warplans/starbound)
Blocked: the plan requires a `steamcmd` user login, and steamcmd does not yet support the full app authentication flow.
