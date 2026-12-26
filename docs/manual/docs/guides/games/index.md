# Game Guides

Per-game notes on running PEON game servers. Common facts first, then each
game's specifics. Where possible these notes link to the official
documentation rather than restating it.

## Common to Every Game

- All server files live in `./peon/servers/<game_uid>/<server_name>/`.
- World saves are stored in the server's `./user` directory, so you can
  download, back up or move them freely.
- Every recipe works without the rest of PEON — each game's
  [stand-alone guide](https://github.com/the-peon-project/peon/tree/main/warplans)
  explains how to run it on its own.
- Games that need a [Steam login token](#steam-login-token) require one
  when the server is reachable outside your home LAN.

## Steam Login Token

Some games (e.g. Counter-Strike 2, Sons of the Forest) require a Steam
login token to register the server against Steam's servers when it is
reachable outside your home LAN.

1. Create one at
   [Steam's game server login token page](https://steamcommunity.com/dev/managegameservers).
2. Fill in the form and click **Create** — the `login token` is all you
   need.
3. Set it in the server's `.env` file, in the
   `./peon/servers/<game_uid>/<server_name>/` directory.

![Game Server Login Token - Example](../../images/screenshots/steam_gslt.png)

## Games

### Valheim

![Valheim](../../images/game-logos/valheim.png)

World saves are in `./user`. For settings beyond the plan's environment
variables, consult the
[official dedicated server guide](https://valheim.fandom.com/wiki/Valheim_Dedicated_Server#Manual_Setup);
replace the config files and restart.

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/valheim) · [Development notes](../../development/games/index.md)

### Palworld

![Palworld](../../images/game-logos/palworld.webp)

World saves are in `./user` — server config in the `Config` subfolder,
saved games in `SaveGames`.

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/palworld) · [Development notes](../../development/games/index.md)

### Counter-Strike 2

![CS2](../../images/game-logos/cs2.png)

Requires a [Steam login token](#steam-login-token) for servers reachable
outside your home LAN. For settings beyond the plan's environment
variables, consult the
[official dedicated server guide](https://developer.valvesoftware.com/wiki/Counter-Strike_2/Dedicated_Servers).

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/cs2) · [Development notes](../../development/games/index.md)

### Enshrouded

![Enshrouded](../../images/game-logos/enshrouded.png)

World saves are in `./user` — server config in the `Config` subfolder,
saved games in `SaveGames`.

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/enshrouded) · [Development notes](../../development/games/index.md)

### Windrose

World saves are in `./user`. The dedicated server installs through
SteamCMD app `4129620` and runs on the `umlatt/steamcmd-proton` image so
PEON runtime metadata (`state`, `ip`, config files) stays visible in API
responses. The default direct-connect port is `7777` (tcp/udp).

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/windrose) · [Development notes](../../development/games/index.md)

### Sons of the Forest

![SOF](../../images/game-logos/sof.png)

Requires a [Steam login token](#steam-login-token) for servers reachable
outside your home LAN. For settings beyond the plan's environment
variables, consult the
[official dedicated server guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2993525398).

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/sof) · [Development notes](../../development/games/index.md)

### V Rising

![V Rising](../../images/game-logos/vrising.png)

World saves are in `./user`. For settings beyond the plan's environment
variables, consult the
[official dedicated server instructions](https://github.com/StunlockStudios/vrising-dedicated-server-instructions).

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/vrising) · [Development notes](../../development/games/index.md)

### Satisfactory

![Satisfactory](../../images/game-logos/satisfactory.png)

World saves are in `./user`.

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/satisfactory) · [Development notes](../../development/games/index.md)

### Duke Nukem 3D (EDuke32)

![Duke Nukem 3D](../../images/game-logos/dukenukem.png)

You **must** provide a legal copy of `DUKE3D.GRP` from your Duke Nukem 3D
installation and place it in the server's `data/` directory before
starting — the server will not start without it. Obtain it from
[Duke Nukem 3D: 20th Anniversary World Tour](https://store.steampowered.com/app/434050/)
on Steam or an original CD-ROM.

EDuke32 multiplayer is **experimental**; network propagation of
destructible walls and doors may not work perfectly. The default port is
`23513/udp`, and clients connect using [EDuke32](https://www.eduke32.com/)
with matching game data.

| Variable | Default | Description |
|----------|---------|-------------|
| `SERVER_NAME` | *None* | The name of your server |
| `MAX_PLAYERS` | `8` | Maximum number of players |
| `PORT` | `23513` | Server port (UDP) |
| `PASSWORD` | *None* | Server password (optional) |

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/dukenukem) · [Development notes](../../development/games/index.md) · Contributed by [dman1901](https://github.com/dman1901)

### Ark

![Ark](../../images/game-logos/ark.png)

World saves are in `./user`. For settings beyond the plan's environment
variables, consult the
[official dedicated server guide](https://ark.fandom.com/wiki/Dedicated_server_setup).

[Recipe on GitHub](https://github.com/the-peon-project/peon/tree/main/warplans/ark) · [Development notes](../../development/games/index.md)

### Assetto Corsa Competizione, Quake 3 Arena, Starbound

Guides for these games are in development — see their
[development notes](../../development/games/index.md).

## Rollout Stages

PEON tracks game server rollout using explicit stages (`working`,
`untested`, `planned`):

- Full list: [game catalog](../../games.md)
- `untested` entries may require per-title startup tuning before
  production use.
- The catalog lists self-hostable servers only.
