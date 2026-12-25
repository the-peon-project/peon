# Double Action: Boogaloo

Dedicated server recipe for **Double Action: Boogaloo**, a Source engine
(SDK 2013) stylized action shooter.

## Stage

- `tested` (validated on a live PEON host, 2026-12-25)

## Facts

- Dedicated server app: **317800** (`Double Action Dedicated Server`, Tool;
  Windows depot 317801 + shared mod depot 317364). Client game app 317360,
  gamedir `dab`.
- **Wine required**: the app's only Linux server build (depot 317802, a 2014
  Source SDK 2013 drop) segfaults at startup on modern hosts (crash in
  `BreakpadMiniDumpSystemInit`), and the shared mod depot ships Windows game
  binaries only (`dab/bin/server.dll`, no `server.so`). The recipe therefore
  installs with `OS_TYPE=windows` (forces `@sSteamCmdForcePlatformType
  windows` in the image's `02_game_server`) and runs the Windows `srcds.exe`
  under Wine (`umlatt/steamcmd-winehq` image), the same approach as the
  LANCommander DAB container.
- Install: anonymous SteamCMD, `force_install_dir` lands files directly in
  the data volume.
- Start: `wine srcds.exe -game dab -console -toconsole -condebug +sv_lan 1
  +map da_rooftops ...` from the install dir. LAN mode (`sv_lan 1`) is used
  because PEON does not provision Game Server Login Tokens. The stock
  `dab/cfg/server.cfg` is overwritten at start (it would otherwise override
  command-line cvars and set `sv_lan 0`).
- Wine quirks handled in `server_start`:
  - `wineboot --init` hangs when `DISPLAY` is set (X11 driver deadlock in
    wine 11) — the prefix is built/verified with **no display**, then Xvfb
    and `DISPLAY` are started for the game.
  - A half-built prefix (from a timed-out first wineboot) makes every later
    start fail with `could not load kernel32.dll`; a functional wine health
    probe (`wine cmd /c exit 0`) triggers a clean rebuild, killing stray
    `wineboot.exe`/`wineserver` first.
- Port: 27015 tcp/udp (A2S + game traffic; RCON shares TCP 27015).
- Serving proof: A2S_INFO challenge round-trip returns name/map/folder
  (`dab`), plus `Network: ... mode MP, dedicated Yes, ports <port> SV` in
  `da_info/console.log` (`-condebug` write path, next to `dab/`).
- Shipped maps: da_cocaine, da_doubletrouble, da_holdingcell, da_megachat,
  da_morgendorffer, da_official, da_rooftops, da_sacred, da_streets,
  da_trainingday.
- Game files, cfg persist in `dab/` (user volume).

## Paths

- Recipe path: `warplans/doubleactionboogaloo/`