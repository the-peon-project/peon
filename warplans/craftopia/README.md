# Craftopia

PEON warplan for the Craftopia dedicated server (Crocodile Entertainment /
Pocketpair-era successor; the DS app is published on Steam).

## Stage

- `1.0.0` — validated on live PEON host (wave 6, 2026-12-28)

## Facts

- Game Steam app: `1307550` (client — NOT installed).
- Dedicated server Steam app: `1670340` (Tool) — installs **anonymously** via
  SteamCMD (verified: "Success! App '1670340' fully installed").
- Linux server binary: `Craftopia.x86_64` (headless; the Windows build needs
  `-batchmode`, Linux does not).
- Settings live in `ServerSetting.ini` next to the binary — the server writes
  a default on first run; this recipe seeds it on first start from PEON env
  (`WORLD_NAME`, `PORT`).
- Default game port: **UDP/TCP 6587** (`Host.port` in the ini).
- No server browser: players join via Multiplayer → Join via IP →
  `<host>:6587`.
- Ready log line: `World is loaded!`

## Environment

- `SERVER_NAME` (required) — display name.
- `WORLD_NAME` (required) — world/save name.
- `STARTUP_COMMAND` — defaults to `./Craftopia.x86_64`.

## Paths

- Recipe path: `warplans/craftopia/`
