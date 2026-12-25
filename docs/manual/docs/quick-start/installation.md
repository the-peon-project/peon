# Installation

Deploy PEON with Docker Compose.

## Prerequisites

- Docker 20.10 or higher, with Docker Compose v2
- A Linux host (Ubuntu 20.04+ recommended), ~4 GB RAM and 2 CPU cores minimum

Verify with:

```bash
docker --version
docker compose version
```

## 1. Download PEON

```bash
git clone https://github.com/the-peon-project/peon.git
cd peon
```

## 2. Configure the environment

```bash
cp .env.sample .env
nano .env
```

Key variables:

```env
# Orchestrator
PEON_API_KEY=***
PEON_DIRECTORY=/home/myuser/peon

# Discord bot (optional — skip if you will not run the bot)
DISCORD_TOKEN=***

# Optional shared cache for SteamCMD and proxy-aware downloads
PEON_CACHE_ENABLED=false
PEON_CACHE_URL=http://host.docker.internal:3128
PEON_CACHE_BYPASS=localhost,127.0.0.1,host.docker.internal,peon.orc,peon.webui,peon.db

# Optional HTTPS reverse proxy (Caddy + Let's Encrypt)
PEON_PROXY_ENABLED=false
PEON_PROXY_DOMAIN=server.example.com
PEON_PROXY_EMAIL=ops@example.com
PEON_WEBUI_HOST_PORT=80
```

## 3. Start PEON

Run the deployment script. With no arguments it presents an interactive
menu; with flags it runs non-interactively:

```bash
./deploy_peon.sh
```

```bash
./deploy_peon.sh --orchestrator --webui --dbot <token> \
  --proxy --proxy-domain server.example.com --proxy-email ops@example.com
```

Script options:

| Flag | Effect |
|------|--------|
| `-o, --orchestrator` | Enable the orchestrator |
| `-k, --apikey <key>` | Set a custom orchestrator API key |
| `-w, --webui` | Enable the web UI (and its database) |
| `-p, --proxy` | Enable the reverse proxy with automatic Let's Encrypt certificates |
| `-m, --proxy-domain <domain>` | Public domain for the reverse proxy |
| `-e, --proxy-email <email>` | Email for Let's Encrypt registration |
| `-c, --cache` | Enable the shared download cache proxy |
| `-d, --documentation` | Enable the documentation container |
| `-1, --dbot <token>` | Enable the Discord bot (token required) |
| `-h, --help` | Show help |

Depending on what you enable, the stack starts:

- **Orchestrator** — core API service, port 5000
- **Web UI + database** — browser interface, port `PEON_WEBUI_HOST_PORT`
  (default 80)
- **Discord bot** — slash-command interface
- **Cache proxy** — shared download cache, port 3128 (when enabled)
- **Reverse proxy** — Caddy on ports 80/443 (when enabled)

When the cache proxy is enabled, generated game server manifests receive
standard proxy environment variables, so downloads that honour
`HTTP_PROXY`/`HTTPS_PROXY` reuse cached content instead of re-fetching from
the internet on every update.

## 4. Verify

```bash
docker compose ps
```

All enabled services should be running. API documentation:

- Web UI backend: `http://localhost/docs`
- Orchestrator docs through the Web UI sub-path:
  `http://localhost/api/proxy/{orchestrator_id}/docs`

:::warning{title="Updating containers: keep the service aliases"}
The reverse proxy (and the Web UI / Discord bot) reach each other by
Docker Compose service name (`webapp`, `orc`, …), which Compose registers
as a DNS alias on the shared network. Recreating a container with a plain
`docker run` instead of `docker compose` drops those aliases, and the proxy
will return 502 even though every container is healthy. Re-add the alias
with `docker network connect --alias webapp …` — see the
[FAQ](../faq.md#i-get-a-502-bad-gateway-from-the-web-ui) for the full fix.
:::

## Discord Bot Setup

1. Create an application in the
   [Discord Developer Portal](https://discord.com/developers/applications)
   and add a bot.
2. Copy the bot token into `.env` (`DISCORD_TOKEN`).
3. Grant the bot these permissions: Send Messages, Use Slash Commands,
   Embed Links, Attach Files, Read Message History, Use External Emojis.
   Permission integer: `137443262464`.
4. Invite it with your client ID:

```
https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&permissions=137443262464&scope=bot%20applications.commands
```

5. In your Discord server, run `/peon` — the PEON interface should appear.

For bot configuration and commands, see the [Discord bot guide](../guides/50_bot_discord.md).

## Troubleshooting

**Bot not responding**

- Check `DISCORD_TOKEN` in `.env`
- Verify the bot's permissions in your Discord server
- Check the logs: `docker logs peon.bot.discord`

**API errors**

- Verify the orchestrator is running:
  `curl http://localhost:5000/api/v1/orchestrator -H "X-Api-Key: <key>"`
- Check the API key configuration
- Review the logs: `docker logs peon.orc`

**Container startup issues**

- Ensure the Docker daemon is running
- Check available disk space
- Verify the required ports are free

## Getting Help

- [User Guides](../guides/index.md)
- [Report Issues](https://github.com/the-peon-project/peon/issues)
- [Discord Community](https://discord.gg/KJFVyayH8g)

For running components from source or advanced setups, see the
[development documentation](../development/index.md).