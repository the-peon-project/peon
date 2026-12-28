# Killing Floor 2

PEON warplan for the Killing Floor 2 dedicated server.

## Stage

- `working` (validated 2026-12-28 on the live PEON host)

## Facts

- **Game app:** 232090 (paid; NOT needed for the server)
- **Dedicated server app:** 232130 — installs with **anonymous** SteamCMD,
  no license wall, no GSLT/Steam account required (verified 2026-12-28).
- Install size: ~32 GB (~8.7 GB compressed download). First install takes
  several minutes.
- The Linux server binary ships under `Binaries/Win64/` (UE3 layout, despite
  the directory name): `Binaries/Win64/KFGameSteamServer.bin.x86_64`.
- The server does NOT need a Steam login at runtime:
  `Log: Steam Client API is unavailable (not required for servers)` is normal
  for a dedicated server, and `Steam Game Server API initialized` follows.

## Ports

- Game port `PORT` (default 7777) tcp/udp. The server auto-derives a Steam
  query port and Steam port from it (log lines at startup); clients connect
  on the game port only.

## Serving proof

- Log lines: `DevNet: TcpNetDriver_0 TcpNetDriver listening on port <PORT>`
  and `DevOnline: Advertising: MapName=KF-...` / `bShouldAdvertise=True`.
- A UDP packet to the game port gets a reply (non-standard 2-byte UE3 reply;
  KF2 does not answer A2S_INFO queries).

## Configuration

- `MAP` (default `kf-bioticslab`, Survival mode). Other stock maps include
  `kf-westfall`, `kf-motivator`, `kf-cliffside`, etc.
- `STARTUP_COMMAND` defaults to the UE3 server binary with `-log -port=$PORT`.

## Paths

- Recipe path: `warplans/killingfloor2/`