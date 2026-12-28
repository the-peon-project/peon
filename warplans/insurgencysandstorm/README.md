# Insurgency: Sandstorm

A PEON warplan for the **Insurgency: Sandstorm** dedicated server.

## Stage

- `1.0.0` — validated end-to-end on the live PEON host (wave 6, 2026-12-28).

## How it works

- **Steam app `581330`** ("Insurgency: Sandstorm Dedicated Server") — a free *Tool*
  whose parent is the paid game app `581320`. Anonymous SteamCMD login installs
  the FULL server including all map content (verified: ~5.0 GB,
  `Success! App '581330' fully installed`, LinuxServer `.pak` chunks mount and
  the server boots and serves). No license wall, no GSLT required for serving.
- The entrypoint installs into `$INSTALL_DIR` (`/home/steam/steamcmd/data`);
  `actions/server_start` launches
  `Insurgency/Binaries/Linux/InsurgencyServer-Linux-Shipping` from the binaries
  directory (Unreal resolves its `../../../Insurgency/...` config/pak paths from
  the CWD) with the travel string `<MAP>?Scenario=<SCENARIO>`.
- Ports: `PORT` (game, UDP, default 27102) and `PORT_2` (query, UDP, default
  27131 — answers Source A2S). On shared hosts re-base the runtime
  `config.json` port group if either is taken (server_start honors
  `$PORT`/`$PORT_2`).
- `MAP` / `SCENARIO` env vars select the map and scenario (defaults:
  `Oilfield` / `Scenario_Refinery_Checkpoint_Security`). A wrong scenario name
  does not error — the server silently falls back to its default scenario.
- `STARTUP_COMMAND` (optional, add to the server config.json environment) is a
  full-command override; the built-in launch runs when it is unset.

## Verified behavior (wave 6)

- Anonymous install: content is NOT license-gated (unlike the nucleardawn
  content-gate pattern).
- Serving proof: `LogNet: GameNetDriver ... IpNetDriver listening on port <PORT>`
  plus a Source A2S query reply on the query port carrying the hostname, map
  (`Oilfield`) and game (`Insurgency: Sandstorm`).
- Note: the server logs `SteamAPI_Init(): Loaded local 'steamclient.so' OK` —
  unlike some UE4 titles (e.g. battalionlegacy) it does NOT require a full
  Steam-client session; headless anonymous serving works.
- Voice-chat (Redstone) `ClientTimeout` log lines are benign for a server with
  no connected players.

## Paths

- Recipe path: `warplans/insurgencysandstorm/`
