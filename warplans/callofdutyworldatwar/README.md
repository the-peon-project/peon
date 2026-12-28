# Call of Duty: World at War

This is an **untested/failed** PEON warplan scaffold for Call of Duty: World at War.

## Stage

- `untested` (blocked — license wall, validated 2026-12-28)

## Blocker

- Only Steam app is the game itself, 10090 (paid, Windows-only, no dedicated-server tool app, no Linux depot).
- Anonymous steamcmd `+app_update 10090` → `ERROR! Failed to install app '10090' (No subscription)`.
- Community Linux DS (`codwaw_lnxded`, LinuxGSM `codwawserver`) still needs game paks from an owned install — requires a licensed Steam account.
- Same class as `callofduty2` / `callofduty4`. See plan.json NOTES for full evidence.

## Required before promotion to working (moot unless licensed account available)

1. Set dedicated server app id (`STEAM_ID`) — none exists on Steam.
2. Set startup command (`STARTUP_COMMAND`).
3. Validate ports (canonical 28960/udp), persistence volumes, and health checks.

## Paths

- Recipe path: `warplans/callofdutyworldatwar/`
