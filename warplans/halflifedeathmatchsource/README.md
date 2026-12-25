# Half-Life Deathmatch: Source

Half-Life Deathmatch: Source is the classic Half-Life 1 deathmatch rebuilt
on the Source engine (TF2 engine branch) — free-for-all (or team) deathmatch
on stock maps like `crossfire`, `boot_camp`, `frenzy`, and `rapidcore`.

## Recipe

- **Install:** SteamCMD app `255470` ("Half-Life Deathmatch: Source
  Dedicated Server", Linux depot available; anonymous login, no GSLT
  required).
- **Launch:** `./srcds_run -game hl1mp` from the install dir
  (`/home/steam/steamcmd/data`); default map `crossfire`, max 16 players.
- **Ports:** `27015` tcp/udp (game traffic + A2S query; RCON shares TCP).
- **Persistence:** the game module directory `hl1mp/` (maps, cfg, logs) is
  bind-mounted as the `user` volume.
- **Env:** `SERVER_NAME` (required at deploy), `MAP` (default `crossfire`),
  `MAX_PLAYERS` (default 16).

### 32-bit runtime

The Linux server binary is 32-bit (linux32 srcds). `init_custom` installs
the i386 runtime libraries it links against (libc, libstdc++, libcurl-gnutls,
tcmalloc, ncurses/tinfo, SDL2) — the base `umlatt/steamcmd` image only
carries what steamcmd itself needs. Debian trixie has no ncurses5/tinfo5,
so the v6 sonames are symlinked to the v5 names.

### The server_srv.so symlink

The dedicated engine loads game code from `hl1mp/bin/server_srv.so`, but the
mod ships only `server.so`. Without the alias the server segfaults during
engine init (`CModAppSystemGroup::Create`). `server_start` creates the
symlink idempotently on every start.

## Stage

- `working` — validated end-to-end on PEON (install, serve, A2S query
  verified on the published port, teardown).

## Paths

- Recipe path: `warplans/halflifedeathmatchsource/`