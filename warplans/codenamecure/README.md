# Codename CURE

Codename CURE is a first-person co-operative zombie game for up to five
players — a Source mod based on Half-Life 2: Episode Two.

## Recipe

- **Install:** SteamCMD app `383410` ("Codename CURE Dedicated Server",
  Linux depot available; anonymous login, no GSLT required).
- **Launch:** `srcds_run -game cure` from the install dir
  (`/home/steam/steamcmd/data`); default map `cbe_bunker`, max 5 players.
- **Ports:** `27015` tcp/udp (game port).
- **Persistence:** the mod directory `cure/` (maps, cfg, addons) is
  bind-mounted as the `user` volume.
- **Env:** `SERVER_NAME` (required at deploy), `MAX_PLAYERS` (default 5),
  `MAP` (default `cbe_bunker`).

### Note on `$` in `STARTUP_COMMAND`

Docker Compose interpolates `$VAR` references inside compose-file values.
The orc writes `environment` values verbatim into `docker-compose.yml`, so
any `$VAR` inside `STARTUP_COMMAND` must be written `$$VAR` (Compose renders
`$$` as a literal `$`, letting the in-container shell expand it at runtime).

## Stage

- `working` — validated end-to-end on PEON (install, serve, A2S query
  verified on the published port, teardown).

## Paths

- Recipe path: `warplans/codenamecure/`
