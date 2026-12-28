# Insurgency

A PEON warplan for **Insurgency** (the 2013/2014 original by New World Interactive —
NOT Insurgency: Sandstorm, which is a separate recipe).

## Stage

- `working` (serving verified — see below)

## Steam app

- **DS tool: `237410`** ("Insurgency Dedicated Server") — a free **Tool**
  (`app_info_print`: `type=Tool`, `freetodownload=1`, `oslist windows,macos,linux`,
  public branch buildid 20000984). Anonymous SteamCMD installs the full Linux
  server (~9.4 GB, depot 237411, 42 maps). This is the same free-DS-tool pattern
  as the sibling `insurgencysandstorm` (app 581330).
- The retail **game** app is `222880` (paid) — it is NOT used; only the DS tool is.

## Launch

`srcds_run -game insurgency -strictportbind -ip 0.0.0.0 -port $PORT +sv_lan 1
+map $MAP -maxplayers 16 -norestart`

- `srcds_run` ships with **CRLF** line endings, so its `#!/bin/sh` shebang fails to
  exec; `server_start` normalizes it with `sed -i 's/\r$//'` first.
- `srcds_linux` is 32-bit (i386) but the `umlatt/steamcmd` image already carries the
  `/lib32` runtime — no extra i386 libs required.
- `sv_lan 1` = anonymous LAN mode; no GSLT is required. The game's Steamworks
  wrapper prints benign `[S_API FAIL] SteamAPI_Init()` lines in this mode.
- Ports: game port `$PORT` (tcp/udp, default re-based 27015→27045 on this host).
  `STARTUP_COMMAND` is an optional full-command override.

## Evidence (wave-7, 2026-12-28)

- **Anonymous install** of app 237410 succeeded via the deployed orc (exact
  `@sSteamCmdForcePlatformType linux ... +login anonymous +app_update 237410 validate`):
  ~9.4 GB depot installed, `srcds_run` + `insurgency/` game dir with 42 maps.
  (An early standalone probe hit a transient `ERROR! Failed to install app '237410'
  (Missing configuration)`; the identical command then installed cleanly — not a wall.)
- **Serving proof** — deployed `insurgency.w7` (port re-based 27015→27045) answered a
  Source A2S_INFO challenge handshake from the host:
  `A2S_INFO: name='Insurgency' map='embassy' folder='insurgency' game='Insurgency'`
  raw `\xff\xff\xff\xffI\x11Insurgency\x00embassy\x00insurgency\x00Insurgency\x00...\x10\x00dl\x00\x002.4.2.4\x00`
  (0/16 players, dedicated, Linux, version 2.4.2.4). No GSLT required.
- The game's Steamworks wrapper prints benign `[S_API FAIL] SteamAPI_Init()` lines in
  anonymous LAN mode; the server serves regardless.