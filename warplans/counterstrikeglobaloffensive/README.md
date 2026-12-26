# Counter-Strike: Global Offensive

The PEON war plan that deploys a legacy Counter-Strike: Global Offensive
dedicated server (Steam app 740, the legacy CS:GO dedicated-server tool).

## Stage

- `validated` (2026-12-26): install, start, and A2S serving verified on a live
  PEON host without a GSLT (`+sv_lan 1`).

## Notes

- App 730 now installs CS2 — this recipe intentionally uses app 740. See the
  `csgo` / `cs2` plans for the CS2-era recipes.
- The app 740 install ships a stale 32-bit `bin/libgcc_s.so.1` that lacks
  `GCC_7.0.0`; `actions/server_start` moves it aside when the system 32-bit
  libgcc provides the required version, otherwise srcds crash-loops with
  `Failed to open libtier0.so (... GCC_7.0.0 not found ...)`.
- A2S_INFO answers via the legacy `0x54` query variant (the `0x56` Source
  Engine Query variant is not answered by this build).
- Ports: game 27015 tcp/udp, rcon 37015 (canonical); re-base the runtime copy
  if a sibling server holds them.

## Paths

- Recipe path: `warplans/counterstrikeglobaloffensive/`