# ARMA 3

PEON warplan for the ARMA 3 dedicated server.

## Stage

- `1.0.0` - recipe complete (app id, ports, config generation, launch line all
  researched and wired), but **blocked at install auth** on the live host
  (validated 2026-12-26): anonymous steamcmd installs of app 233780 are
  rejected with `ERROR! Failed to install app '233780' (No subscription)`.
  Valve's Dedicated Servers List marks Arma 3 DS "Game Purchase Required" -
  a logged-in Steam account licensed for the app is needed before this
  recipe can serve. Set `STEAM_USER`/`STEAM_PASSWORD` (or a cached
  interactive login) at deploy time; never commit credentials.
  RE-PROBED 2026-12-28 (wave 7): classification CONFIRMED — anonymous
  `app_info_print 233780` succeeds (type `Tool`, parent `107410`, no
  `freetodownload` flag) but anonymous `+app_update 233780 validate`
  still fails verbatim `ERROR! Failed to install app '233780' (No
  subscription)`. No alternate/free Arma 3 server app exists (233800
  "Arma 3 Tools" is Windows-only authoring tooling; Valve's Dedicated
  Servers List marks 233780 "Game Purchase Required").

## How it works

- Installs the **Arma 3 Server** tool app (`STEAM_ID=233780`) via steamcmd.
  Native Linux binary (`arma3server_x86_64`); the paid game app 107410 is
  not needed as a separate install, but the account must hold a license.
- `actions/server_start` generates `server.cfg` + `basic.cfg` into the config
  volume (hostname from `SERVER_NAME`, `maxPlayers` from `MAX_PLAYERS`,
  BattlEye disabled), then launches with `-name=peon -ip=0.0.0.0
  -world=empty`. Includes a sentinel repair loop (binary missing -> re-run
  steamcmd app 233780, max 2 attempts).
- Ports are a fixed UDP block derived from the game port: `PORT` (2302 game +
  voice), `QUERYPORT` (2303 Steam query), `STEAM_MASTER_PORT` (2304),
  `VON_PORT` (2305 reserved), `BE_PORT` (2306 BattlEye, unused by default).
- Profiles/RPT logs persist on the user volume (`~!/user` ->
  `/home/steam/arma3-data`).

## Serving proof (documented, not yet verified live)

ARMA 3 does not answer A2S queries. Serving is proven by the console lines
`Initializing Steam server - Game Port: <p>, Steam Query Port: <p+1>` and
`Connected to Steam servers`, plus listening UDP ports. A failed
`SteamAPI_Init()` is benign for anonymous private servers.

## Paths

- Recipe path: `warplans/arma3/`