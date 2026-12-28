# Jedi Knight II: Jedi Outcast

This is an **untested** PEON warplan scaffold for Jedi Knight II: Jedi Outcast.

## Stage

- `blocked` (validated 2026-12-28, wave 6)

## Why blocked

1. **Steam license wall**: Jedi Outcast is app **6030** (paid, `is_free=false`). Anonymous
   SteamCMD: `ERROR! Failed to install app '6030' (No subscription)`. Known blocker class —
   needs a Steam account that owns the game.
2. **Standalone server needs retail paks**: the free Raven Linux `jk2ded` (1.04a/1.04b,
   mrwonko.de JK3Files mirror) binary runs in `umlatt/steamcmd` after installing i386 libs
   (`dpkg --add-architecture i386 && apt-get install libc6-i386 libstdc++6:i386 zlib1g:i386`)
   and putting the `libcxa.so.1` bundled in the 1.04b zip on the library path — but it then
   fails: `Sys_Error: Couldn't load mpdefault.cfg`. It requires `assets0.pk3`, `assets1.pk3`
   (retail) and `assets2.pk3` (1.03 patch), which only ship with the paid game.
3. **No free MP content**: the official 2002 demo is single-player only. JK2MV /
   LacledesLAN `gamesvr-jk2outcast` also require retail `assets0/1/2/5.pk3`.

## Required before promotion to working

1. A Steam account owning app 6030 (set `STEAM_ID=6030` + licensed steam login), or
   retail/patch pak files supplied out-of-band into the server's `base/` directory.
2. Then: i386 runtime + `libcxa.so.1` setup as above, `./jk2ded +exec server.cfg`,
   game port UDP 29070 (not 27015 — that scaffold port is wrong for JK2).

## Paths

- Recipe path: `warplans/jediknightiijedioutcast/`
