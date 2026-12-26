# Counter-Strike: Source

PEON warplan for the Counter-Strike: Source dedicated server (Steam app 232330).

## Stage

- `working` — verified end-to-end 2026-12-26: install (app 232330, ~2.4 GB), i386 libs via init_custom, engine start with `+sv_lan 1`, and A2S_INFO challenge round-trip returning name/map/folder all confirmed on a live host. Server stopped + destroyed + eradicated after verification.

## Notes

- VAC-protected Valve title: unlike Counter-Strike: Condition Zero, CSS **does** serve anonymous A2S queries under `sv_lan 1` (challenge handshake works). `[S_API FAIL] ... SteamAPI_Init()` log lines are benign.
- For public internet listing (not LAN-only), a GSLT via `+sv_setsteamaccount` would be required; PEON does not provision GSLTs.
- 32-bit (i386) srcds: init_custom installs the i386 runtime libs; server_start links steamclient.so into `.steam/sdk32` and creates the `cstrike/bin/server_srv.so -> server.so` alias if needed.
- Canonical game port 27015 tcp/udp; re-base the runtime config port group on shared hosts if taken.

## Paths

- Recipe path: `warplans/counterstrikesource/`