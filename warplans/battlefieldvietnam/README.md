# Battlefield: Vietnam

Battlefield Vietnam dedicated server recipe for PEON.

## Stage

- `working` (validated 2026-12-26)

## How it works

BFV is **not on Steam** — no dedicated-server app id exists. The recipe uses
the non-Steam pattern: `actions/init_custom` downloads DICE's official 1.21
Linux dedicated server package (`bfv_linded-v1.21-20041207_patch-linuxgsm.tar.xz`,
~141 MB, LinuxGSM community-patched mirror at linuxgsm.download) into the data
volume and touches `/actions/.update` so the steamcmd steps are skipped.

The 2004-era 32-bit engine needs i386 libraries (`libc6-i386`,
`libncurses6:i386`) plus `libncurses.so.5`/`libstdc++.so.5` compat symlinks.
Only the statically linked `bfv_linded.static` runs on modern glibc —
`bfv_linded.dynamic` demands removed `CXXABI_1.2`/`GLIBCPP_3.2` version tags.

## Ports

- `15567/udp` — game port (`game.serverPort`, from `PORT`)
- `22000/udp` — LAN browser broadcast (bound in LAN mode, not published)
- `23000/udp` / `15690/udp` — GameSpy / ASE query ports; bind only with
  `serverInternet 1`, which is useless today (GameSpy masters are gone), so
  the recipe runs LAN mode and does not publish them.

## Serving proof

BFV does not speak A2S and does not answer generic UDP query probes. The
proof standard is the game log `mods/bfvietnam/logs/bflog_<hostname>.log`
showing `GameStart:` / `Starting host: <name>`, plus the UDP 15567 listener
and PEON state `STARTED`.

## Refs

- https://linuxgsm.com/servers/bfvserver/
- https://docs.lancommander.app/GameServers/BattlefieldVietnam