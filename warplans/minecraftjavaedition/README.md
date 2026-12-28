# Minecraft: Java Edition

PEON warplan recipe for a Minecraft: Java Edition dedicated server.

## Stage

- `working` (validated end-to-end 2026-12-28)

## How it works

Minecraft Java Edition is NOT distributed via Steam (no app id exists), so
this recipe uses the non-Steam pattern:

1. `actions/init_custom` resolves the dedicated server jar from Mojang's
   version manifest (`piston-meta.mojang.com`), downloads it into the data
   dir, installs a matching Temurin JRE (Adoptium API, keyed off the
   version json's `javaVersion.majorVersion`) into the data dir, and touches
   `/actions/.update` so the entrypoint skips the Steam steps.
2. `actions/server_start` writes `eula.txt`, pins `server-port`/`max-players`
   in `server.properties`, and execs the server with the Temurin JRE.

## Settings

| Setting | Default | Notes |
| --- | --- | --- |
| `SERVER_NAME` | (required) | Server/warcamp name; written to the MOTD config files. |
| `MC_VERSION` | `latest` | `latest` = newest release from the manifest, or pin a version id (e.g. `26.4.1`). |
| `EULA` | `true` | Must be `true` for the server to run; deploying with `EULA=true` means you agree to https://www.minecraft.net/eula |
| `MAX_PLAYERS` | `20` | `server.properties` max-players. |
| `MIN_RAM` / `MAX_RAM` | `1G` / `2G` | JVM heap bounds. |

## Ports

- `PORT` 25565/tcp - the Java Edition server port.

## Paths

- Recipe path: `warplans/minecraftjavaedition/`
- Game files (server.jar, JRE, world saves, server.properties): data volume
  (`~!/data` -> `/home/steam/steamcmd/data`).