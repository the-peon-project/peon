# Deathmatch Classic

PEON warplan for a **Deathmatch Classic** (GoldSrc / Half-Life 1 mod) dedicated server.

## How it installs

Deathmatch Classic does not have its own dedicated-server app. It is a
**conditional mod depot (depot 41, `mod dmc`) of the Half-Life Dedicated Server
app (90)**. PEON's stock `02_game_server` step runs a plain `app_update 90`,
which installs the HLDS engine but not the mod files, so `actions/server_start`
runs a supplemental SteamCMD pass with `+app_set_config 90 mod dmc` the first
time the `dmc/` mod content is missing, then launches:

```
./hlds_run -game dmc +maxplayers $MAXPLAYERS +map $MAP +port $PORT
```

- App id: `90` (Half-Life Dedicated Server), anonymous login.
- Mod content: `dmc/` directory inside the install dir (maps: `dmc_dm2`,
  `dmc_dm3`, `dmc_dm4`, `dmc_dm6`, `dmc_e1m2`, `dcdm5`, `p_se_3`).
- `~!/user` persists the `dmc/` mod dir (configs, custom maps).

## Ports

| Port | Protocol | Use |
|------|----------|-----|
| 27015 | udp | Game traffic (HLDS default) |
| 27015 | tcp | Query / RCON-style admin |

The orc re-bases the port group to avoid host collisions; `$PORT` is wired
into the launch line.

## Environment

| Var | Default | Notes |
|-----|---------|-------|
| `STEAM_ID` | `90` | HLDS app id (server-managed) |
| `SERVER_NAME` | — | Required at deploy |
| `MAP` | `dmc_dm2` | Stock map or any custom `dmc_*.bsp` |
| `MAXPLAYERS` | `16` | |

## Status

Validated end-to-end on the PEON host 2026-12-25 (deploy → serving logs →
clean teardown). Stock map confirmed present in the mod depot.