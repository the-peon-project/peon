# About

PEON is an open-source Game Server as a Service (GSaaS) platform. Whether
self-hosted or in the cloud, it aims to be efficient with resources and to
provide modern tooling for managing any self-hostable game server.

![PEON Logo](./images/logo/PEON_R2L_medium.png)

## The Name

The project is named after the peon — the hardworking unit of an orcish war
party in real-time strategy games such as Warcraft II. A peon does the work
of tens: raising war camps with few resources and less time, keeping them
supplied while battles run at any hour, and tearing them down when the war
chief moves on. That is what PEON does for game servers — it handles the
heavy lifting of deployment and management so you can get playing.

## Goals

1. **Easy** — non-coders can deploy servers and have their friends join
   them, with no tinkering required. The war chief says what they want; the
   peon works out how.
2. **Any game** — if a game is self-hostable, PEON aims to support it.
3. **Efficient** — as few resources as possible, whether running on a home
   server or in the cloud.
4. **Fast** — servers should deploy, start and stop as quickly as possible.
   Battles do not wait.

The operating philosophy, in the peons' own words:

> "Work, work."

## Terminology

| Term | Meaning |
|------|---------|
| War Party | The host server where game servers are deployed |
| War Camp | A containerized game server |
| War Plan | The recipe used to deploy a game server |
| Orc | The orchestrator that manages deployment on a host (required on every host) |
| War Table | The shared container tooling that game servers run on |

In practice: the war chief (you) asks the orc (orchestrator) to raise a war
camp (game server) on the war party (host) from a war plan (recipe), while
the war table supplies the tools. Every PEON interface — Discord, web, CLI,
API — speaks to the same orc.

## Documentation

- [Installation and deployment](quick-start/installation.md)
- [Using PEON](guides/index.md)
- [Development](development/index.md) — recipes and source code
- [FAQ](faq.md)

## License

The project is MIT-licensed. Feel free to look around and use whatever you
wish.

## Support

- Report problems on [GitHub Issues](https://github.com/the-peon-project/peon/issues)
  and we will try to address them.
- Get involved — contributions are welcome; reach out on
  [Discord](https://discord.gg/KJFVyayH8g).
- Financial support via [Ko-fi](https://ko-fi.com/K3K567ILJ).

## Logo Credit

The logo is derived from artwork by
[André Kent - Artstation](https://www.artstation.com/artwork/W2E0RQ).
Please follow the link to his site and support him.

## Components

| Component | Description | Images |
|-----------|-------------|--------|
| [Orchestrator](./development/01_orchestrator.md) | Manages all game servers; interfaced over REST | [![Docker Pulls](https://img.shields.io/docker/pulls/umlatt/peon.orc.svg)](https://hub.docker.com/r/umlatt/peon.orc) [![Docker Stars](https://img.shields.io/docker/stars/umlatt/peon.orc.svg)](https://hub.docker.com/r/umlatt/peon.orc) |
| [Web UI](./development/04_webui.md) | Website to manage PEON hosts and their game servers | [![Docker Pulls](https://img.shields.io/docker/pulls/umlatt/peon.webui.svg)](https://hub.docker.com/r/umlatt/peon.webui) [![Docker Stars](https://img.shields.io/docker/stars/umlatt/peon.webui.svg)](https://hub.docker.com/r/umlatt/peon.webui) |
| [Contained Steam](./development/02_wartable.md#contained-steam) | SteamCMD-based container with basic PEON integration (runs stand-alone too) | [![Docker Pulls](https://img.shields.io/docker/pulls/umlatt/steamcmd.svg)](https://hub.docker.com/r/umlatt/steamcmd) [![Docker Stars](https://img.shields.io/docker/stars/umlatt/steamcmd.svg)](https://hub.docker.com/r/umlatt/steamcmd) |
| [Steamed Wine](./development/02_wartable.md#steamed-wine) | As Contained Steam, with Wine for Windows-only servers | [![Docker Pulls](https://img.shields.io/docker/pulls/umlatt/steamcmd-winehq.svg)](https://hub.docker.com/r/umlatt/steamcmd-winehq) [![Docker Stars](https://img.shields.io/docker/stars/umlatt/steamcmd-winehq.svg)](https://hub.docker.com/r/umlatt/steamcmd-winehq) |
| [Discord Bot](./development/50_bot_discord.md) | Manage servers from Discord, including friends groups | [![Docker Pulls](https://img.shields.io/docker/pulls/umlatt/peon.bot.discord.svg)](https://hub.docker.com/r/umlatt/peon.bot.discord) [![Docker Stars](https://img.shields.io/docker/stars/umlatt/peon.bot.discord.svg)](https://hub.docker.com/r/umlatt/peon.bot.discord) |