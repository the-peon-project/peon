# Game Guides

Per-game notes on running PEON game servers: prerequisites, world save
locations, configuration and stand-alone use. Where possible these pages
link to the official documentation rather than restating it.

## Steam Login Token

Some games (e.g. CS:GO, CS2, Sons of the Forest) require a Steam login
token to register the server against Steam's servers when it is reachable
outside your home LAN.

1. Create one at
   [Steam's game server login token page](https://steamcommunity.com/dev/managegameservers).
2. Fill in the form and click **Create** — the `login token` is all you
   need.
3. Set it in the server's `.env` file, in the
   `./peon/servers/<game_uid>/<server_name>/` directory.

![Game Server Login Token - Example](../../images/screenshots/steam_gslt.png)

## Rollout Stages

PEON tracks game server rollout using explicit stages (`working`,
`untested`, `planned`):

- Full list: [game catalog](../../games.md)
- `untested` entries are for early adopters and may require per-title
  startup tuning before production use.
- The catalog lists self-hostable servers only.