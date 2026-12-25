# Half-Life: Deathmatch

PEON warplan for a **Half-Life: Deathmatch** (GoldSrc) dedicated server, running on the
Half-Life Dedicated Server (HLDS) engine.

## Stage

- `working` (validated end-to-end on a live PEON host)

## How it works

- **Steam app:** `90` — *Half-Life Dedicated Server* (HLDS). Anonymous Steam login, no GSLT.
- **Engine/gamedir:** HLDS runs the classic `valve` gamedir, which is Half-Life's built-in
  deathmatch. `hlds_run -game valve` starts a Deathmatch server.
- **Install:** the PEON steamcmd entrypoint runs `app_update 90`. App 90's first install is
  known-flaky (it can complete without pulling the shared `valve` content), so
  `actions/server_start` checks for `valve/liblist.gam` + `hlds_run` and re-runs
  `app_update 90 validate` (up to 3x) if the install is incomplete before launching.
- **Launch:** `./hlds_run -game valve +maxplayers $MAXPLAYERS +map $MAP +port $PORT`.
- **Default map:** `crossfire` (ships with the `valve` gamedir). **Max players:** 16.

## Ports

- `27015` tcp/udp — GoldSrc game traffic + RCON. On a shared PEON host, re-base the server
  `config.json` port group if 27015 is already taken; `server_start` honors `+port $PORT`.

## Persistence

- `~!/user` → `/home/steam/steamcmd/data/valve` — the gamedir (cfg, maps, mods) persists.
- `~!/data` → `/home/steam/steamcmd/data` — full install tree.

## Required settings at deploy

- `SERVER_NAME` (null in the plan → user fills at deploy).

## Paths

- Recipe path: `warplans/halflifedeathmatch/`