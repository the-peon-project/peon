# Left 4 Dead

This is a **blocked (license wall)** PEON warplan for Left 4 Dead.

## Stage

- `blocked` — license wall (paid Valve title, no free dedicated-server tool)

## Why blocked

Left 4 Dead (Steam app 500) is a paid Valve title. An anonymous SteamCMD
install probe (`+login anonymous +app_update 500`) definitively hits
`ERROR! Failed to install app '500' (No subscription)` — the license wall.
There is no separate free/freetodownload dedicated-server tool for L4D1; the
server requires a licensed copy. Validated 2026-12-28 with probe-level evidence
(no full deploy attempted, per probe-first policy).

Note: Left 4 Dead 2 (`l4d2`) is a separate catalog entry and is `working` —
this entry is L4D1 (app 500), which is license-gated. PEON does not provision
licensed Steam accounts, so this cannot be unblocked anonymously.

## Paths

- Recipe path: `warplans/left4dead/`