# Call of Duty 2

This is an **untested** PEON warplan scaffold for Call of Duty 2.

## Stage

- `untested` - **FAILED validation (2026-12-26): install-auth/asset blocker**

## Why it cannot be completed

1. **No Steam dedicated-server app exists.** CoD2 predates the DS-tool era;
   Steam only has the game app `2630` (paid, `is_free=false`; Windows depots
   2631-2668 + macOS 231931-231933, **no Linux depot**). There is no
   MW3-style `Dedicated Server` tool app (compare 42750 / 545990).
2. **Anonymous install is refused.** Verified with `umlatt/steamcmd:latest`:
   `+login anonymous +app_update 2630` ->
   `ERROR! Failed to install app '2630' (No subscription)`.
3. **The official free Linux DS binary works, but needs owned game files.**
   Activision's `cod2-lnxded-1.3` server package (free 2006 download,
   archive.org mirror) is a 32-bit i386 ELF. With i386 runtime libs and the
   gcc3 `libstdc++.so.5` compat libs (icculus.org gcc3-libs, same treatment
   as battlefieldvietnam) the engine starts on modern Debian:
   `CoD2 MP 1.3 build linux-i386` + `FS_Startup` loads `main/iw_15.iwd`.
   It then fails: `ERROR: No languages available because no localized assets
   were found` / `Sys_Error: Couldn't load default_localize_mp.cfg`. The
   package ships only `iw_15.iwd` (1.3 patch pak); the ~3.5 GB of game data
   (`main/iw_00..iw_14.iwd` + `localized_english_iw*.iwd`) must be copied
   from an owned/installed copy of the game (official README.linux) - i.e. a
   licensed Steam account (app 2630) or retail media. PEON never obtains
   credentials; no legitimate anonymous asset source exists.

## Empirical evidence (2026-12-26)

- `docker run --rm --entrypoint bash umlatt/steamcmd:latest` +
  `steamcmd.sh +login anonymous +app_update 2630 validate +quit` ->
  `ERROR! Failed to install app '2630' (No subscription)`.
- Direct `cod2_lnxded` run (i386 libs + gcc3-libs, port 28960,
  `+set dedicated 1 +map mp_toujane`) -> engine banner + FS_Startup, then
  `Sys_Error: Error during initialization: Couldn't load default_localize_mp.cfg.`
- No container was deployed: the blocker is absolute (assets unobtainable
  anonymously), so a deploy would only reproduce the proven Sys_Error.

## Required before promotion to working

1. A source for CoD2 game assets (`iw_00..iw_14.iwd`, `localized_*.iwd`)
   that does not require Steam ownership or retail media (none found).
2. `init_custom`: download `cod2-lnxded-1.3` tarball + gcc3-libs, install
   i386 runtime libs (`libc6:i386 libstdc++6:i386 libgcc-s1:i386`), symlink
   `libstdc++.so.6` -> `libstdc++.so.5` (or ship the gcc3 libs).
3. `server_start`: `./cod2_lnxded +set fs_basepath <dir> +set dedicated 2
   +set net_port $PORT +set sv_punkbuster 0 +exec server.cfg +map <map>`
   (canonical CoD-family game port 28960/udp).
4. Validate ports, persistence volumes, and health checks.

## Paths

- Recipe path: `warplans/callofduty2/`
