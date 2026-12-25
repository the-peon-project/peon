# Sons of the Forest

![SOF](../../images/game-logos/sof.png)

## Before You Start

### Game Server Login Token

Steam requires a game server login token (GSLT) for servers reachable
outside your home LAN. Register one and set it in the server's `.env`
file — see [login token setup](./index.md#steam-login-token).

## Configuration

For settings beyond the plan's environment variables, consult the
[official dedicated server guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2993525398).
Replace the config files with what you want and restart the server. The
files are editable in the server's local storage path:

```
./peon/servers/<game_uid>/<server_name>/
```

## Stand-Alone Mode

The recipe can be used without the rest of PEON:
[stand-alone guide](https://github.com/the-peon-project/peon/tree/main/warplans/sof#guide).
Deploying through PEON handles the setup for you.

## Links

- [Development docs](../../development/games/sof.md)
- [GitHub project](https://github.com/the-peon-project/peon/tree/main/warplans/sof)