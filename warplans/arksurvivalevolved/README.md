# ARK: Survival Evolved

A PEON warplan for an ARK: Survival Evolved dedicated server.

## Stage

- `1.0.0` — validated on a live PEON host (2026-12-26).

## Details

- Dedicated server app: `376030` (ARK: Survival Evolved Dedicated Server, anonymous install OK).
- Launches `ShooterGame/Binaries/Linux/ShooterGameServer` on the `MAP` env (default `TheIsland`) with BattlEye disabled.
- Ports: game `7777/udp`, raw `7778/udp`, query `27015/udp`, RCON `27020/tcp` (three port groups).
- Persistence: game saves/config live under `ShooterGame/Saved` (the `~!/user` volume).
- `server_start` self-heals an empty data dir by running `steamcmd app_update 376030` before launch.

## Paths

- Recipe path: `warplans/arksurvivalevolved/`