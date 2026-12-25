# ET: Legacy

PEON warplan for an [ET: Legacy](https://www.etlegacy.com/) dedicated server —
the open-source (GPLv3) remake of the Wolfenstein: Enemy Territory engine,
fully compatible with ET 2.60b clients and mods.

## Stage

- `tested` (validated end-to-end on the PEON host, 2026-12-25)

## How it works

ET: Legacy is **not distributed via Steam**, so there is no Steam app id and
the stock `01_steam`/`02_game_server` steps cannot install it. Instead:

- `actions/init_custom` (first run, as root) downloads the official
  ET: Legacy Linux x86_64 release tarball from etlegacy.com into the data
  volume, fetches the original W: ET asset paks (`pak0/pak1/pak2.pk3`,
  freely redistributable) from the ET: Legacy mirror, and touches
  `/actions/.update` so the entrypoint skips the Steam steps.
- `actions/server_start` runs `etlded.x86_64` from the data dir with
  `etl_server.cfg`, overriding hostname/maxclients/port from PEON env.

## Paths

- Recipe path: `warplans/etlegacy/`
- Data (engine + mod + paks): `~!/data` -> `/home/steam/steamcmd/data/etlegacy`
- Server state (etl.db, configs, logs): `~!/user` -> `/home/steam/.etlegacy`
- Port: `27960/udp` (ET game port; the orc re-bases to a free group)

## Required settings

- `SERVER_NAME` (user-provided at deploy)
- `MAX_PLAYERS` (optional, default 16)