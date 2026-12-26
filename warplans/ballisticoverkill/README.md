# Ballistic Overkill

PEON warplan for the Ballistic Overkill dedicated server.

## Recipe

- Dedicated server app: `416880` (free Steam tool app, anonymous login; the
  paid game app `296300` is not needed server-side).
- Install: steamcmd native Linux, files land in the `BODS/` installdir under
  the data volume. Binary: `BODS.x86_64` (or the 32-bit `BODS.x86` on older
  depots; `server_start` handles both and adds the 32-bit steam libs to
  `LD_LIBRARY_PATH` when needed).
- Launch: `BODS.x86_64 -batchmode -nographics -dedicated` (per LinuxGSM
  boserver defaults).
- Config: `config.txt` in the server folder (key=value). It is overwritten by
  steamcmd updates, so `server_start` regenerates it from the environment on
  every start: `ServerName`, `ServerPort`, `QueryPort`, `MaxPlayers`,
  `GameMap`, `GameMode`, `MatchTime`, `Autobalance`, `Password`.
- Ports (documented defaults): game `27015` (ServerPort), query `27016`
  (QueryPort). Shift the runtime port group if held.
- Serving evidence: game and query ports listening; the query port speaks the
  Valve A2S protocol per LinuxGSM (`querytype="protocol-valve"`).

## Paths

- Recipe path: `warplans/ballisticoverkill/`