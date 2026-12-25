# War Table

The War Table module works in conjunction with the orchestrator to provide
the tools that game containers run on. It holds the code shared between
game containers.

All War Table image builds stamp the login banner in `media/motd` and bake
the requested `VERSION` into the image so downstream servers can report
their build number. The WineHQ and Proton base images track Debian trixie
package metadata, so their Dockerfiles refresh apt indexes before package
installs.

## Projects

- **Contained Steam** (`steamcmd`) — scripts to automate and update
  `steamcmd` and the game server files inside a steamcmd-based Docker
  container, as part of the PEON automation services.
  [Source](https://github.com/the-peon-project/peon/tree/main/wartable/containers/steamcmd)
- **Steamed Wine** (`steamcmd-wine`) — a custom container for game servers
  built only for Windows.
  [Source](https://github.com/the-peon-project/peon/tree/main/wartable/containers/steamcmd-wine)
- **Steamed Proton** (`steamcmd-proton`) — steamcmd with the Proton layer,
  closer to Steam's own emulation.

## Modes

Modes are the names recipes use to tell the orchestrator which mechanism
must automate the services.

| Mode | Product | Container tag |
|------|---------|---------------|
| `steamcmd` | [Contained Steam](#contained-steam) | [umlatt/steamcmd](https://hub.docker.com/r/umlatt/steamcmd) |
| `steamwine` | [Steamed Wine](#steamed-wine) | [umlatt/steamcmd-winehq](https://hub.docker.com/r/umlatt/steamcmd-winehq) |
| `steamproton` | [Steamed Proton](#steamed-proton) | [umlatt/steamcmd-proton](https://hub.docker.com/r/umlatt/steamcmd-proton) |

## Design Objectives

1. Only scripts/code are stored here; large file pulls come from other
   sources.
2. Keep the code pool as generic as possible to maximize reuse and
   supportability.
3. If something already exists and is open source, do not rewrite it
   needlessly.

## Software Stack

*\*This may change as technologies and skills evolve.*

![Software Stack](../images/diagrams/diagram_wartable.png)

## Navigation

[![GitHub](../images/buttons/button_github.svg)](https://github.com/the-peon-project/peon/tree/main/wartable)
[![GitHub](../images/buttons/button_bug.svg)](https://github.com/the-peon-project/peon/issues/new/choose)
[![GitHub](../images/buttons/button_changelog.svg)](#release-notes)

## Roadmap

- `steamcmd`: non-anonymous user login with the Steam authenticator flow

## Release Notes

### Contained Steam

A PEON implementation of vanilla `SteamCMD`.

**1.3.1** — base image `dist-upgrade`d to Debian trixie stable (openssl,
gnutls, krb5, curl security updates).

**1.3.0** — switched to debian-trixie base.

**1.2.17** — generic self-healing update flow: retries once after backing
up and clearing stale `steamapps` metadata.

**1.2.16** — workaround for a broken Steam download cache; forces a
re-validate on update mode.

**1.2.15** — built against the latest code release.

**1.2.14** — built against the latest code release.

**1.2.13** — build version removed; responsibility moved to the Orc.

**1.2.12** — build version in the API response; dynamic public IP
detection.

**1.2.10** — updated OS/package combinations.

**1.2.9** — updated OS/package combinations.

**1.2.8** — fixed the `.initialized` flag.

**1.2.7** — added `LOG_PATH` environment variable for redirecting output
to the Docker log.

**1.2.6** — rebuilt off the latest source image.

**1.2.5** — rebuilt off the latest source image.

**1.2.4** — added error details as a parameter into `init/shared`.

**1.2.1** — updated to the latest `steamcmd`.

**1.2.0** — Impact release. Reworked mount options; additional outputs to
the state file; fails on a missing `/actions` folder.

**1.1.4** — maintenance release; rebuilt against the latest base software.

**1.1.3** — environment variable `STEAMID` renamed to `STEAM_ID`.

**1.1.2** — server state set to `OFFLINE` on shutdown; log step header
prefix changed.

**1.1.1** — log step header prefix changed; fixed a boot permissions issue.

**1.1.0** — Impact release. Reworked the deployment flow for permissions
and deeper PEON integration; PEON-specific files now live in
`/home/steam/peon`; optional link of save data into the download directory.

**1.0.6** — init scripts run as root; only `server_start` runs as the
`steam` user; login banner added.

**1.0.5** — default server save path set to `/home/steam/data`.

**1.0.3** — generic `server_start` script (interpreter directive);
naming reworked for generic container use.

**1.0.2** — init scripts ensure the server updates on boot.

**1.0.0** — initial commit.

### Steamed Wine

A PEON implementation of vanilla `SteamCMD` with WineHQ, supporting
Windows-native servers. Current builds track the Debian trixie package
set.

**1.3.1** — base image `dist-upgrade`d to Debian trixie stable;
`winehq-stable` re-resolved to the latest (Wine 11.0).

**1.3.0** — switched to debian-trixie base.

**1.2.17** — generic self-healing update flow: retries once after backing
up and clearing stale `steamapps` metadata.

**1.2.16** — workaround for a broken Steam download cache.

**1.2.15** — built against the latest code release.

**1.2.14** — built against the latest code release.

**1.2.13** — build version removed; responsibility moved to the Orc.

**1.2.12** — build version in the API response; dynamic public IP
detection.

**1.2.10** — updated OS/package combinations.

**1.2.9** — updated OS/package combinations.

**1.2.8** — fixed the `.initialized` flag.

**1.2.7** — added `LOG_PATH` environment variable.

**1.2.6** — rebuilt off the latest source image.

**1.2.5** — rebuilt off the latest source image; added `lib32gcc-s1` and
`libstdc++6` for 32-bit application support.

**1.2.4** — added error details as a parameter into `init/shared`.

**1.2.1** — updated to the latest `steamcmd`.

**1.2.0** — Impact release. Reworked mount options; additional state-file
outputs; fails on a missing `/actions` folder.

**1.1.4** — maintenance release.

**1.1.3** — `STEAMID` renamed to `STEAM_ID`.

**1.1.2** — `OFFLINE` state on shutdown; log prefix changed.

**1.1.1** — log prefix changed; fixed a boot permissions issue.

**1.1.0** — planned: init scripts to mirror changes to PEON.

**1.0.0** — Wine deployed; tested with a V Rising server.

### Steamed Proton

A PEON implementation of vanilla `SteamCMD` with the Proton layer, closer
to Steam's emulation layers. Current builds track the Debian trixie
package set.

**1.3.1** — base image `dist-upgrade`d to Debian trixie stable; moved to
Proton GE 11.7.

**1.3.0** — switched to debian-trixie base; moved to Proton GE 11.5.

**1.2.17** — generic self-healing update flow.

**1.2.16** — workaround for a broken Steam download cache.

**1.2.15** — version number synchronised with the other steamcmd builds;
built against the latest code release (Proton GE 10.32).

**1.0.5** — updated to Proton 10.12.

**1.0.4** — fixed a hard-coded pathing issue for the Proton tools.

**1.0.3** — updated to Proton 10.4.

**1.0.2** — build version removed; responsibility moved to the Orc.

**1.0.1** — build version in the API response; dynamic public IP
detection.

**1.0.0** — Proton + Wine deployed; tested with an Enshrouded server.