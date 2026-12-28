# IOSoccer

PEON warplan for the IOSoccer dedicated server (Steam app 673990, a free
Tool; the client game is app 673560).

## Stage

- `working` — re-confirmed 2026-12-28 (wave 7): installs anonymously and
  SERVES. A2S challenge-resend INFO reply: `IOSoccer Dedicated Server`,
  map `8v8_vienna`, folder `iosoccer`. The earlier 2026-12-26 "hangs at
  Steam-library init" verdict was a false negative from probing too soon;
  allow ~4-5 min after `Initializing Steam libraries for LAN server`.
  No license wall (app 673990 is a free Tool, `freetodownload=1`).

## How it works

- Installs anonymously via steamcmd (`app_update 673990 validate`); no GSLT
  needed. `sv_lan 1` is set so the server serves without a Game Server Login
  Token.
- Current DS builds are 64-bit only: `server_start` launches
  `./srcds_run_64 -game iosoccer ...` and falls back to the legacy
  `./srcds_run` if only that ships.
- Default map `8v8_vienna`, max 32 players, tickrate 100. Match format is
  chosen in-game (`exec 8v8` / `exec 5v5` / `exec 4v4`).
- Game files, cfg and logs persist in the `iosoccer/` user volume.

## Paths

- Recipe path: `warplans/iosoccer/`

## Reference

- https://iosoccer.com/server-manual
- https://developer.valvesoftware.com/wiki/Dedicated_Servers_List