# Ark

![Ark](../../images/game-logos/ark.png)

## Before You Start

### World Saves

World saves are stored in the `./user` directory of the server (with the
provided `docker-compose.yml`), so you can download, back up or move them
freely. All server files live in:

```
./peon/servers/<game_uid>/<server_name>/
```

## Configuration

For settings beyond the plan's environment variables, consult the
[official dedicated server guide](https://ark.fandom.com/wiki/Dedicated_server_setup).
Replace the config files and restart the server; they are editable in the
storage path above.

## Stand-Alone Mode

The recipe works without the rest of PEON:
[stand-alone guide](https://github.com/the-peon-project/peon/tree/main/warplans/ark#guide).

## Links

- [Development docs](../../development/games/ark.md)
- [GitHub project](https://github.com/the-peon-project/peon/tree/main/warplans/ark)