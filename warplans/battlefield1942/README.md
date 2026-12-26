# Battlefield 1942

A Battlefield 1942 (v1.61) dedicated server for PEON.

## Stage

- `1.0.0` (validated 2026-12-26)

## Install

BF1942 is **not distributed via Steam** (no app id exists). `actions/init_custom`
downloads the community-hosted Linux dedicated server tarball from
`files.bf1942.online` into the data volume, installs the i386 runtime libraries
the 2004-era 32-bit binary needs (libc6 + ncurses5/tinfo5 sonames, dystopia/fof
pattern), creates the required `bf1942_lnxded` symlink, and touches
`/actions/.update` so the entrypoint skips the Steam install steps.

Install procedure reference: https://github.com/hootmeow/bf1942-linux (MIT).
Game assets remain © Electronic Arts / DICE.

## Ports

| Port | Default | Env | Notes |
|---|---|---|---|
| Game | 14567/udp | `PORT` | players connect (`game.serverPort`) |
| Query | 23000/udp | `QUERYPORT` | GameSpy browser queries (`game.gameSpyPort`) |

The server also binds an internal ASE port (game port + 123) which is not
published.

## Configuration

`actions/server_start` rewrites `mods/bf1942/settings/serversettings.con`
from env on every start (the server rewrites the file on shutdown):
server name, game port, query port, max players. Map rotation lives in
`mods/bf1942/settings/maplist.con` (shipped default: berlin GPM_CQ).

## Validation

Serving proof is a GameSpy query, not a log line — the console is silent:

```
printf '\\status\\' | netcat -u -w2 <host> 23000
```

expects a reply containing `\gamename\bfield1942\gamever\v1.61\hostname\...
\mapname\berlin\...`.

## Paths

- Recipe path: `warplans/battlefield1942/`