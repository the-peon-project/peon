# Discord Bot

The PEON Discord bot manages game servers from Discord using slash commands
and interactive panels.

## Quick Start

```
/peon                       Main interface (admin or server mode)
/create valheim myserver    Create a new game server
/server action:info server:valheim.myserver
                            Quick server control
/list servers               View all servers
/help                       Command reference
```

## How the Bot Decides What to Show

- **Control channel** — the channel named by `CONTROL_CHANNEL` in `.env`
  (`peon` by default) is the admin channel. Administrative commands such as
  `/create` only work here.
- **Game channels** — a channel named `game-servername` (e.g.
  `valheim-myvalheim`) is bound to that server; `/peon` opens its control
  panel.
- **Any other channel** — basic commands work everywhere.

## Command Reference

### `/peon [channel_type]`

Main interface. Without arguments it auto-detects admin vs server mode from
the channel; with `channel_type` (`admin` or `server`) it forces the mode.
In server mode it shows a persistent panel: start, stop (with timer),
restart, info, update, backup, edit description and delete.

### `/create <game_type> <server_name> [description]`

Creates a game server (admin only). Game types auto-complete from the
orchestrator's plan list.

```
/create valheim viking-adventure
/create valheim viking-adventure description:Epic Viking server
```

### `/server <action> [server] [timer] [mode]`

Quick server management.

Actions: `start`, `stop`, `restart`, `info`, `update`, `backup`.

- `server` — target server (`game.servername`); auto-detected from the
  channel name when omitted
- `timer` — for `stop`: schedule the shutdown (see timer formats below)
- `mode` — for `update`: `server`, `image`, `full` or `reinit`

```
/server action:start server:valheim.bob
/server action:stop server:minecraft.world timer:30m
/server action:update server:palworld.paradise mode:full
/server action:backup server:ark.island
```

### `/list <type>`

Lists `servers`, `orchestrators` or `plans`.

### `/about`, `/help`

Bot information and command help.

### `/debug <action>`

Diagnostics: `test_connectivity` (orchestrator connection and available
plans) or `list_plans`.

## Peon Quotes

Every `/peon` invocation opens with a random quote from the peons —
*"Zug zug!"*, *"Work, work."*, *"My life for the Horde!"*, *"Me busy. Leave
me alone!!"* — 22 of them in the default english set. Quotes live in
`reference/<language>/quotes.json` and follow the `LANGUAGE` setting; add
another language folder to localise them.

## Timer Formats

For scheduled stops:

```
15m or 15             15 minutes from now
2h                    2 hours from now
1d                    1 day from now
22:30                 today at 22:30
2026-12-31.23:59      a specific date and time
```

## Update Modes

| Mode | Effect |
|------|--------|
| `server` | Game files only (safest, fastest) |
| `image` | Container image |
| `full` | Both image and game files |
| `reinit` | Delete server data, then run `full` |

## Configuration

### Permissions

Required Discord permissions: Send Messages, Use Slash Commands, Embed
Links, Attach Files, Read Message History, Use External Emojis.
Permission integer: `137443262464`.

### Environment Variables

| Variable | Purpose |
|----------|---------|
| `DISCORD_TOKEN` | Bot token (required) |
| `LOCAL_API_KEY` | Orchestrator API key; keeps the local orchestrator entry's key in sync |
| `CONTROL_CHANNEL` | Admin channel name (default `peon`) |
| `COMMAND_PREFIX` | Legacy prefix commands (default `!`) |
| `LANGUAGE` | Message language (default `english`) |
| `TIMEZONE` | Timezone for scheduled times (default `UTC`) |
| `DEV_MODE` | Verbose logging |

### Orchestrator Registration

The bot reads orchestrators from `<deploy-dir>/config/peon.orchestrators.json`:

```json
[
    {
        "name": "Main Server",
        "url": "http://peon.orc:5000",
        "key": "your-peon-api-key"
    }
]
```

### Recommended Channel Structure

```
# peon               control channel (admin commands)
# valheim-adventure  game channel for valheim.adventure
# palworld-paradise  game channel for palworld.paradise
```

## Troubleshooting

??? question "Bot not responding to slash commands"
    - Verify the bot has the Use Slash Commands permission
    - Check the bot appears online in Discord
    - Re-invite the bot with updated permissions
    - Restart the bot: `docker restart peon.bot.discord`

??? question "Commands return 'No orchestrators registered'"
    - Add an orchestrator entry to `<deploy-dir>/config/peon.orchestrators.json`
      (see above) and restart the bot
    - Verify the orchestrator URL and API key
    - Test connectivity: `/debug test_connectivity`

??? question "Server creation fails with 404"
    - Check available game plans: `/list plans`
    - Verify the game name (auto-completion suggests valid values)
    - Check the orchestrator logs: `docker logs peon.orc`

??? question "'Interaction failed' errors"
    - Discord interactions must complete within a short window; for long
      operations (large downloads) use the web dashboard instead
    - Check the bot logs: `docker logs peon.bot.discord`

### Logs

```bash
docker logs peon.bot.discord -f   # bot
docker logs peon.orc -f           # orchestrator
```

## Legacy Prefix Commands

The bot historically used prefix commands (`!peon`, `!get`, `!start`).
Slash commands replace them; legacy invocations are answered with a
migration hint. The prefix itself is still configurable via
`COMMAND_PREFIX`.

## Related Documentation

- [Quick Start: First Server](../quick-start/first-server.md)
- [REST API](02_rest_api.md)
- [Web UI](../development/04_webui.md)
- [Game Catalog](../games.md)