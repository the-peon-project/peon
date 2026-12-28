# Just Cause 2

A PEON warplan for the **Just Cause 2** multiplayer dedicated server (JC2-MP).

## Stage

- `1.0.0` — validated end-to-end on the live PEON host (wave 6, 2026-12-28).

## How it works

- **Steam app `261140`** ("Just Cause 2: Multiplayer - Dedicated Server") — a free
  *Tool* (`"type": "Tool"`, `"freetodownload": "1"`), so anonymous SteamCMD login
  installs it (verified: `Success! App '261140' fully installed`, ~30 MB). The paid
  game app `67280` returns no anonymous depots and is **not** what gets installed —
  there is no license wall for serving.
- This is the **JC2-MP community multiplayer mod's** standalone dedicated server
  (`Jcmp-Server`), **not** a Games-for-Windows-Live server. It serves without any
  vendor online service: `SteamAPI_Init()` fails harmlessly at boot and the server
  runs and serves anyway. No GSLT is required for serving or querying.
- The entrypoint installs into `$INSTALL_DIR` (`/home/steam/steamcmd/data`);
  `actions/server_start` seeds `config.lua` (from `default_config.lua`) and
  `scripts/` (from `default_scripts/`) on first run, points `BindPort`/`Name` at the
  PEON-assigned `$PORT`/`$SERVER_NAME`, then launches `./Jcmp-Server`.
- Ports: `PORT` (game + query, **UDP only**, default 27015). The server also opens
  `BindPort+1` (27016) internally for its sync channel, but serving/queries are
  answered on `PORT`. On shared hosts re-base the runtime port group if 27015 is
  taken (server_start honors `$PORT`).

## Recipe fixes required to go from scaffold → working

1. **`config.lua` + `scripts/` seeding** — the server aborts with
   `Unable to locate config.lua. Please read server_readme.txt` unless `config.lua`
   exists; Lua modules load from `scripts/`. `server_start` seeds both from the
   shipped defaults on first run. (The `-bindport` CLI flag is ignored by this
   build — `config.lua` `BindPort` is authoritative, so it is sed-edited.)
2. **Executable-stack patch on `steamclient.so`** — the bundled 32-bit
   `steamclient.so` carries an executable-stack (`PT_GNU_STACK` RWX) program header
   that the host kernel refuses to map:
   `steamclient.so: cannot enable executable stack as shared object requires:
   Invalid argument`. That made `SteamGameServer_Init()` fail and the server abort
   with `Unhandled exception during server startup: SteamGameServer failed to
   initialize`. `server_start` clears the `PF_X` bit on `PT_GNU_STACK` with perl
   (idempotent; same effect as `execstack -c`).
3. **UDP-only port** — the scaffold declared `27015 tcp/udp`; the server has no TCP
   listener, so the port group is `27015/udp`.

## Verified behavior (wave 6)

- Anonymous install: content is NOT license-gated (app 261140 is a freetodownload
  Tool).
- Serving proof: log line `Server started up successfully`, the process binds
  `0.0.0.0:27015/udp` (+ `27016/udp`), all default Lua modules load
  (`Module <name> loaded successfully`), and a JC2-MP GameSpy-style query replies —
  challenge `FE FD 09` then `FE FD 00 <challenge> FF FF FF 02` returns
  `hostname`, `maxplayers`, `numplayers`, `version` (this is the protocol gamedig's
  `jc2m` module uses).
- NOT a vendor-backend-shutdown case (cf. memoriesofmars): JC2-MP has its own
  standalone server and does not depend on a retired vendor backend to bind/serve.

## Paths

- Recipe path: `warplans/justcause2/`