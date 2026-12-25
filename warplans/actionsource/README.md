# Action: Source

PEON warplan for the **Action: Source** dedicated server — a free
Action-Half-Life-style multiplayer mod on the Source engine
(DS tool app 985050; base game app 977050 content ships via the shared
depot; gamedir `ahl2`).

## Stage

- `working` (validated end-to-end on a PEON host 2026-12-25: install → start → A2S serving → teardown)

## Recipe facts

- Dedicated server app id (`STEAM_ID`): **985050** (free Tool; anonymous install; pulls the shared content depot from game app 977050, ~3.8GB total).
- Launch: `./srcds_run -game ahl2 -console -toconsole +sv_lan 1 +map <MAP> +maxplayers <MAX_PLAYERS> +hostname "<SERVER_NAME>" -port <PORT>`
- Game port: **27015** tcp/udp (A2S + game traffic).
- Persistence: game files / cfg / logs live in `ahl2/` (the `~!/user` volume).
- Default map `act_airport`, max 20 players (LinuxGSM defaults).

## Operating notes (validated)

- **Console is quiet.** After the breakpad / `[S_API FAIL] SteamAPI_Init()`
  lines (benign) the console prints nothing further, and `ahl2/logs` stays
  0 bytes even while serving. The definitive serving proof is a **live A2S
  query**, not a log line.
- **A2S quirk on this old engine build.** An `0x56` ('V') A2S_INFO query
  returns an `0x41` challenge, but resending with the challenge token
  appended returns the challenge *again* (the standard round-trip does not
  complete). The `0x54` ('T') variant with `Source Engine Query` returns the
  full info reply directly; `A2S_PLAYER` (`0x55` + token) works. Reply
  payloads are `ffffffff`-prefixed on this build.
- **No i386 init_custom needed.** The engine is 32-bit, but the
  `umlatt/steamcmd` base image's i386 bits suffice; the mod's libs resolve
  from the game `bin/` dir via `LD_LIBRARY_PATH`.
- **LAN mode without a GSLT.** `sv_lan 1` is the PEON default so the server
  serves anonymously; PEON does not provision GSLTs. For public internet
  listing add a GSLT (`sv_setsteamaccount`) and switch to `sv_lan 0`.
- Hostname shown in the server browser comes from `ahl2/cfg/server.cfg`
  (written by `server_start`); the `+hostname` launch arg alone can be
  overridden by a shipped cfg.

## Paths

- Recipe path: `warplans/actionsource/`