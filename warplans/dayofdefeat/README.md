# Day of Defeat

PEON warplan for a **Day of Defeat** (GoldSrc / Half-Life 1 mod) dedicated server.

## Stage

- `tested` — validated end-to-end on a live PEON host (2026-12-25).

## How it works

- Installs via SteamCMD app **90** (Half-Life Dedicated Server), which bundles the
  official GoldSrc mods including `dod` (depot 31, from app 30). Anonymous login.
- Launches `./hlds_run -game dod` from the HLDS install dir.
- Game port: **27015** (UDP, HL1/GoldSrc default).
- Persistent game/config state: `~!/user` → `/home/steam/steamcmd/data/dod`
  (server.cfg, mapcycle, custom content).

## Recipe knobs

| Env var | Default | Notes |
|---|---|---|
| `SERVER_NAME` | (required) | Display name |
| `MAP` | `dod_avalanche` | Any vanilla DoD map (dod_anzio, dod_caen, dod_donner, dod_flash, dod_kalt, ...) |
| `MAXPLAYERS` | `16` | Slot count |

## Paths

- Recipe path: `warplans/dayofdefeat/`