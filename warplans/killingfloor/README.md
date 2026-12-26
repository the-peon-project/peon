# Killing Floor

PEON warplan for the **Killing Floor** dedicated server — the classic 2009
wave-based zombie co-op shooter from Tripwire Interactive, on Unreal Engine
2.5 (client game app 1250, gamedir under `System/`).

## Stage

- `blocked` (recipe completed and deployed 2026-12-26; install fails on
  Steam authentication — see below)

## Recipe facts

- Dedicated server app id (`STEAM_ID`): **215360** (Tool; Linux; depots
  1251 ~2.2GB + 1254). Windows DS is 215350.
- Launch: `cd System && ./ucc-bin server <MAP>.rom?game=KFmod.KFGameType?VACSecured=true?MaxPlayers=<N> -nohomedir`
  (UE2.5 URL syntax separates parameters with `?`; `ucc-bin` is a wrapper
  that sets `LD_LIBRARY_PATH=.` and execs `ucc-bin-real`).
- Ports: **7707** UDP game, **7708** UDP query (game+1, derived), **7717**
  UDP GameSpy query (game+10 — must track the game port via
  `OldQueryPortNumber` in `KillingFloor.ini` or the server crashes at
  start). Also 8075 TCP WebAdmin (off), 20560 UDP Steam, 28852 TCP/UDP
  master browser, 10707 UDP LAN.
- Persistence: game files / ini / logs / mutators live in `System/` (the
  `~!/user` volume). `server_start` seeds `KillingFloor.ini` from
  `Default.ini` and sets ServerName/Port/OldQueryPortNumber.
- `init_custom` installs the i386 runtime bits (libc6, libstdc++6,
  lib32gcc-s1, zlib1g) the 32-bit binaries need.
- Query protocol: UE2.5 does **not** speak A2S/Source query — serving proof
  is the server log plus bound ports, not an A2S_INFO probe.

## Blocker (validated 2026-12-26)

The PEON entrypoint installs via **anonymous** steamcmd login. App 215360
rejects it:

```
Connecting anonymously to Steam Public...OK
ERROR! Failed to install app '215360' (No subscription)
```

This matches Valve's Dedicated_Servers_List warning for 215350/215360: the
app requires *some* logged-in Steam account (it does not need to own the
game, and Steam Guard should be off for that account). PEON does not
provision Steam credentials, so this recipe cannot complete on a credential-
less host. The failure is deterministic (initial update + recovery retry
both fail identically) and install-side — the UE2.5 engine was never
reached, so the old-engine stall caveat (halflife2deathmatch pattern) was
not exercised.

**To unblock:** the operator would need to supply an authenticated Steam
account for the install (e.g. `STEAM_USER`/`STEAM_PASSWORD` env on the
container), which is out of scope for PEON's anonymous-install model.

## Paths

- Recipe path: `warplans/killingfloor/`