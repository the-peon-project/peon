# Brainbread

PEON warplan for a **Brainbread** (GoldSrc / Half-Life 1 co-op zombie mod by
IronOak Studios) dedicated server.

## Stage

- `tested` — validated end-to-end on a live PEON host (2026-12-25).

## How it works

- Brainbread is **not distributed via Steam**. The engine comes from SteamCMD
  app **90** (Half-Life Dedicated Server); `init_custom` fetches the official
  IronOak linuxserver release (brainbread v1.3.37) from GitHub into the
  install dir and ensures the i386 runtime the 32-bit `dlls/bb.so` game
  module links against is present. Anonymous Steam login, no GSLT.
- Launches `./hlds_run -game brainbread` from the HLDS install dir.
- Game port: **27015** tcp/udp (GoldSrc: game traffic, A2S queries and RCON
  all share the UDP game port).
- Persistent game/config state: `~!/user` → `/home/steam/steamcmd/data/brainbread`
  (server.cfg, mapcycle, player exp DB `players.sqlite`, `logs/`).
  Note: because this gamedir is a bind mount, `init_custom` copies the
  release contents into it instead of replacing the directory.
- File logging is enabled in `server.cfg` by `server_start` (upstream ships
  it off), so server logs persist under `brainbread/logs/`.

## Recipe knobs

| Env var | Default | Notes |
|---|---|---|
| `SERVER_NAME` | (required) | Display name (written into server.cfg hostname) |
| `MAP` | `bb_chp1_heavensgate` | Any bb_* map from mapcycle.txt (16 maps ship) |
| `MAX_PLAYERS` | `12` | Slot count (mod default per server.cfg) |

## Validation notes (2026-12-25)

- A2S_INFO on the published UDP port returned: name, map `bb_chp1_heavensgate`,
  folder `brainbread`, game `BrainBread`, 0/12 players, dedicated/Linux,
  VAC on, HLDS `1.1.2.2/Stdio` (protocol 48).
- Log markers: `Server IP address <ip>:<port>`, `Connection to Steam
  servers successful.`, `VAC secure mode is activated.`
- `[S_API FAIL] SteamAPI_Init()` / `SteamNetworkingUtils004` warnings are
  benign for dedicated servers (same as other wave-1 recipes).
- Known upstream quirk (not needed here): 32-bit HLDS on 64-bit-inode
  filesystems can hit `EOVERFLOW` in stat(); the IronOak BrainBread-Docker
  project preloads a stat shim for that. dayofdefeat (same app 90 engine,
  same bind-mount layout) runs fine on this host without it.

## Paths

- Recipe path: `warplans/brainbread/`