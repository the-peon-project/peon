# Medal of Honor: Allied Assault

PEON warplan for the Medal of Honor: Allied Assault Linux dedicated server
(Reborn Patch 1.12, `mohaa-1.12-rc3.5.1-linux-i386`).

## Stage

- `validated` (wave 6, 2026-12-28): deployed as `medalofhonoralliedassault.w6`,
  served, proof captured, cleaned up. See NOTES in `plan.json` for the proof
  details and query-protocol caveats.

## Install source (non-Steam)

MOHAA (2002, Activision) has **no Steam app id**. The dedicated server is
downloaded by `actions/init_custom` (first container run only) from the
LinuxGSM-hosted package:

- `https://linuxgsm.download/MedalofHonorAlliedAssault/mohaa-1.12-rc3.5.1-linux-i386-linuxgsm-20261102.tar.xz` (~2.7 GB, md5 `bf66cbe1f4aefb221e17924e7bf9bdb4`)
- `https://linuxgsm.download/libraries/libstdc++5-i386-3.3.6-34.tar.xz` (provides the `libstdc++.so.5` soname the 2004-era binary needs; md5 `288a4cc9d6b7647f28c702028437e0f3`)

`init_custom` also installs `xz-utils` plus `libc6:i386` / `libgcc-s1:i386`
(the binary is 32-bit), then touches `/actions/.update` so the entrypoint
skips the SteamCMD install steps (same pattern as `battlefield1942`).

## Runtime

- `actions/server_start` runs `./mohaa_lnxded` from `$INSTALL_DIR/mohaa` with
  `LD_LIBRARY_PATH` pointed at the bundled `libstdc++.so.5`,
  `dedicated 2`, `net_ip 0.0.0.0`, `net_port $PORT`, `sv_hostname
  $SERVER_NAME`, `sv_maxclients $MAX_PLAYERS`, `+map $MAP`.
- Game port: **12203/udp** (engine default).
- Ready-log line (serving proof): `------ Server Initialization Complete ------`
  preceded by `--- Common Initialization Complete ---`.

## Query caveats

- The retail engine answers malformed/garbage UDP on the game port with an
  OOB `disconnect` packet, but does **not** answer Q3-style OOB `getstatus`
  queries (no `statusResponse`), and the Reborn GameSpy query port does not
  reliably bind. Do not gate health checks on a query reply; use the
  ready-log line or a TCP/UDP port check plus the log.

## Paths

- Recipe path: `warplans/medalofhonoralliedassault/`