# Eco

PEON warplan for the Eco dedicated server (Strange Scaffold / Strange Loop
Games survival game).

## Stage

- `validated` (wave 6, 2026-12-28)

## How it works

- The dedicated server is Steam app **739590** ("Eco Server"). Unlike the
  paid game (app 382310), the server tool downloads with **anonymous**
  SteamCMD login — no Steam license is required.
  Ref: https://wiki.play.eco/en/Setting_Up_a_Server and
  https://wiki.play.eco/en/Server_on_Linux
- `init_custom` installs `libgdiplus`, which the native Linux EcoServer
  binary requires (documented failure mode: "Unable to load shared library
  'libgdiplus'").
- `server_start` runs `./EcoServer -offline` from the install dir in the
  foreground. `-offline` is required when no Strange Loop Games account
  credentials are supplied; without it the server aborts at startup with
  "Authentication to Strange Cloud failed".

## Ports

| Port | Protocol | Purpose |
| --- | --- | --- |
| 3000 | UDP | Game / query port |
| 3001 | TCP | Server web UI / API |

## Required settings

- `SERVER_NAME` — free-form server label.

## Proof of serving

The server web UI on TCP 3001 answers HTTP once the world has generated
(first start generates a world and can take several minutes). A ready-log
line in the Eco server logs also confirms startup.

## Paths

- Recipe path: `warplans/eco/`