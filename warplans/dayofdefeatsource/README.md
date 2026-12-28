# Day of Defeat: Source

This is a validated PEON warplan for Day of Defeat: Source.

## Stage

- `working` (validated 2026-12-28, wave 6)

## Required before promotion to working

1. Set dedicated server app id (`STEAM_ID`). — done (232290)
2. Set startup command (`STARTUP_COMMAND`). — done (srcds_run -game dod, sv_lan 1)
3. Validate ports, persistence volumes, and health checks. — done (A2S_INFO on UDP 27015 replies with map/players)

## Notes

- The server binary is 32-bit (i386); `actions/init_custom` installs the i386
  runtime libraries on first run before the server launches.
- LAN mode (`+sv_lan 1`) serves anonymously. Public Internet serving would
  require a Game Server Login Token (`+sv_setsteamaccount`).

## Paths

- Recipe path: `warplans/dayofdefeatsource/`
