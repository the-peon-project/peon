# Minecraft: Bedrock Edition

PEON warplan for a Minecraft: Bedrock Edition dedicated server.

## Stage

- `working` (validated end-to-end 2026-12-28)

## How it works

Minecraft Bedrock Edition is **not** distributed via Steam (no app id exists),
so the recipe does not use SteamCMD to fetch the server. It keeps the
`umlatt/steamcmd` image only as the PEON action harness (entrypoint,
`/actions` contract) and installs the server directly:

1. `actions/init_custom` (first run, as root) resolves the Linux
   `bedrock-server` zip from minecraft.net — `BEDROCK_VERSION=latest` via the
   download-links API, or a pinned version such as `1.26.71.1` — installs
   `unzip` (absent from the base image), extracts into the data volume, and
   touches `/actions/.update` so the entrypoint skips the Steam steps.
2. `actions/server_start` pins `server-port` to the PEON-assigned `$PORT`
   (19132/udp) in `server.properties` and execs `./bedrock_server`.

Ports: UDP 19132 (IPv4 game port) and UDP 19133 (IPv6). The world,
`server.properties`, and the binary persist in the data volume.

## Required settings

- `SERVER_NAME` (required)
- `BEDROCK_VERSION` (optional, default `latest`; pin e.g. `1.26.71.1`)
- `MAX_PLAYERS` (optional, default `10`)

## Paths

- Recipe path: `warplans/minecraftbedrockedition/`