# Natural Selection 2

PEON warplan for Natural Selection 2 (UWE Studio dedicated server).

## Stage

- `working` (validated 2026-12-28 via `naturalselection2.w6` deploy)

## Validation evidence

- Server installs anonymously with SteamCMD app **4940** (the dedicated-server
  app; the client app is 4920). No GSLT / Steam account required.
- Boot proof (from the deployed container's `log-Server.txt`):
  - `Connected to Steam servers after 1.3 seconds`
  - `Finished loading 'maps/ns2_tram.level'`
- NS2 does **not** answer A2S_INFO queries (it lists via the Steam server
  browser), so the ready-log lines above are the serving proof.

## How it works

- `STEAM_ID=4940`; the umlatt/steamcmd entrypoint installs it like any other
  steamcmd recipe.
- `actions/server_start` launches `x64/server_linux` with
  `-name/-port/-map/-limit` from env, and **must** export
  `LD_LIBRARY_PATH` including `$INSTALL_DIR/x64` — otherwise
  `libSpark_Network.so` fails with
  `undefined symbol: SteamInternal_GameServer_Init_V2`.
- First boot downloads workshop hotfix mods (NSL Badges) and hashes
  consistency data; full readiness takes a few minutes.
- NS2 also binds UDP on PORT+1 internally; expose it if clients report
  connection issues.

## Defaults

- Map: `ns2_tram`, max players: 16 (ranking requires >= 12 slots).
- Port: 27015 tcp/udp canonical; re-base the server `config.json` port group
  on shared hosts if taken.
