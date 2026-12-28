# Hurtworld

PEON warplan for a Hurtworld dedicated server (Unity engine, Jet
Entertainment).

## Stage

- `working` (validated 2026-12-28, wave 6)

## How it works

- Dedicated server is Steam app **405100** — a free `Tool`
  (`freetodownload: 1`, native Linux depot, `Hurtworld.x86_64`). Anonymous
  SteamCMD install works with no game license and no GSLT.
- Launch: `./Hurtworld.x86_64 -batchmode -nographics -exec
  "host <gameport>;queryport <queryport>;maxplayers N;servername NAME"
  -logfile output.txt` from the install dir.
- Ports: `PORT` 12871/udp (game), `PORT_2` 13871/udp (query — the port that
  answers Source A2S queries).
- Ready signals in the log: `Steam GameServer initialized`,
  `SteamServerConnected`; an A2S_INFO query on the query port replies with
  the server name, map, and game `Hurtworld` (protocol 191).

## Required environment

- `SERVER_NAME` — public server name (user-fill placeholder).
- `STEAM_ID` — `405100` (set by the recipe).
- `MAX_PLAYERS` — optional, default 16.

## Validation notes

- 2026-12-28 wave 6: anonymous install `Success! App '405100' fully
  installed` (~3.9 GB); server bound UDP 12871 + 13871 and answered an
  A2S_INFO query (`w6probe` / map / `Hurtworld` / protocol 191).
- First `app_update` attempt can fail with `Missing configuration`
  (transient Steam-side flake); the image's `02_game_server` retry logic or
  a re-run resolves it.

## Paths

- Recipe path: `warplans/hurtworld/`
