# Xeodrifter-Archipelago

AP implementation of Xeodrifter made using Claude AI

An [Archipelago](https://archipelago.gg) world for the Steam version of Xeodrifter, with a client and a PopTracker
pack.

## Downloads

Get these from the [Releases page](https://github.com/SeraphinEveles/Xeodrifter-Archipelago/releases):

| File | What it is |
|---|---|
| `xeodrifter.apworld` | The Archipelago world and client |
| `Xeodrifter.yaml` | Options template |
| `xeodrifter-poptracker.zip` | PopTracker pack with maps and auto-tracking |

The [documentation](DOCUMENTATION.md) has the full details. This page is the short version.

## What gets shuffled

- **31 checks:** 12 health pickups, 12 gun pickups and the seven bosses before the final one.
- **Items:** all six abilities (Submarine, Plane Shift, Run, Rocket, Solar Flare, Phaze), health and gun upgrades, and
  the landing coordinates for planets 2, 3 and 4.

## Options

| Option | Default | What it does |
|---|---|---|
| `goal` | `final_boss` | Beat the final boss, or beat the other seven as well (`all_bosses`) |
| `planet_locks` | `true` | Planets 2, 3 and 4 stay locked until you find their coordinates |
| `starting_ability` | `random_opener` | Start with Submarine or Plane Shift at random, one you choose, or none |
| `combat_logic` | `true` | Expect health and gun upgrades before the later bosses |

Crossing a lava pool always needs Run in logic.

## Setup

You need Xeodrifter on Steam (Windows) and Archipelago. The template asks for 0.6.8.

1. Double-click `xeodrifter.apworld`, or put it in Archipelago's `custom_worlds` folder, then restart the Launcher.
2. Edit `Xeodrifter.yaml`, set your name, and generate a seed as usual.
3. Open **Xeodrifter Client** from the Launcher and connect to your room.
4. Start Xeodrifter from Steam and start a **NEW MISSION in an empty file**. The client links that file to your seed.

Connect the client before you start the file. Saves from normal play or from another seed are refused.

The client only changes the running game in memory. It does not modify your Xeodrifter files.

### Game running too fast?

Xeodrifter expects a 60 Hz screen and speeds up on faster monitors. Run it in a window (**Alt+Enter**) and turn on
**View > Throttle**. The game does not seem to remember this, so you may need to do it each launch. Capping the game at
60 fps in your graphics driver also works.

## PopTracker

1. Put `xeodrifter-poptracker.zip` in PopTracker's `packs` folder. Do not unzip it.
2. Load **Xeodrifter Archipelago**, click **AP**, and enter your room address and slot name.

It needs PopTracker 0.26.2 or newer, or 0.32 or newer for hint highlights. The maps mark hidden passages in striped
gold, which is a spoiler if you want to find them yourself.

## Building

`python tools/build.py` packs everything into `dist/`. The world's source is in `worlds/xeodrifter` and the tracker's is
in `poptracker`.

PopTracker reads `tracker/versions.json` to offer updates. When you release a new tracker, add its version, download link
and SHA-256 there.

## AI disclosure

This project was made with the help of AI. The Claude AI assistant by Anthropic helped analyze the game and write the
world, the client, the tracker, the documentation and the changelog. The work was directed, tested in the game and
approved by the project owner. Not every option has been tested on every setup, so please report problems as issues.

## Credits

Xeodrifter is by Renegade Kid. The map and icon art in the PopTracker pack comes from the game and belongs to its
owners. This is an unofficial fan project, and you need your own copy of the game to play.

## License

The code is under the [MIT License](LICENSE). The game art in the PopTracker pack is not covered by it.
