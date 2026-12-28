# Left 4 Dead

This is a **working** PEON warplan for Left 4 Dead (L4D1).

## Stage

- `working` — validated 2026-12-28 (wave 7 re-examination)

## Why it was (wrongly) blocked before

Wave 6 classified this as a license wall after probing the *game* app 500
(`ERROR! Failed to install app '500' (No subscription)`) and concluding no free
dedicated-server tool exists. That was wrong: like L4D2 (app 222860, catalog
`working`), L4D1 has a separate free Valve DS tool — **Steam app 222840
"Left 4 Dead Dedicated Server"** (type Tool, parent 500, `freetodownload=1`,
oslist windows,linux; Linux depot 222843, main depot 222841 ~8.6 GB). Anonymous
SteamCMD install verified: `Success! App '222840' fully installed.`

Note: plain `app_update 222840` from a Linux steamcmd first fails with
`Missing configuration` (the app only declares a Windows launch config); the
umlatt/steamcmd image's `02_game_server` passes `+@sSteamCmdForcePlatformType
linux`, which resolves it. Verified 2026-12-28.

## Configuration

- `STEAM_ID=222840` (DS tool, anonymous-installable)
- `STARTUP_COMMAND`: `./srcds_run -game left4dead -console -toconsole +sv_lan 1
  +maxplayers $$MAXPLAYERS +map $$MAP -port $$PORT` (deployed-orc env values are
  `$$`-pre-escaped)
- Default map `l4d_hospital01_apartment` (No Mercy c1m1)
- `actions/init_custom` installs the i386 runtime libs the 32-bit srcds needs
  (same approach as the DoD:S recipe) and links `steamclient.so` into
  `.steam/sdk32`.
- Game port 27015 tcp/udp.

## Paths

- Recipe path: `warplans/left4dead/`