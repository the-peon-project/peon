# Day of Dragons

PEON warplan for the **Day of Dragons** dedicated server (Unreal Engine 4,
Be Awesome Games).

## Stage

- `working` (validated end-to-end on a live PEON host)

## Summary

- **Steam app:** `1088320` (Day of Dragons - Dedicated Server; free tool,
  anonymous Steam login, no GSLT). The public branch ships the Linux depot,
  so the entrypoint's plain `app_update` fetches the Linux server files.
- **Launcher:** `DragonsServer.sh` at the install root (game files under
  `Dragons/`). `server_start` keeps a sentinel repair loop (re-run steamcmd
  with the linux platform forced) in case a partial first install misses it.
- **Ports:** game `7777/udp` (Unreal), Steam query `27015/udp` (canonical).
  Sibling validations often hold 27015/27016, so shift the runtime port group
  when needed. The query port is steered via `-queryport` and an Engine.ini
  override (`Dragons/Saved/Config/LinuxServer/Engine.ini`,
  `[OnlineSubsystemSteam] GameServerQueryPort`).
- **Config / saves:** `Dragons/Saved/Config/LinuxServer/Game.ini` (settings,
  header `/game/_dev/runtime/classes/dragonsgi.dragonsgi_c`); saves, config
  and logs persist on the user volume (`Dragons/Saved`). Game log:
  `Dragons/Saved/Logs/Dragons.log`.
- **Serving proof (validated):** `Server Started at` in `Dragons/Saved/Logs/Dragons.log`
  (plus `OSS: Session creation completed.`). The query port answers A2S after a
  challenge round-trip (0x41 challenge -> 0x49 info with name/folder/game). The
  game process binds only the query port in-container; player traffic rides
  Steam relay networking, so 7777 stays unbound locally.

## Paths

- Recipe path: `warplans/dayofdragons/`