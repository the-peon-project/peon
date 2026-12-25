# Colony Survival

PEON warplan for the Colony Survival dedicated server.

## Stage

- `validated` (deployed and serving-verified on PEON UAT, 2026-12-25)

## How it works

- Steam tool app **748090** (free, anonymous login; the paid game is app 366090 and is not needed).
- Native Linux headless binary `colonyserver.x86_64` (`-batchmode -nographics`).
- Ports: game **27004**, Steam **27005** (community-egg defaults; shift the runtime port group if held).
- Worlds persist in `gamedata/savegames/<WORLD_NAME>` (user volume).
- Serving marker: `Starting networking type` in the container log.

## Paths

- Recipe path: `warplans/colonysurvival/`
