# LEGO Marvel Super Heroes Setup Guide

## Required Software

- [LEGO Marvel Super Heroes](https://store.steampowered.com/app/249130/) on Steam (Windows)
- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.7 or later
- The `lego_marvel_super_heroes.apworld` file

The client reads and writes the game's memory, so no game files are modified and nothing needs to be installed into
the game.

## Installing

1. Double-click `lego_marvel_super_heroes.apworld`, or copy it into your Archipelago `custom_worlds` folder.
2. Generate a game with a YAML made from the [options page](../player-options).

## Playing

1. Start LEGO Marvel Super Heroes and load (or start) the save slot you want to use for this seed. Use a separate
   slot for each seed: the client changes which characters and levels are unlocked in the loaded slot.
2. Open the Archipelago Launcher and start **LEGO Marvel Super Heroes Client**.
3. Connect to the server with `/connect <address>` (for example `/connect archipelago.gg:38281`) and enter your slot
   name.

The client finds the running game on its own. If you restart the game, the client reconnects to it.

## Current state

This world is a work in progress. The client currently:

- sends checks for completed levels, True Believer, Stan Lee, minikits, character unlocks and Character Tokens,
  and your goal,
- keeps every shuffled character locked until you receive it (and unlocks your starting characters),
- buys Red Bricks for you as you receive them (switch them on in the pause screen's Extras), and
- adds Studs items to your banked studs (shown in the hub, not on the in-level counter).

Story levels play in the game's usual order, and a level's checks are sent as soon as you do them, whether or not
you have received its Unlock yet.

## Troubleshooting

- The client only supports the current Steam version of the game.
- If checks don't send, make sure only one copy of the game is running.
