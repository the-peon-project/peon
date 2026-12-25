# Dystopia

A PEON warplan for the **Dystopia** dedicated server — a cyberpunk Source
engine mod built on the Half-Life 2 base (Puny Human).

## Stage

- `working` (validated end-to-end on a live PEON host)

## Facts

- Steam apps: **17585** (Dystopia Dedicated Server — what we install),
  17580 (client, not needed for hosting).
- Anonymous Steam login; **no GSLT required**.
- The Linux server is a **32-bit (linux32) srcds** binary. `init_custom`
  installs the i386 runtime libraries it links against (libcurl-gnutls,
  tcmalloc, ncurses/tinfo, SDL2) — the base `umlatt/steamcmd` image only
  carries what steamcmd itself needs. Debian trixie has no ncurses5/tinfo5,
  so the v6 sonames are symlinked to the v5 names (official guide's advice).
- Game port: **UDP 27015** (game traffic + A2S browser queries). RCON shares
  TCP 27015 — set a strong `rcon_password` in `dystopia/cfg/server.cfg` if
  you administer remotely.
- Start line: `./bin/srcds_run.sh -game "$INSTALL_DIR/dystopia" -console
  -toconsole -port $PORT +maxplayers $MAXPLAYERS +map $MAP +exec server.cfg`
  — note the launcher ships at `bin/srcds_run.sh` (not `./srcds_run` as the
  official guide says) and the `-game` path must be **absolute** or srcds
  exits instantly with no error.
- Config lives in `dystopia/cfg/` (persisted via the `~!/user` volume);
  standard Source logs land in `dystopia/logs/` (logging is off by default
  upstream; `server_start` enables it). Maps are `dys_*`
  (default: `dys_assemble`).

## Environment

| Var | Default | Notes |
| --- | --- | --- |
| `STEAM_ID` | `17585` | Dedicated server app id (server-managed) |
| `SERVER_NAME` | *(required)* | Hostname shown in the server browser |
| `MAP` | `dys_assemble` | Any `dys_*` map |
| `MAXPLAYERS` | `16` | Player slots |

## Paths

- Recipe path: `warplans/dystopia/`
- Reference: https://dystopia-game.com/serverguide.php