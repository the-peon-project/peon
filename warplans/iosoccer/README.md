# IOSoccer

PEON warplan for the IOSoccer dedicated server (Steam app 673990, a free
Tool; the client game is app 673560).

## Stage

- `untested` — recipe completed 2026-12-26, but validation found the current
  public-branch engine build hangs at Steam-library init and never serves
  (see plan.json NOTES). Serving would need a GSLT or an older engine branch.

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