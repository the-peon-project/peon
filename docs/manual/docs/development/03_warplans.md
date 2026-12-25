# War Plans

The War Plans module holds the unique game recipes that the orchestrator
uses to deploy specific game servers.

For the list of supported games, see the [game catalog](../games.md).

## Design Objectives

1. Confine recipe definitions to a simple `docker-compose.yml` and `.env`
   where possible.
2. Use the image build hierarchy below to decide on the approach.

### Image Build Hierarchy

Official container images are usually bespoke, so modifying the wider PEON
stack for them is not desirable. In order of preference:

1. Use an existing generic PEON container image, if one exists.
2. Log a request for enhancement to improve the existing build, if
   possible.
3. Use an official game server container image, if one exists, and add the
   PEON tweaks to the build.
4. Otherwise, create a PEON-compliant container.

## Recipe Format

See the [game server development docs](games/index.md) for the war plan
directory structure and the `plan.json` reference.

## Software Stack

*\*This may change as technologies and skills evolve.*

![Software Stack](../images/diagrams/diagram_warplans.png)

## Navigation

[![GitHub](../images/buttons/button_github.svg)](https://github.com/the-peon-project/peon/tree/main/warplans)
[![GitHub](../images/buttons/button_bug.svg)](https://github.com/the-peon-project/peon/issues/new/choose)
[![GitHub](../images/buttons/button_changelog.svg)](https://github.com/the-peon-project/peon/commits/main/warplans)