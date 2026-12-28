# Day of Infamy

PEON warplan for the Day of Infamy dedicated server (Source engine, WW2 tactical shooter).

## Stage

- `working-anonymous` (revalidated 2026-12-28, wave 7 — wave-6
  `blocked-anonymous` classification RETRACTED)

## Validation result

Wave 7 re-test PROVED the server serves anonymously on LAN (+sv_lan 1) with no
GSLT: full A2S_INFO challenge handshake succeeded against the deployed
`dayofinfamy.w7` instance — 9-byte challenge reply (`A` + token), then a
110-byte info reply carrying hostname, map `bastogne`, and gamedir `doi`.
Stable across repeated probes after world load.

The wave-6 conclusion ("cannot serve anonymously; stalls at `Initializing
Steam libraries for LAN server`; receives but never replies to A2S_INFO") was
WRONG. The same boot sequence completes normally given patient polling: the
console reaches `Initializing Steam libraries for LAN server` / breakpad
AppID 447820 / `Populating steam data...` and the `[S_API FAIL]
SteamAPI_Init()` lines are BENIGN in anonymous LAN mode (campaign precedent:
counterstrikesource, dayofdefeatsource). The engine answers A2S queries with a
challenge first (post-2020 Valve behavior); a single-shot query without the
challenge resend looks like "no reply" — that, and/or probing before the map
finished precaching, explains the wave-6 misdiagnosis.

GSLT (`+sv_setsteamaccount`) is only needed for public internet master-server
listing, not for LAN serving.

## Required before promotion to working

1. ~~Set dedicated server app id (`STEAM_ID`).~~ Done: 462310 (Tool; parent
   game 447820).
2. ~~Set startup command (`STARTUP_COMMAND`).~~ Done: `./srcds_run -game doi`
   with `+sv_lan 1`.
3. ~~Validate ports, persistence volumes, and health checks.~~ Done: game port
   27015 tcp/udp; game files + cfg persist in `doi/` (user volume).
4. (Optional, internet listing only) Provide a GSLT and add
   `+sv_setsteamaccount <token>`.

## Paths

- Recipe path: `warplans/dayofinfamy/`