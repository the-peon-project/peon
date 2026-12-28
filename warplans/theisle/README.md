# The Isle (Evrima)

PEON warplan recipe for a The Isle Evrima dedicated server.

## Status

- Availability: validated on the live PEON host (wave 6, 2026-12-28)
- Validation state: **WORKING** (probe + full deploy verified)
- Runtime mode: `steamcmd`

## How it works

- Steam app `412680` — "The Isle Dedicated Server", a free Tool
  (`freetodownload=1`), installed with anonymous SteamCMD (~1.5 GB).
- **Beta branch gotcha:** the app's default branch downloads 0 bytes; the real
  server content is on the `evrima` beta branch. The image's built-in
  `02_game_server` step cannot pass `-beta`, so `actions/server_start`
  re-runs steamcmd with `+app_update 412680 -beta evrima` when the shipping
  binary is missing.
- Evrima servers authenticate to Epic Online Services and exit immediately
  without `DedicatedServerClientId`/`Secret`. `server_start` passes the shared
  PUBLIC EOS pair that LinuxGSM hardcodes for every The Isle server.
- Launch: `TheIsle/Binaries/Linux/TheIsleServer-Linux-Shipping TheIsle
  '/Game/TheIsle/Maps/Game/Gateway/<MAP>' -log -Port=$PORT -QueryPort=$PORT_2`
  plus the two `-ini:Engine:[EpicOnlineServices]` args.
- Ports: `7777/udp` game (PORT), `27015/udp` query/beacon (PORT_2).
- Evrima has no join-by-IP: players find the server by name in the in-game
  browser (Unofficial session filter).
- Serving proof: `LogNet: ... IpNetDriver listening on port 7777` and
  `LoadMap complete /Game/TheIsle/Maps/Game/Gateway/Gateway` in the log.

## Configuration

- `SERVER_NAME` (required)
- `MAP` (optional, default `Gateway`)
- `STARTUP_COMMAND` (optional full-command override)

## Paths

- Recipe path: `warplans/theisle/`
