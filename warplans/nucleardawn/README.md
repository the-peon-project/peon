# Nuclear Dawn

This is a **blocked (content-gate)** PEON warplan for Nuclear Dawn.

## Stage

- `blocked` — content-gate (free server tool, but game content is license-gated)

## Why blocked

The dedicated-server tool (Steam app 111710) installs fine anonymously
(`Success! App '111710' fully installed.`) but delivers ONLY the engine/server
binaries (srcds_linux, bin/*_srv.so, steamclient.so, ~143MB) with zero .pak/map
game content. The game content depots belong to the paid title (Steam app
17710, Nuclear Dawn, $9.99, Iceberg Interactive / GameConnect): an anonymous
`+app_update 17710` probe returns `ERROR! Failed to install app '17710' (No
subscription)`. A dedicated server with no game content cannot serve. Validated
2026-12-28 with probe-level evidence.

This is the same content-gate class as `bladesymphony`: the server tool is free
and installs anonymously, but the content it needs is license-walled. PEON does
not provision licensed Steam accounts, so this cannot be unblocked anonymously.

## Paths

- Recipe path: `warplans/nucleardawn/`