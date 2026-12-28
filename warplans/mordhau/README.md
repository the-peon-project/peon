# Mordhau

PEON warplan for a Mordhau dedicated server.

## Stage

- `working` (validated 2026-12-28, wave 6)

## Facts

- Game app id: **629760** (paid).
- Dedicated server app id: **629800** — a free Steam "Tool"; anonymous SteamCMD
  login installs the FULL Linux server (~5.5 GB, `Success! App '629800' fully
  installed`). No license wall, no GSLT needed to serve.
- Launch: `Mordhau/Binaries/Linux/MordhauServer-Linux-Shipping` from its
  binaries dir with `-port=<PORT> -queryport=<PORT_2> -hostname=<SERVER_NAME> -log`
  (optional `-map=<MAP>`).
- Ports: 7777/udp (game), 15000/udp (beacon - Mordhau hardcodes its beacon port
  to 15000; the `-queryport` flag does not move it).

## Optional environment (add to the server config.json environment)

- `MAP` — starting map (e.g. `FL_Grad`, `TDM_Camp`, `SKM_Grad`). Unset uses the
  server default rotation.
- `STARTUP_COMMAND` — full-command override for `server_start`.

Do NOT add null-valued keys to plan.json `environment`: the deployed orc renders
them as the literal string `None`.

## Notes

- The server process needs a working Steam runtime (steamclient); if
  SteamAPI init fails headless the server will not bind its game port.
