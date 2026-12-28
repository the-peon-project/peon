# Just Cause 3 (JC3:MP Multiplayer Dedicated Server)

Validated PEON warplan for the Just Cause 3 Multiplayer community mod
dedicated server (JC3:MP).

## Stage

- `validated` (2026-12-28, wave 6, live PEON host)

## Facts

- Steam app **619960** — "Just Cause™ 3: Multiplayer - Dedicated Server",
  type `Tool`, `freetodownload=1`. Anonymous SteamCMD installs it with no
  license wall (verified: `Success! App '619960' fully installed`, linux
  depot 619962, ~356 MB).
- The base game (225540) and the free client mod (619910) are NOT needed
  server-side; joining clients need them.
- Server is self-hosted (Steam networking); no vendor backend dependency.
 JC multiplayer's old GFWL-style dead-service class does NOT apply here —
  this is the living community mod, and the server logs
  `Connected to Steam successfully`.

## Ports

- `4200/udp` game traffic (`PORT`)
- `4201/udp` Steam Game Server query (`QUERYPORT`)
- `4203/tcp` client package downloads (`HTTPPORT`)
- `steamPort` 4202 is internal to steamclient (not exposed)

## Runtime notes

- The `Server` binary requires `libatomic.so.1`, absent from the
  `umlatt/steamcmd` base image. `actions/server_start` fetches the
  `libatomic1` .deb via `apt-get download` (apt lists/cache redirected to
  `/tmp/jc3-apt` so it works as non-root uid 1000) and unpacks it with
  `dpkg-deb -x` into `$INSTALL_DIR/.libs`, then exports `LD_LIBRARY_PATH`.
- `config.json` is written next to the binary on first run only
  (name/ports from env); later runs keep the persisted file.
- Ready lines: `[Server] [info] Server successfully started up, awaiting
  connects...` then `[Server] [info] Connected to Steam successfully`.

## Required before promotion to working

1. ~~Set dedicated server app id (`STEAM_ID`).~~ Done: 619960.
2. ~~Set startup command (`STARTUP_COMMAND`).~~ Done: `./Server`.
3. ~~Validate ports, persistence volumes, and health checks.~~ Done.