# Chivalry: Medieval Warfare

A PEON warplan for a Chivalry: Medieval Warfare dedicated server.

## Stage

- `working` (validated 2026-12-28, wave 6)

## How it works

- Installs Steam app **220070** ("Chivalry: Medieval Warfare Dedicated Server",
  a free `Tool` with `freetodownload=1`) anonymously via SteamCMD — the paid
  game (app 219640) is NOT needed.
- Runs `Binaries/Linux/UDKGameServer-Linux` from the `chivalry_ded_server`
  install dir with the launch URL `<MAP>?steamsockets?Port=$PORT?QueryPort=$PORT_2`.
- Key quirks handled in `actions/server_start`:
  1. Writes `steam_appid.txt` containing `219640` (the depot omits it; without
     it the query port never opens).
  2. Seeds `ServerName` into `~/.local/share/TornBanner/Chivalry/UDKGame/Config/PCServer-UDKGame.ini`.
  3. Launches from `Binaries/Linux` with its `lib/` on `LD_LIBRARY_PATH`.
- `[S_API FAIL] SteamAPI_Init() failed` console lines are normal for a
  dedicated server — not a startup failure.
- Proof of serving: an A2S_INFO reply on the query port (27015/udp).
  First map load takes ~1 minute; the query port opens ~20s after the
  `Starting: UDKGameServer-Linux` line.

## Environment

- `SERVER_NAME` (required)
- `MAP` (default `AOCTO-Battlegrounds_v3_P`; prefix selects mode: `AOCTO-` TO,
  `AOCTD-` TDM, `AOCLTS-` LTS, `AOCFFA-` FFA, `AOCKOTH-` Koth, `AOCDuel-`, `AOCCTF-`)
- `PORT` = 7780/udp game, `PORT_2` = 27080/udp query (server browser / A2S).
  Game defaults are 7777/27015; the recipe re-bases because the deployed orc's
  port picker is a no-op stub — re-base `plan.json` ports if those clash.
- `STARTUP_COMMAND` optional full-command override

## Paths

- Recipe path: `warplans/chivalrymedievalwarfare/`