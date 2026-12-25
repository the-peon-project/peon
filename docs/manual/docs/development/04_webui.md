# Web UI

The Web UI is the browser-based dashboard for managing PEON War Camps. It
is a supplemental service to the orchestrator.

## Design Objectives

- Extremely lightweight
- Considered design
- Controls remote systems through REST

## Software Stack

*\*This may change as technologies and skills evolve.*

![Software Stack](../images/diagrams/diagram_webui.png)

## Architecture

- Backend API: FastAPI
- Frontend: React (CRACO)
- Packaging: Python backend and nginx-served static frontend in one
  container image
- Database: PostgreSQL (`peon.db`) for users and permissions

## Features

- Admin user lifecycle controls (create, update, reset password, delete
  non-self users)
- Server lifecycle controls from the dashboard (start, stop, restart,
  update, delete)
- Server-level access delegation: owners and admins can grant read/manage
  access per server
- Live console for running servers (session-scoped container logs)
- Deploy form generated from the selected game plan, with pre-filled
  defaults and required-field validation
- Admin-only theme controls: `default`, `horde` and `alliance`

## API Documentation

- Web UI backend docs: `http://<webui-host>/docs`
- Orchestrator Swagger docs through the Web UI proxy:
  `/api/proxy/{orchestrator_id}/docs`
- When opened from the dashboard, orchestrator Swagger links include the
  current JWT in the query string so the new tab can authenticate without
  weakening route security.
- This proxy-based docs path replaces the old standalone swagger-ui
  container in default deployments.

## Behaviour Notes

- The login screen always renders in dark mode, independent of the saved
  dashboard theme.
- Server detail reads open in dedicated dashboard modals. The server
  management page groups servers by `game_uid` (running servers first),
  with a quick-jump list of running servers at the top of each
  orchestrator section.
- Running server cards open the live console modal on click.
- Plan selection in the deploy modal is searchable by game name/UID and
  auto-collapses after selection; plan cards prefer human-readable recipe
  names (from recipe README titles) with `game_uid` as secondary context.
- Game logos are served through a backend resolver at
  `/game-logos/<game_uid>.<ext>`; missing logos (including formats like
  `logo.webp`) are hydrated and cached from the monorepo's `warplans/`
  directory.
- Future UI elements should follow the shared brand rules in the Web UI
  README before introducing new styling patterns.

## Configuration Notes

- When the Web UI and orchestrator are deployed in the same Docker stack,
  configure the orchestrator as `http://peon.orc:5000` so backend requests
  resolve through Docker service networking.
- The upstream Caddy proxy addresses the Web UI by its Compose service
  name (`webapp`), not the container name. Recreating the container
  outside of `docker compose` drops that alias and the proxy returns 502 —
  re-attach it with `docker network connect --alias webapp` (see the
  [FAQ](../faq.md#i-get-a-502-bad-gateway-from-the-web-ui)).

## Docker Test Seed Mode

For containerized API test runs, the Web UI can seed expected admin users
at startup:

| Variable | Default |
|----------|---------|
| `PEON_ENABLE_TEST_SEED` | `false` |
| `PEON_TEST_ADMIN_USERNAME` | `admin` |
| `PEON_TEST_ADMIN_PASSWORD` | `admin123456` |
| `PEON_TEST_DASH_USERNAME` | `testadmin` |
| `PEON_TEST_DASH_PASSWORD` | `Test1234!` |

Intended for local Docker testing only. When enabled, startup ensures both
admin users exist and updates their password/role to the configured
values.

## Roadmap

- Autodetect newly added recipes
- Deploy and delete games from the recipe catalog
- Start/stop servers with session timeouts (e.g. a six-hour game session,
  with the option to extend)

## Navigation

[![GitHub](../images/buttons/button_github.svg)](https://github.com/the-peon-project/peon/tree/main/services/webui)
[![GitHub](../images/buttons/button_bug.svg)](https://github.com/the-peon-project/peon/issues/new/choose)
[![GitHub](../images/buttons/button_changelog.svg)](#release-notes)
[![GitHub](../images/buttons/button_docker.svg)](https://hub.docker.com/repository/docker/umlatt/peon.webui/general)

## Release Notes

**0.2.0** — base image Python 3.11 → 3.14 (`python:3.14-slim`, Debian
trixie); backend requirements trimmed to the 10 direct dependencies the
code imports; password hashing moved from unmaintained `passlib` to
`bcrypt` directly (existing hashes still verify).

**0.1.13** — server-level access management in the Servers page for
owners/admins; backend endpoints to list and grant per-server user
permissions (`read`, `manage`, `owner`); server managers can run lifecycle
actions on servers they manage; granting access ensures orchestrator
visibility.

**0.1.12** — orchestrator support for direct container log reads at
`/api/v1/server/logs/{server_uid}`; console proxy requests session-scoped
logs and surfaces real backend errors; running server cards open the live
console on click.

**0.1.11** — schema-tolerant deploy form generator (null/scalar
`environment` entries no longer fail); deploy-form default hydration and
required-field validation; typed deploy controls (boolean, select,
textarea, number/password/text); searchable plan selection with
collapse-on-select; PNG-first logo hydration with fallbacks.

**0.1.10** — fixed shared modal backdrops rendering inline; fixed server
action proxy calls (URL candidates and delete semantics); moved live
stats into the info modal; renamed the `clean` theme to `default`; dark
mode contrast fixes; running-server quick-jump links; servers grouped by
game; login forced to dark mode.

**0.1.9** — backend-driven game logo resolution and caching; automatic
logo hydration on plan reads and deployments; fixed missing logos for
recipes providing only non-png assets.

**0.1.8** — Web UI controls to delete server instances; user management
can delete any account except the logged-in user.

**0.1.7** — orchestrator URL handling retries resolved candidates for
Docker connectivity edge cases; nginx binds IPv4 and IPv6 on port 80;
deployment guidance recommends `http://peon.orc:5000` for local orchestrator
entries.

**0.1.6** — favicon.

**0.1.5** — dev mode logging switch.

**0.1.4** — dev tools in the container; MOTD on login.

**0.1.3** — base images updated and rebuilt.

**0.1.2** — theme cleanup.

**0.1.1** — initial implementation of the Python web framework.