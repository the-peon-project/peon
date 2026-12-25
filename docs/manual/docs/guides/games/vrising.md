# V Rising

![V Rising](../../images/game-logos/vrising.png)

## Before You Start

### World Saves

World saves are stored in the `./user` directory of the server when using
the provided `docker-compose.yml`, so you can download, back up or move
them freely. All server files live in the server's local storage path:

```
./peon/servers/<game_uid>/<server_name>/
```

## Configuration

For settings beyond the plan's environment variables, consult the
[official dedicated server instructions](https://github.com/StunlockStudios/vrising-dedicated-server-instructions).
Replace the config files with what you want and restart the server. The
files are editable in the server's local storage path shown above.

## Stand-Alone Mode

The recipe can be used without the rest of PEON:
[stand-alone guide](https://github.com/the-peon-project/peon/tree/main/warplans/vrising#guide).
Deploying through PEON handles the setup for you.

## Links

- [Development docs](../../development/games/vrising.md)
- [GitHub project](https://github.com/the-peon-project/peon/tree/main/warplans/vrising)