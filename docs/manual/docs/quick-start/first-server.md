# Deploy Your First Server

This walkthrough creates a game server with PEON, using the Discord bot.
The web dashboard and REST API offer the same operations.

> "Off I go then..." — the peon, off to download your game files.

## Prerequisites

- PEON installed and running ([installation guide](installation.md))
- Discord bot configured and online
- Administrator permissions in your Discord server

## 1. Set Up Your Discord Channels

The bot treats one channel as its control (admin) channel — the channel
named by `CONTROL_CHANNEL` in `.env`, `peon` by default. Administrative
commands such as `/create` only work there.

For server-specific controls, create a channel per server named
`game-servername` (for example `valheim-myvalheim`). Running `/peon` in
such a channel opens a panel for that server.

## 2. Register an Orchestrator (first time only)

The bot reads its orchestrator list from
`<deploy-dir>/config/peon.orchestrators.json` (mounted into the bot
container). Add an entry for your orchestrator:

```json
[
    {
        "name": "Main Server",
        "url": "http://peon.orc:5000",
        "key": "your-peon-api-key"
    }
]
```

Use `http://peon.orc:5000` when the bot and orchestrator share the Docker
network, otherwise your host's reachable address. The key is the
`PEON_API_KEY` from your `.env`. Restart the bot container afterwards
(`docker restart peon.bot.discord`).

Confirm with `/list orchestrators` in the control channel.

## 3. Browse Available Games

```
/list plans
```

The full list, including rollout stages, is in the [game
catalog](../games.md).

## 4. Create the Server

In the control channel:

```
/create valheim myvalheim
```

With an optional description:

```
/create valheim myvalheim description:My first server
```

**Via the web dashboard:** open the dashboard, go to server management and
click **Deploy**. Select a game plan, fill in the name and the configuration
fields generated from that plan (defaults are pre-filled and required
settings are validated), then click **Deploy Server**.

## 5. Monitor Creation

PEON downloads the game files, configures the server, creates the container
and starts it. This takes a few minutes depending on the game's size.

## 6. Manage the Server

Quick actions from any channel:

```
/server action:start server:valheim.myvalheim
/server action:stop server:valheim.myvalheim
/server action:restart server:valheim.myvalheim
/server action:info server:valheim.myvalheim
```

In the `valheim-myvalheim` channel, running `/peon` opens a
server-specific panel with start, stop (with optional timer), restart, info,
update, backup and delete controls. See the
[Discord bot guide](../guides/50_bot_discord.md) for the full reference.

## 7. Connect to the Server

Get the connection details with:

```
/server action:info server:valheim.myvalheim
```

This shows the host IP, assigned port, status and player count. For
Valheim, join from the game client: **Join Game → Add server**, then enter
`your-server-ip:2456`.

## Common Operations

**Scheduled stops**

```
/server action:stop server:valheim.myvalheim timer:30m
/server action:stop server:valheim.myvalheim timer:22:00
```

**Updates**

```
/server action:update server:valheim.myvalheim mode:server
/server action:update server:valheim.myvalheim mode:full
```

Modes: `server` (game files), `image` (container image), `full` (both),
`reinit` (wipe server data, then full).

**Backups**

```
/server action:backup server:valheim.myvalheim
```

## Next Steps

- Run more servers of the same or different games:
  `/create palworld pals-paradise`
- Give each server its own Discord channel named `game-servername` for
  automatic context detection
- Explore the [user guides](../guides/index.md),
  [REST API](../guides/02_rest_api.md) and
  [web dashboard docs](../development/04_webui.md)

## Troubleshooting

**Server won't start**

1. Check host resources: `docker stats`
2. Verify the game's ports are free: `netstat -tulpn`
3. Review the orchestrator logs: `docker logs peon.orc`

**Can't connect to the server**

1. Verify the server is running: `/server action:info`
2. Check the host firewall
3. Confirm port forwarding if the host is behind a router

**Discord commands not working**

1. Check the bot's permissions
2. Confirm the bot is online
3. Re-invite the bot with updated permissions if needed

## Need Help?

- [Discord Community](https://discord.gg/KJFVyayH8g)
- [GitHub Issues](https://github.com/the-peon-project/peon/issues)
- [Full documentation](../guides/index.md)