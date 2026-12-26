# American Truck Simulator

PEON warplan for the **ATS Convoy Dedicated Server** (SCS Software multiplayer
mode for American Truck Simulator).

## Recipe

- Steam app: `2239530` (free tool; the paid game is app `270880` and is NOT
  required server-side). Anonymous SteamCMD login, no GSLT.
- The server cannot generate map data: it needs `server_packages.sii` +
  `server_packages.dat` in its home dir. `init_custom` seeds the community
  default base-map pair (LsHallo/ets2-dedicated-convoy-server, map `usa`, no
  DLC/mods) and apt-gets `libatomic1`/`libx11-6`. Replace the pair with your
  own `export_server_packages` export for custom maps/mods.
- Ports: connection `27015` tcp/udp, query `27016` tcp/udp (SCS defaults).
- Server home is redirected via `XDG_DATA_HOME` to the user volume
  (`~!/user` -> `/home/steam/ats-data`, subdir `American Truck Simulator`).
- `server_start` writes `server_config.sii` from env (lobby name, ports,
  max players - engine-capped at 8), links steamcmd's 64-bit
  `steamclient.so` onto `~/.steam/sdk64`, launches `amtrucks_server
  -nosingle`, and mirrors `server.log.txt` into the container log.
- Without a logon token the session uses an anonymous Steam account; the
  Convoy search id changes every restart (direct join by id still works).
- Serving marker: session/start lines in `server.log.txt` plus 27015/27016
  bound. The server does not speak A2S.

## Paths

- Recipe path: `warplans/americantrucksimulator/`