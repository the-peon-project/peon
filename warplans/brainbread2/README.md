# BrainBread 2

PEON warplan for BrainBread 2, a Source engine zombie FPS (Reperio Studios).

## Details

- Dedicated server app: `475370` (client app `346330`), anonymous Steam login, no GSLT required.
- Native Linux `srcds_run` at the install root; game folder `brainbread2/` (user volume: cfg/maps/logs).
- 32-bit launcher; dependencies are covered by the base image i386 runtime plus the libs shipped in `bin/` — no `init_custom` needed.
- Port 27015 tcp/udp (A2S_INFO + game traffic). Default map `bba_barracks`, default max players 16.

## Paths

- Recipe path: `warplans/brainbread2/`
