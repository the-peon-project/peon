# Core Keeper

PEON warplan for the **Core Keeper Dedicated Server** (co-op sandbox by Pugstorm).

## Recipe

- Steam app: `1963720` (free tool; the paid game is app `1621690` and is NOT
  required server-side). Anonymous SteamCMD login, no GSLT.
- The Linux server pulls Steamworks SDK redist depots from app `1007`;
  `server_start` runs a repair loop (apps 1007 + 1963720, max 3 attempts) if
  the `CoreKeeperServer` binary is missing after the entrypoint install.
- `init_custom` installs `xvfb` + `libxi6` — world generation uses OpenGL even
  in batchmode, so a virtual display is required headless.
- Ports: game `27015/udp` (direct connect via `-port`), query binds the next
  port (`27016/udp`). Without `-port` the server only serves Steam-relay
  GameID joins and binds no local port.
- Saves persist on the user volume (`-datapath /home/steam/ck-data`).
- Serving marker: `Started session with info` in `CoreKeeperServerLog.txt`
  (mirrored to the container log by `server_start`), plus the Steam GameID /
  join-info lines.

## Paths

- Recipe path: `warplans/corekeeper/`