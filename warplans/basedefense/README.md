# Base Defense

The PEON war plan used to deploy a Base Defense dedicated server.

## Documentation

- PEON docs: http://docs.warcamp.org/games/
- Recipe path: `warplans/basedefense/`

## Notes

- This recipe uses the `umlatt/steamcmd` PEON runtime mode.
- Base Defense is a Half-Life (GoldSrc engine) co-op base-defense mod. The dedicated
  server is Steam app `817300` (Linux), installed anonymously.
- Game files install flat into `/home/steam/steamcmd/data`; the `bdef/` mod directory
  holds configs/saves and is persisted via the `~!/user` volume.
- The GoldSrc game port is a launch parameter (`-port`, default `27015/udp`), wired
  from the plan `PORT` in `actions/server_start`. Map and player cap are controlled
  through the `MAP` and `MAXPLAYERS` environment settings.