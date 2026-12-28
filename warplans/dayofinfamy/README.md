# Day of Infamy

PEON warplan for the Day of Infamy dedicated server (Source engine, WW2 tactical shooter).

## Stage

- `blocked-anonymous` (validated 2026-12-28, wave 6)

## Validation result

The recipe is complete and the server deploys and boots correctly (anonymous
SteamCMD install of DS tool app 462310 works — no download license wall; map
loads; ports bind), but the engine **cannot serve anonymously**: it stalls at
`Initializing Steam libraries for LAN server` and never replies to A2S_INFO
queries (it receives them). This is the VAC-protected / Steam-auth title
pattern (same class as `dayofdefeatsource`): serving requires a Game Server
Login Token (`+sv_setsteamaccount`); PEON does not provision GSLTs.

Do not re-wave without a GSLT provision path.

## Required before promotion to working

1. ~~Set dedicated server app id (`STEAM_ID`).~~ Done: 462310 (Tool; parent
   game 447820).
2. ~~Set startup command (`STARTUP_COMMAND`).~~ Done: `./srcds_run -game doi`
   with `+sv_lan 1`.
3. ~~Validate ports, persistence volumes, and health checks.~~ Done: game port
   27015 tcp/udp; game files + cfg persist in `doi/` (user volume).
4. Provide a GSLT and add `+sv_setsteamaccount <token>` for serving.

## Paths

- Recipe path: `warplans/dayofinfamy/`