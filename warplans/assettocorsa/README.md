# Assetto Corsa

PEON warplan for the **Assetto Corsa** dedicated server — Kunos Simulazioni'
2014 sim racing title (client game app 244210, Windows/paid). The server is
the separate Steam **tool** app 302550 "Assetto Corsa Dedicated Server"
(`acServer.exe`, Windows-targeted depot 302551 ~30MB), run under Wine.

## Stage

- `blocked` (recipe completed and deployed 2026-12-26; install fails on
  Steam authentication — see below)

## Recipe facts

- Dedicated server app id (`STEAM_ID`): **302550** (Tool; Windows depot
  302551; executable `acServer.exe`). The client game is app 244210 and is
  NOT installed by this recipe.
- Mode: `steamcmd-winehq` + `OS_TYPE=windows` (the DS depot is
  Windows-targeted), image `umlatt/steamcmd-winehq`; `acServer.exe` runs
  under Wine with Xvfb, the doubleactionboogaloo/vrising pattern.
- Launch: `wine acServer.exe` from the install dir; the server reads
  `cfg/server_cfg.ini` + `cfg/entry_list.ini`, which `server_start` seeds
  from env (NAME, TRACK, CARS, MAX_CLIENTS, UDP/TCP_PORT, HTTP_PORT) on
  every start. `REGISTER_TO_LOBBY=0` keeps test servers off the public
  Kunos lobby. Defaults: track `magione`, car `bmw_m3_e30` (stock
  server defaults).
- Ports: **9600** TCP+UDP game traffic, **8081** TCP HTTP (lobby
  registration / Content Manager). UDP_PORT and TCP_PORT must match.
- Persistence: `cfg/` is the `~!/user` volume (nested in the data volume,
  same pattern as doubleactionboogaloo's `dab/`).
- Query protocol: acServer does **not** speak A2S/Source query — serving
  proof is the server log (`SERVER STARTED ON PORT 9600` / `HTTP MANAGER
  STARTED ON PORT 8081`) plus bound ports, not an A2S_INFO probe.
- Content caveat: the ~30MB DS depot ships the server binary without race
  content — cars/tracks (`content/cars`, `content/tracks`) must be copied
  from a licensed Assetto Corsa install for a functional session.

## Blocker (validated 2026-12-26)

The PEON entrypoint installs via **anonymous** steamcmd login. App 302550
rejects it:

```
Connecting anonymously to Steam Public...OK
ERROR! Failed to install app '302550' (Missing configuration)   <- first attempt
ERROR! Failed to install app '302550' (No subscription)         <- recovery retry
```

The live deploy (`peon.warcamp.assettocorsa.test`, 2026-12-26) exited 1 at
`INIT GAME SERVER [ERROR]` before `server_start` ran. Also verified
empirically with `umlatt/steamcmd-winehq:latest`
(`+login anonymous +app_update 302550 validate`) and corroborated by
Valve's Dedicated_Servers_List, which marks 302550 Anonymous Login = **No**.
The app requires *some* logged-in Steam account (it does not need to own
the game). PEON does not provision Steam credentials, so this recipe cannot
complete on a credential-less host. The failure is deterministic and
install-side — the Wine/engine stage was never reached.

Re-verified 2026-12-28 (wave 6): anonymous `app_info_print 302550` succeeds
(depot 302551 has a public manifest, ~29.9MB), but anonymous
`app_update 302550 validate` still fails with `ERROR! Failed to install app
'302550' (No subscription)`. Blocker confirmed current; recipe unchanged.

Re-confirmed 2026-12-28 (wave 7, batch 2): fresh anonymous probes on the live
host — `app_info_print 302550` (umlatt/steamcmd:1.3.1) returns type=Tool,
ReleaseState=released, oslist=windows, depot 302551 public manifest
size=29881252, and NO `freetodownload` flag; anonymous
`app_update 302550 validate` (umlatt/steamcmd-winehq:1.3.1,
@sSteamCmdForcePlatformType windows) failed twice in a row with
`ERROR! Failed to install app '302550' (No subscription)` (not the transient
'Missing configuration' variant — deterministic). No alternate free/anonymous
AC server app exists (302550 is the only official DS tool; the Competizione
server is a separate gated product). Wave-6 classification CONFIRMED.

**To unblock:** the operator would need to supply an authenticated Steam
account for the install (e.g. `STEAM_USER`/`STEAM_PASSWORD` env on the
container), plus licensed game content (cars/tracks), which is out of scope
for PEON's anonymous-install model.

## Paths

- Recipe path: `warplans/assettocorsa/`
