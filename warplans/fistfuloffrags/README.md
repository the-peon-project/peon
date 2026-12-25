# Fistful of Frags

PEON warplan for the **Fistful of Frags** dedicated server — a free, standalone
Wild West shooter on the Source engine (client game app 265630, gamedir `fof`).

## Stage

- `working` (validated end-to-end on a PEON host: install → start → A2S serving → teardown)

## Recipe facts

- Dedicated server app id (`STEAM_ID`): **295230** (Tool; Linux depot 295233, common depot 295231).
- Launch: `./srcds_run -game fof -console -toconsole +sv_lan 1 +map <MAP> +maxplayers <MAX_PLAYERS> +hostname "<SERVER_NAME>" -port <PORT>`
- Game port: **27015** tcp/udp (A2S + game traffic; RCON shares TCP 27015).
- Persistence: game files / cfg / logs live in `fof/` (the `~!/user` volume).

## Operating notes (validated)

- **LAN mode is required without a GSLT.** With `sv_lan 0` the server logs
  "Initializing Steam libraries for secure Internet server", `SteamAPI_Init()`
  fails (no Game Server Login Token), and it spins in an auth retry loop that
  never loads a map. PEON does not provision GSLTs, so the recipe defaults to
  `sv_lan 1`, which serves A2S locally. For public internet listing, add a GSLT
  (`sv_setsteamaccount`) and switch back to `sv_lan 0`.
- **A2S_INFO needs a challenge round-trip** on this server: the first query
  returns an `A` (0x41) challenge packet; resend the query with the 4-byte
  challenge appended to get the full `I` (0x49) info reply.
- The server runs the **64-bit** `srcds_linux64` binary. `init_custom` still
  installs the i386 runtime libs that the 32-bit `steamclient.so` links against,
  and `server_start` links `steamclient.so` into `.steam/sdk32` (the game files
  only exist after the SteamCMD download, so the link happens at start, not in
  `init_custom`).
- The install root `steam_appid.txt` is overwritten with the client app id
  (265630) on first start; this is expected and does not block LAN serving.
- Hostname shown in the server browser comes from `fof/cfg/server.cfg`; the
  `+hostname` launch argument is overridden by that file.

## Paths

- Recipe path: `warplans/fistfuloffrags/`