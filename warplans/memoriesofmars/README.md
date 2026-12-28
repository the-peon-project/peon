# Memories of Mars

PEON warplan for the Memories of Mars dedicated server.

## Stage

- `blocked-vendor-backend` (recipe validated 2026-12-28 wave-6; server cannot serve)

## Status

The dedicated server (Steam app **897590**, a free `Tool` with `freetodownload=1`; the
game itself is app 644290, paid) installs anonymously via SteamCMD — verified
2026-12-28: `Success! App '897590' fully installed.` (~2.0 GB), no license wall.

However the server **cannot serve**: the binary hard-requires the Limbic /
SuperClass (505 Games) session backend at startup. 505 Games retired Memories of
Mars online services on 2024-06-25 and the backend host
(`agclxre5zl.execute-api.eu-central-1.amazonaws.com`) no longer resolves. The
server boots (paks mount, `DedicatedServerConfig` applies), logs
`LogMars: We're using the LIMBIC online subsystem!`, then fails session
creation (`libcurl error: 6 (Couldn't resolve host name)`), asserts
`Could not create session`, and segfaults before opening any port. Reproduced
both in a bare probe container and through the full PEON create/start flow.

Community revival toolkits (e.g. MoM-Relive) patch the backend URLs into the
binary; that is out of scope for this recipe.

## Details

- Ports: `7777/udp` game (PORT), `15000/udp` beacon (PORT_2) — LinuxGSM defaults.
- Launch: `./MemoriesOfMarsServer Game -port=$PORT -beaconport=$PORT_2 -MULTIHOME=0.0.0.0 -maxplayers=$MAX_PLAYERS -log` from the binaries dir; `actions/server_start` honors `$PORT`/`$PORT_2`/`$MAX_PLAYERS`/`$SERVER_NAME` and an optional `STARTUP_COMMAND` full-command override.
- Do NOT leave null-valued optional env keys in `plan.json` (the deployed orc renders them as the literal string `None`); `SERVER_NAME: null` is the standard create-time placeholder.
- Do NOT put bare `$VAR` references in `plan.json` environment values (compose interpolates them host-side).

## Paths

- Recipe path: `warplans/memoriesofmars/`