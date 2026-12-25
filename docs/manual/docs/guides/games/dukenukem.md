# Duke Nukem 3D (EDuke32)

![Duke Nukem 3D](../../images/game-logos/dukenukem.png)

## Before You Start

### Game Data Required

You **must** provide a legal copy of `DUKE3D.GRP` from your Duke Nukem 3D
installation and place it in the server's `data/` directory before
starting. You can obtain `DUKE3D.GRP` from:

- [Duke Nukem 3D: 20th Anniversary World Tour](https://store.steampowered.com/app/434050/) on Steam
- An original Duke Nukem 3D CD-ROM

!!! warning "Legal Requirement"
    A legitimate copy of `DUKE3D.GRP` is required. The server will not
    start without it.

### Multiplayer Notes

- EDuke32 multiplayer is **experimental**; network propagation of
  destructible walls and doors may not work perfectly.
- The default port is **23513/udp**.
- Clients must connect using [EDuke32](https://www.eduke32.com/) with
  matching game data.

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SERVER_NAME` | *None* | The name of your server |
| `MAX_PLAYERS` | `8` | Maximum number of players |
| `PORT` | `23513` | Server port (UDP) |
| `PASSWORD` | *None* | Server password (optional) |

## Stand-Alone Mode

The recipe can be used without the rest of PEON:
[stand-alone guide](https://github.com/the-peon-project/peon/tree/main/warplans/dukenukem#guide).
Deploying through PEON handles the setup for you.

## Links

- [Development docs](../../development/games/dukenukem.md)
- [GitHub project](https://github.com/the-peon-project/peon/tree/main/warplans/dukenukem)
- [EDuke32 official site](https://www.eduke32.com/)

## Credits

This war plan was contributed by
[dman1901](https://github.com/dman1901). Thank you for your contribution
to the PEON project.