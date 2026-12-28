# Half-Life 2: Deathmatch

This is a **working** PEON warplan for Half-Life 2: Deathmatch.

## Stage

- `working` — serves A2S queries (re-examined 2026-12-28, wave 7)

## Wave-7 re-examination (2026-12-28)

Wave 6 classified this blocked (upstream-broken: game module never reached serving state). Wave 7 re-tested on the live host and the server **serves**: with the same recipe (64-bit launcher, dm_lockdown, sv_lan 1, anonymous login), `srcds_linux64` fully starts and answers A2S_INFO with the game-module hostname and map ("HalfLife2Deathmatch" / "dm_lockdown", protocol 17), stable across an initial launch AND a full container restart, over 8+ minutes of polling. The `Script not found (scripts/vscripts/mapspawn.nut)` line still appears, and `SV_ActivateServer` is NOT printed — wave 6 treated the missing activation log line as the blocker signal, but A2S serving proves the game module is fully functional; the log line is not a reliable serving indicator for this build. Caveat: wave 6 observed activation exactly once in ~8-9 launches (flaky); wave 7 observed serving on 2/2 launches, so the flakiness may have been environmental or resolved by Valve's DS-file changes (current branch buildid 27426654 vs 11345306/9371887 tried in wave 6, though the engine version string still reports 11345306). If a future deploy stalls with no A2S reply, retry before re-classifying.

## History (wave 6, 2026-12-28)

- MAP `de_dust` -> `dm_lockdown`: de_dust is a Counter-Strike map HL2:DM does not ship; the 2004-era engine looped forever on `openat de_dust.bsp ENOENT` and never entered the game loop. `server_start` now guards GAME_MAP and falls back to dm_lockdown when the requested .bsp is absent.
- RETRACTED the prior wave-3 diagnosis (`i386 libs missing` / `steam_api incompatibility`): the i386 libs install cleanly and the preferred 64-bit launcher needs none of them — i386 was never the blocker.

## Notes

- LAN mode: launched with `+sv_lan 1`. Public-Internet serving of this VAC-protected title would require a GSLT (`+sv_setsteamaccount`), which PEON does not provision — but that is not the current blocker (upstream activation is).

## Paths

- Recipe path: `warplans/halflife2deathmatch/`
