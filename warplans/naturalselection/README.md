# Natural Selection

PEON warplan for Natural Selection (NS1, GoldSrc mod).

## Stage

- `working` (validated 2026-12-28 via `naturalselection.w6` deploy)

## Validation evidence

- App id 90 (HLDS engine) installs anonymously; the `ns` gamedir comes from
  the LinuxGSM dedicated-server archive fetched by `init_custom` (md5-verified).
- Server started clean: `Connection to Steam servers successful.` /
  `VAC secure mode is activated.` in logs.
- A2S_INFO query reply on the game UDP port:
  `Natural Selection v3.2`, map `ns_eclipse`, folder `ns`, `NS v3.2.0`.
- Note: `couldn't exec maps/ns_eclipse_load.cfg` is benign (map loads fine;
  the load-cfg file simply does not ship with the mod archive).
- No recipe changes were required; recipe worked as written on first attempt.

## Paths

- Recipe path: `warplans/naturalselection/`
