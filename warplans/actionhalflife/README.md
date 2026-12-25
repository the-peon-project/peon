# Action Half-Life

Action Half-Life: Directors Cut (AHL) is a **GoldSrc (Half-Life 1)** total
conversion. This PEON warplan runs its dedicated server.

## Stage

- `working` (validated end-to-end on a PEON host)

## How it installs

AHL has **no Steam app of its own**. Steam app 90 (Half-Life dedicated
server) installs the base HLDS engine + `hlds_run`, but app 90 has **no
`action` mod depot** — the mod files are not on Steam.

- `actions/init_custom` sources the mod package `ahl_dc_rc2_linux.tgz`
  (ModDB file [106299](https://www.moddb.com/downloads/action-half-life-deleted-scenes-rc2-linux-server),
  236,482,965 bytes, MD5 `0f9d948f8af50978612745d765ae125f`) and extracts the
  single `action/` tree into the install dir. It prefers a pre-staged copy at
  `/actions/ahl_dc_rc2_linux.tgz`; otherwise it downloads from ModDB (browser
  UA + referer + cookie jar; `/downloads/start/106299` 302s via a mirror link
  to a signed URL). Size + MD5 are verified before extraction.
- The entrypoint's normal Steam step (`app_update 90`) then installs the base
  HLDS engine that the mod loads. `init_custom` deliberately does **not** mark
  `.update`, so that step still runs.
- `actions/server_start` repair-loops on the `hlds_run` sentinel (app-90
  first-installs are flaky), verifies `action/liblist.gam`, then launches
  `hlds_run -game action`.

## Compatibility fixes (required on a modern host)

The 2005 AHL package needs two workarounds to run on the current HLDS
engine + host kernel. `init_custom` applies them automatically after
extraction (the ELF patch lives in `actions/fixstack.pl`):

1. **Server DLL name** — the 2024 HLDS engine mis-parses the 16-char
   `gamedll_linux` value `dlls/ahl_i386.so` and ends up holding a corrupt
   DLL name. The DLL is renamed to `dlls/ahl.so` and `liblist.gam` is
   repointed at it.
2. **Executable stack** — `ahl_i386.so` is linked with an RWE `GNU_STACK`
   (executable stack), which the host kernel refuses to enable. `fixstack.pl`
   clears the `PT_GNU_STACK` `PF_X` bit (equivalent to `execstack -c`).

Without these the server crash-loops with `LoadLibrary failed ... Couldn't
get DLL API from <garbage>`.

## Configuration

| Env | Default | Notes |
|-----|---------|-------|
| `STEAM_ID` | `90` | Base HLDS (server-managed). |
| `SERVER_NAME` | *(user)* | Hostname shown in the server browser. |
| `MAP` | `c0a0e` | liblist `startmap`; 40 BSPs ship in the package. |
| `MAXPLAYERS` | `12` | AHL `server.cfg` default. |

Ports: `27015` tcp/udp (GoldSrc default). On a shared host, if 27015 is taken,
re-base the port group — `server_start` honors `-port $PORT`.

Persistence: game files and cfg live in `action/` (the `~!/user` volume).

## Validated serving proof

- Log markers: `Server IP address <ip>:27015` (bind line), `Connection to
  Steam servers successful.`, and map load (bot-nav build for `c0a0e`).
- A live **A2S_INFO** UDP query — this HLDS build answers A2S_INFO with a
  challenge (0x41) first, so complete the handshake — returns name
  `AHL: Directors Cut RC2`, map `c0a0e`, folder `action`, game
  `Action Teamplay`.

## Paths

- Recipe path: `warplans/actionhalflife/`
