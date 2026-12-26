# Multi Theft Auto

PEON warplan for the Multi Theft Auto: San Andreas dedicated server.

## Stage

- `working` (validated end-to-end on the live PEON host)

## Notes

- MTA:SA is **not** distributed via Steam - no dedicated server app id
  exists. `STEAM_ID` is intentionally absent; `actions/init_custom`
  downloads the server tarball + base config from linux.multitheftauto.com
  and the default resources from mirror.multitheftauto.com, then touches
  `/actions/.update` so the entrypoint skips the SteamCMD steps
  (same pattern as `etlegacy`).
- Ports per the MTA wiki: game `22003/udp`, HTTP `22005/tcp`,
  ASE/game-monitor `22126/udp` (hardcoded to serverport+123 - shift it
  together with `PORT` if the port group is ever moved).
- The shipped `mtaserver.conf` is CRLF; `actions/server_start` seds only
  the tagged value lines (servername/serverport/httpport/maxplayers) and
  preserves line endings.
- The stock steamcmd image lacks `unzip`; `init_custom` installs it via
  apt-get (corekeeper pattern).
- Serving proof: `Server started and is ready to accept connections!` in
  the container log plus the documented ports listening. MTA does not
  speak A2S, so the game log + ports are the criterion.

## Paths

- Recipe path: `warplans/multitheftauto/`