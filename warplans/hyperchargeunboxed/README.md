# HYPERCHARGE: Unboxed

A PEON warplan for the **HYPERCHARGE: Unboxed** dedicated server.

## Stage

- `working` (validated 2026-12-28, wave 6)

## Facts

- Game app: `523660` (HYPERCHARGE: Unboxed, paid).
- Dedicated server app: `1045940` — a Steam `Tool` with `"freetodownload": "1"`
  and parent `523660`. Anonymous SteamCMD installs the FULL Linux server
  (depot 1045942, ~205 MB download / ~735 MB installed). No GSLT required.
- Engine: Unreal Engine 4.26. Launcher script `UnboxedServer.sh` in the install
  root; binary `Unboxed/Binaries/Linux/UnboxedServer-Linux-Shipping`.

## Ports

- `PORT` — UDP game port, default `7777`. UE 4.26 binds only this one socket;
  the `-queryport` flag is ignored by this game (no A2S endpoint). The server
  registers presence with the game backend and is joinable by direct connect.

## Required environment

- `SERVER_NAME` — hostname shown by the server (provided at create time).
- `STEAM_ID` — `1045940` (preset in plan.json).
- `STARTUP_COMMAND` — optional override; default
  `./UnboxedServer.sh -log -port=$$PORT -stdout`.

## Ready-log lines

- `LogNet: GameNetDriver IpNetDriver listening on port <port>`
- `LogUnboxed: --------------[REGISTER SERVER]-------------`
- `LogUnboxed: ... UpdatedServerPresence: Address(<ip>:<port>) InviteCode(<code>) ...`

## Notes

- `$$`-pre-escape rule applies to `STARTUP_COMMAND` (`$$PORT`) because the
  deployed orc writes env values verbatim into docker-compose.yml.
