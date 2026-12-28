# Half-Life 2: Deathmatch

This is a **blocked (upstream)** PEON warplan for Half-Life 2: Deathmatch.

## Stage

- `blocked` — upstream game/build issue (NOT a recipe, orc, base-image, or license problem)

## Why blocked

The dedicated server installs anonymously (Steam app 232370, freetodownload) and, with a valid map, the engine fully loads the game module — but the HL2DM game module (`server_srv.so`) never reaches serving state: across ~8-9 launches it stalls right after `Script not found (scripts/vscripts/mapspawn.nut)` and never prints `SV_ActivateServer` (activation observed exactly once, unreproducible; A2S gets no reply — the engine recvfrom the query but never sendto a reply). This matches the HL2DM dedicated-server files being upstream-broken after the 20th-anniversary update — a game/build issue beyond recipe-level repair. PEON cannot fix it without an upstream fix or a specific working build.

## What was fixed (2026-12-28, wave 6)

- MAP `de_dust` -> `dm_lockdown`: de_dust is a Counter-Strike map HL2:DM does not ship; the 2004-era engine looped forever on `openat de_dust.bsp ENOENT` and never entered the game loop. `server_start` now guards GAME_MAP and falls back to dm_lockdown when the requested .bsp is absent.
- RETRACTED the prior wave-3 diagnosis (`i386 libs missing` / `steam_api incompatibility`): the i386 libs install cleanly and the preferred 64-bit launcher needs none of them — i386 was never the blocker.

## Notes

- LAN mode: launched with `+sv_lan 1`. Public-Internet serving of this VAC-protected title would require a GSLT (`+sv_setsteamaccount`), which PEON does not provision — but that is not the current blocker (upstream activation is).

## Paths

- Recipe path: `warplans/halflife2deathmatch/`
