# Windrose

## Before You Start

### World Saves

World saves are stored in the `./user` directory of the server when using
the PEON recipe. All server files live in:

```
./peon/servers/<game_uid>/<server_name>/
```

## Notes

- The dedicated server installs through SteamCMD app id `4129620`.
- This recipe runs the server with the `umlatt/steamcmd-proton` image so
  PEON runtime metadata (`state`, `ip`, config files) remains visible in
  API responses.
- The default direct-connect port is `7777` (`tcp/udp`).

## Stand-Alone Mode

The recipe works without the rest of PEON:
[stand-alone guide](https://github.com/the-peon-project/peon/tree/main/warplans/windrose#guide).

## Links

- [Development docs](../../development/games/windrose.md)
- [GitHub project](https://github.com/the-peon-project/peon/tree/main/warplans/windrose)