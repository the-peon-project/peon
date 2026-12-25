# Orchestrator

The Orc is the heart of the project: it manages the deployment and control
of game servers.

## Design Objectives

- Extremely lightweight
- [REST API managed](../guides/02_rest_api.md)
- Deploys and controls game containers
- Abstracted from the game server/container platform so the stack can
  evolve

## Software Stack

*\*This may change as technologies and skills evolve.*

![Software Stack](../images/diagrams/diagram_orc.png)

## Notes

- `PUT /api/v1/plans` fetches the latest plans over the network: it
  git-clones/pulls the monorepo and sparse-checks-out the `warplans/`
  subdirectory into the orchestrator's runtime `plans/` directory.
- Environment: `API_KEY`, `HOST_DIR` (the `PEON_DIRECTORY` setting),
  `DEV_MODE`, `PEON_CACHE_*`.
- API reference: [REST API guide](../guides/02_rest_api.md),
  [API Reference](../api/index.md). HTTP status code reference:
  [restapitutorial.com](https://www.restapitutorial.com/httpstatuscodes.html)

## Features

- Server deployment on a docker-compose basis, with persistent server data
  across updates and releases
- Custom server configuration through plan settings
- REST API v1: plans/recipes, server lifecycle, statistics, logs
- User file backups (config and user data download)
- API-key security
- Start/stop scheduler
- Server import from the servers folder

## Roadmap

- Security: fail2ban for the REST API
- Security: users and audit logging
- REST API: console access
- API: edit existing server settings

## Navigation

[![GitHub](../images/buttons/button_github.svg)](https://github.com/the-peon-project/peon/tree/main/services/orc)
[![GitHub](../images/buttons/button_bug.svg)](https://github.com/the-peon-project/peon/issues/new/choose)
[![GitHub](../images/buttons/button_changelog.svg)](#release-notes)
[![GitHub](../images/buttons/button_docker.svg)](https://hub.docker.com/repository/docker/umlatt/peon.orc/general)

## Release Notes

**1.4.0** — base image Python 3.11 → 3.14 (`python:3.14-slim`, Debian
trixie); requirements re-resolve fresh at build.

**1.3.0** — Impact release. Added: update flag `reinit/full/image/server`;
port-consumption check in the start response; container build/version info
via `docker exec`; scheduler auto-cleanup of missing/completed tasks;
orchestrator version endpoint. Changed: server list sorted by
gameuid/servername. Fixed: server import with a missing docker-compose
file; project-specific compose commands; scheduled stop responses.

**1.2.11** — updated OS/package combinations.

**1.2.10** — added: import any game servers.

**1.2.9** — added: backup saves staged to `/home/peon/backup`; download of
user and config data for a game server.

**1.2.8** — fixed: enforce UID 1000 on all folders in the server directory.

**1.2.7** — added: update the game server through the API.

**1.2.6** — logging: handle bad JSON/missing files on plan load.

**1.2.5** — fixed: a plan not seeing a description.

**1.2.4** — changed: how the CLI tool references files inside the container.

**1.2.3** — fixed: clearer alert when a folder already exists.

**1.2.2** — added: custom REST API key through environment variables.

**1.2.1** — added: `skip` flag on server PUT. Fixed: return on successful
create when start is not requested.

**1.2.0** — Impact release. Changed: URL path `/api/1.0` → `/api/v1`;
sorted plan list.

**1.1.0** — Impact release. Changed: logging moved into container logs.
Added: `DEV_MODE` flag.

**1.0.5** — fixed: API destroy + eradicate of a server.

**1.0.4** — added: `HOST_DIR` check; clean-on-failure with a `noclean`
flag. Fixed: `docker compose` failure handling; generic failure reporting
during plan generation. Logging: additional debug steps.

**1.0.3** — fixed: API for use with the Discord bot.

**1.0.2** — changed: re-enabled the stop scheduler. Removed: API debug
mode (interfered with the scheduler).

**1.0.1** — Impact release. Fixed: `docker compose` paradigm throughout;
removed `docker-compose create` when no start is selected.

**1.0.0** — Impact release. Reworked plans, servers and the API for the
docker-compose architecture; war camp cleanup and state checks; plan
required-settings API.

**0.3.x** — added the `peon` CLI module to the orchestrator; configurable
API key; container management moved from SSH to the `docker.sock` socket;
init pre-flight checks.

**0.2.x** — start/stop scheduler; server destroy and eradicate; CORS and
API-key requirement; custom config handler (environment variables, json/txt
files via API); plan list get/update.

**0.1.5** — initial iteration of server create (API).