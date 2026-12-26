# Barotrauma

PEON warplan for the Barotrauma dedicated server.

## Stage

- `tested` (validated end-to-end on the PEON host, 2026-12-26)

## Recipe

- Steam app: `1026340` (Barotrauma Dedicated Server — free tool, anonymous install; the paid game is app `602960`).
- Binary: `./DedicatedServer` in the install root; CLI flags `-name`, `-port`, `-queryport`, `-maxplayers` override `serversettings.xml`.
- Ports: UDP `27015` (game), UDP `27016` (query) — per the official wiki.
- Serving marker: `Server started` in the container log.

## Linux notes

- The server requires `~/.local/share/Daedalic Entertainment GmbH/Barotrauma/` to exist; `server_start` symlinks it at the persistent user volume (`/home/steam/baro-data`).
- If the log shows `InitGameServer returned false`, a 64-bit `steamclient.so` must resolve from `~/.steam/sdk64/`; `server_start` cmp-guards a copy of the game's `linux64/steamclient.so` there.
- Ref: https://barotraumagame.com/wiki/Hosting_a_Dedicated_Server

## Paths

- Recipe path: `warplans/barotrauma/`