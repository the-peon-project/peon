# CLI

A command-line tool to manage PEON services on the host, with extended
access and control.

## Installation

If not installed by the deployment script, install manually from `cli/` in
the monorepo:

1. Copy the `cli/` folder to your preferred path.
2. Create the file `./config/peon_dir` inside that folder.
3. Put the full path of the PEON installation directory (e.g.
   `/home/myuser/peon`) into the `peon_dir` file.
4. Add `cli/bin` to your PATH, if you wish.

## Usage

### Interactive Mode

Run `./peon` with no arguments for the interactive administration menu
(list all containers, PEON application containers, game containers).

### Non-Interactive Mode

Run `./peon [flags]` to execute an action and exit:

| Flag | Effect |
|------|--------|
| `-h, --help` | Show help |
| `-t, --status` | Status of all containers |
| `-l, --list` | List running game containers |
| `-m, --metrics` | Performance statistics for all running containers |
| `-c, --capacity` | Storage space and capacity usage for all Docker components |
| `-u, --update` | Update infrastructure containers |
| `-d, --redeploy` | Redeploy the infrastructure containers |
| `-s, --start` | Start infrastructure containers |
| `-p, --stop` | Stop infrastructure containers |
| `-r, --restart` | Restart infrastructure containers |
| `-k, --kill` | Kill all running containers |

Infrastructure compose actions always target the PEON installation root.

## Companion Tools

The `cli/bin` folder also ships:

- `connect` — shell into a PEON container (restricted to `peon.*`
  containers; `--any` overrides)
- `logs` — tail a container's logs (same restriction; `--any` overrides)
- `test_port` — test connectivity to `<host> <port>`

## Release Notes

**1.0.0** — removed the `peon_dir` file from the build.