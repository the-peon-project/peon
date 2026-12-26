# BATTALION: Legacy

A PEON warplan for the BATTALION: Legacy dedicated server (Unreal Engine 4, Bulkhead).

## Stage

- `recipe complete; serving unproven` (app 805140 dedicated server tool, anonymous
  install + launch verified; server stalls before session creation - see NOTES
  in plan.json)

## How it works

- Installs Steam app **805140** (BATTALION: Legacy Dedicated Server, free tool,
  anonymous login). The game itself is app 489940 and is NOT installed.
- Launches `Battalion/Binaries/Linux/BattalionServer-Linux-Shipping` directly
  (Pterodactyl-egg style): `Battalion -SteamServerName=... -Queue=Wartide
  -QueryPort=... -port=... -Log`.
- Ports: game 7777/udp + Steam query 27015/udp (shift the runtime port group
  if 27015 is held by a sibling validation).
- Config: `BattalionServer/Battalion/Config/DefaultGame.ini` (copy it, do not
  edit; updates overwrite). Saves/config/logs: `BattalionServer/Battalion/Saved`
  (mounted at `~!/user`).

## Paths

- Recipe path: `warplans/battalionlegacy/`