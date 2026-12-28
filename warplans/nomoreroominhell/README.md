# No More Room in Hell

PEON warplan recipe for the No More Room in Hell dedicated server.

## Stage

- `working` (validated 2026-12-28, wave 7 re-examination — see plan.json NOTES)

## Details

- Steam app: `317670` (NMRiH Dedicated Server, free Tool; base game app `224260`, gamedir `nmrih`).
- Anonymous SteamCMD login; no GSLT required (`+sv_lan 1`, LAN mode).
- Default map `nmo_broadway`, max 8 players.
- Game files + cfg persist in `nmrih/` (user volume).
- Startup is SLOW after the `[S_API FAIL] SteamUtils010/SteamNetworkingUtils004` lines
  (benign) — the 0-byte log file and nanosleep main thread are normal during load;
  poll patiently before judging a stall.
- Wave-6 "runtime Steam-auth stall" classification: RETRACTED. Wave 7 proof: full
  A2S_INFO challenge-reply on UDP 27015 (map `nmo_broadway`, game 'NMRiH: Classic').

## Required before promotion to working

1. ~~Validate deploy + serving proof~~ DONE (wave 7: A2S_INFO reply captured).

## Paths

- Recipe path: `warplans/nomoreroominhell/`