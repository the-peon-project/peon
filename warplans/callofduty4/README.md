# Call of Duty 4

This is an **untested** PEON warplan scaffold for Call of Duty 4.

## Stage

- `untested` - **FAILED validation (2026-12-26): install-auth blocker**

## Why it cannot be completed

1. **No Steam dedicated-server app exists.** CoD4 predates the DS-tool era;
   Steam only has the game app `7940` (Windows/macOS, paid). There is no
   MW3-style `Dedicated Server` tool app (compare 42750 / 545990).
2. **Anonymous install is refused.** Verified with `umlatt/steamcmd:latest`:
   `+login anonymous +app_update 7940` ->
   `ERROR! Failed to install app '7940' (No subscription)`.
3. **The community Linux route needs owned game files.** CoD4x
   (`cod4x18_dedrun`) / LinuxGSM `cod4server` run on Linux but require
   `main/iw_*.iwd` + `zone/english/mp_*.ff` copied from an installed copy of
   app 7940 - i.e. a licensed Steam account. PEON never obtains credentials,
   so this path is out of scope.

## Required before promotion to working

1. A source for CoD4 game assets that does not require Steam ownership
   (none found), or an official DS app id (none exists).
2. Set startup command (`STARTUP_COMMAND`), e.g. CoD4x `cod4x18_dedrun`.
3. Validate ports, persistence volumes, and health checks.

## Paths

- Recipe path: `warplans/callofduty4/`
