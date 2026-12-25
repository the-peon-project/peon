# Mumble

A PEON warplan for a **Mumble (Murmur)** voice chat server.

## Stage

- `working` — validated end-to-end on a live PEON host (2026-12-25).

## How it works

- Mumble/Murmur is **not** a Steam game, so this recipe uses the official
  `mumblevoip/mumble-server` Docker image directly instead of `umlatt/steamcmd`.
  `STEAM_ID` is therefore **not applicable** and has been removed.
- The image's own `/entrypoint.sh` starts Murmur and builds its config from
  `MUMBLE_CONFIG_*` environment variables. PEON's `actions/server_start` hook is
  **not** invoked by this image (kept as a documented no-op for consistency).
- Server data (SQLite DB + generated `mumble_server_config.ini`) persists in the
  `~!/user` volume, mounted at `/data` inside the container.
- The container runs as `1000:1000` (PEON compose default); the image entrypoint
  skips its root chown/privilege-drop when already non-root, and `/data` is
  pre-owned by `1000:1000`.

## Ports

- `64738` TCP+UDP (Murmur default). The image listens on `64738` by default, which
  must match the declared port group. Change both together if rebasing.

## Required settings

- `MUMBLE_CONFIG_SERVERPASSWORD` — server password, supplied at deploy time.

## Optional settings (pre-filled defaults)

- `MUMBLE_CONFIG_WELCOMETEXT`, `MUMBLE_CONFIG_USERS` — see `plan.json`.
- `CONTAINER_TYPE` / `VERSION` — metadata for PEON server introspection.

## Paths

- Recipe path: `warplans/mumble/`