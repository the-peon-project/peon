# FAQ

Common questions about the PEON project.

## General

### What is PEON?

PEON is an open-source Game Server as a Service (GSaaS) platform. It deploys
dedicated game servers as Docker containers on a host you control, and lets
you manage them through Discord, a web dashboard, a command-line tool, or a
REST API.

### Is PEON free?

Yes. PEON is released under the MIT License: free for personal and
commercial use, with no subscription or licensing costs. You only pay for
the hardware or cloud instance you host it on. Free as in speech — the war
chief's purse stays closed.

### Which games does PEON support?

The [game catalog](games.md) lists 100 self-hostable game servers at
different rollout stages, including Valheim, Palworld, Counter-Strike 2,
CS:GO, Enshrouded, Satisfactory, Rust, Terraria and V Rising. Games marked
`working` are considered operational; `untested` plans may need per-title
tuning before production use.

### Can I run multiple servers, and multiple instances of the same game?

Yes. You can run as many servers as your host resources allow, and multiple
instances of the same game, each with its own name and port. For example:

```
/create valheim Vikings-PvE
/create valheim Vikings-PvP
```

As a rough guide, a 4 GB host suits two or three small game servers; larger
instances (Palworld, ARK, CS2) need considerably more memory.

## Installation

### What do I need to run PEON?

- A Linux server (Ubuntu 20.04+ recommended) with Docker and Docker Compose
- Around 4 GB RAM and 2 CPU cores minimum, plus disk space for game files
  (100 GB SSD recommended for production)

### Can I run PEON on Windows or macOS?

PEON is designed for Linux. On Windows use WSL2 or Docker Desktop; on macOS
use Docker Desktop. A Linux VPS, dedicated server, cloud instance, or home
server with a public IP is the straightforward option.

### How do I install PEON?

Follow the [installation guide](quick-start/installation.md). In short:

```bash
git clone https://github.com/the-peon-project/peon.git
cd peon
cp .env.sample .env   # edit settings
./deploy_peon.sh
```

### Can I install PEON on shared hosting?

No. PEON needs full server access and a working Docker installation, which
shared hosting typically does not provide.

## Using PEON

### How do I create my first game server?

1. Install PEON (see above).
2. Add the Discord bot to your server, or use the web dashboard.
3. Create a server, for example with `/create valheim MyServer`.
4. Wait for the deployment to finish (typically a few minutes, depending on
   the game).
5. Get the connection details and play.

See the [first server tutorial](quick-start/first-server.md) for the full
walkthrough.

### Can I manage servers without Discord?

Yes. PEON offers four interfaces to the same orchestrator API:

- **Discord bot** — slash commands and interactive panels
- **Web UI** — browser dashboard
- **REST API** — for automation and integrations
- **CLI** — command-line administration of the host

### How do I configure a server?

Server settings come from the game's war plan (environment variables and
config files). Query `GET /api/v1/plan/<game_uid>` on the orchestrator to
see the settings a plan exposes; the web dashboard's deploy form renders
them for you. Consult the game's guide in the
[game guides](guides/games/index.md) for manual configuration options.

### How do I update a game server?

From Discord:

```
/server action:update server:valheim.myserver mode:server
```

Modes: `server` (game files only), `image` (container image), `full` (both),
`reinit` (wipe server data, then full). The web dashboard and REST API
(`PUT /api/v1/server/update/<server>`) offer the same actions.

### How do backups work?

PEON does not run a scheduled backup daemon. To take a copy of a server's
config and user files, use the bot's backup action or the API:

```
/server action:backup server:valheim.myserver
```

```bash
curl -H "X-Api-Key: <key>" \
  http://localhost:5000/api/v1/server/save/valheim.myserver
```

The orchestrator stages the download under its backup directory (on the
host, `$PEON_DIRECTORY/backup`).

## Troubleshooting

### I get a 502 (Bad Gateway) from the web UI

A 502 means the reverse proxy (Caddy) could not reach the Web UI. In a
default deployment the Caddyfile proxies to the Docker Compose service name
(`webapp`), not the container name (`peon.webui`):

```
{$PEON_PROXY_DOMAIN} {
    tls {$PEON_PROXY_EMAIL}
    encode gzip
    reverse_proxy webapp:80
}
```

This breaks when a container is recreated outside of `docker compose` (for
example a manual `docker run` during an image upgrade): Compose normally
registers each service name as a DNS alias on the shared network, and a
manual recreate drops it.

Diagnosis:

```bash
# Caddy logs show the failing upstream lookup:
docker logs peon.proxy --tail 20
#   "dial tcp: lookup webapp on 127.0.0.11:53: server misbehaving"

# Confirm the alias is missing:
docker inspect peon.webui --format '{{(index .NetworkSettings.Networks "peon_zugnet").Aliases}}'
#   []   <- aliases were dropped
```

Fix — re-attach the network with the service alias (no container recreate,
data untouched):

```bash
IP=$(docker inspect peon.webui --format '{{(index .NetworkSettings.Networks "peon_zugnet").IPAddress}}')
docker network disconnect peon_zugnet peon.webui
docker network connect --alias webapp --ip "$IP" peon_zugnet peon.webui
```

The same applies to other services referenced by name on the network (such
as the `orc` alias used by the Web UI backend and Discord bot). Prefer
`docker compose up -d` for container updates so aliases are managed for you.

### My server won't start

Check, in order:

1. Host resources (`docker stats`) — CPU, memory and disk.
2. Port conflicts (`netstat -tulpn`) — game ports may already be in use.
3. Orchestrator logs: `docker logs peon.orc`.
4. The game server's own logs in its container directory.

### Players can't connect

1. Confirm the server is running (`/server action:info`).
2. Check the host firewall allows the game's port(s).
3. If behind a router, confirm port forwarding.
4. Give players the external IP, not the internal one.

### The Discord bot is not responding

1. Check the bot appears online in Discord.
2. Verify its permissions (see the [bot guide](guides/50_bot_discord.md)).
3. Check the logs: `docker logs peon.bot.discord`.
4. Restart it: `docker restart peon.bot.discord`.
5. For connectivity problems, run `/debug test_connectivity`.

## Security

### Is PEON secure?

Each game server runs in its own Docker container with resource limits, and
the orchestrator API is protected by an API key. PEON is self-hosted: there
is no telemetry and no third-party service in the request path — game data
stays on your server.

To harden an installation:

1. Set a strong `PEON_API_KEY` in `.env`.
2. Expose only the ports you need (orchestrator 5000, web UI, proxy 80/443).
3. Keep Docker and PEON images updated.
4. Restrict Discord bot permissions to what is needed.

### Can PEON run offline?

The platform needs internet access to pull Docker images and download game
files. Once deployed, a game server can run on a LAN without internet
(players still need a path to the host).

## Support and Contributing

### Where can I get help?

- [Discord](https://discord.gg/KJFVyayH8g) — real-time chat and help
- [GitHub Issues](https://github.com/the-peon-project/peon/issues) — bugs
  and feature requests
- [Documentation](guides/index.md) — guides and references

### How can I contribute?

- Report bugs and request features on [GitHub Issues](https://github.com/the-peon-project/peon/issues)
- Add or improve [game plans](development/games/index.md)
- Improve the [documentation](https://github.com/the-peon-project/peon/tree/main/docs)
- See the [development guide](development/index.md) for setup and code standards

### Is PEON stable enough for production?

The `working` games in the catalog are considered operational, and the
orchestrator REST API is at a stable v1. `untested` plans need validation
before production use. As with any self-hosted service, take regular
backups and test updates before applying them widely.