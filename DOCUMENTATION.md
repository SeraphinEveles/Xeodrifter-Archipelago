# Xeodrifter for Archipelago: Documentation

Version 1.0.1

## Contents

- [Installing](#installing)
- [Playing](#playing)
- [Options](#options)
- [Items](#items)
- [Logic](#logic)
- [Checks](#checks)
- [PopTracker](#poptracker)
- [Troubleshooting](#troubleshooting)

## Installing

You need Xeodrifter on Steam (Windows) and Archipelago. The options template asks for 0.6.8.

1. Double-click `xeodrifter.apworld`, or put it in Archipelago's `custom_worlds` folder.
2. Restart the Archipelago Launcher.
3. Edit `Xeodrifter.yaml`, set your name, put it in Archipelago's `Players` folder and generate.

Finish any seed you are playing before you update the apworld.

## Playing

1. Open **Xeodrifter Client** from the Launcher and connect to your room.
2. Start Xeodrifter from Steam.
3. Start a **NEW MISSION in an empty file**. The client links that file to your seed.

Connect the client before you start the file. Saves from normal play or from another seed are refused.

- The client changes the running game in memory only. Your Xeodrifter files are not modified.
- Pickups keep their normal look and show "AP CHECK" when you collect them. The client window says what was sent.
- The ship refuses to land on a planet until you have its coordinates.
- If you get stuck, quit to the title screen and load your file. Checks you already sent are kept.
- Type `/xeodrifter` in the client to list your abilities, planets and upgrades.

## Options

| Option | Default | Choices |
|---|---|---|
| `goal` | `final_boss` | `final_boss`: beat the last boss. `all_bosses`: beat the other seven first as well |
| `planet_locks` | `true` | Planets 2, 3 and 4 stay locked until you find their coordinates |
| `starting_ability` | `random_opener` | `random_opener` (Submarine or Plane Shift), `submarine`, `plane_shift` or `none` |
| `combat_logic` | `true` | Expect health and gun upgrades before the later bosses |

With `none`, only the First Boss is open at the start.

## Items

- **Abilities:** Submarine, Plane Shift, Run, Rocket, Solar Flare and Phaze.
- **Coordinates:** one each for planets 2, 3 and 4, when `planet_locks` is on. You always start with Planet 1.
- **Upgrades:** Health Upgrade and Gun Upgrade.
- **Filler:** Health Refill.

## Logic

**Lava always needs Run.** At full speed you skim over the surface unharmed. Rocket or Phaze can get you over some pools,
but logic never expects it, and it never expects you to take damage crossing one.

**Combat logic** asks for a total number of health and gun upgrades, in any mix, before each later boss:

| Boss | Upgrades expected |
|---|---|
| Planet 1: First Boss | None |
| Planet 1: East Boss | None |
| Planet 2: West Boss | None |
| Planet 3: Far Boss | 4 |
| Planet 2: North Boss | 6 |
| Planet 4: Boss | 8 |
| Planet 3: Warp Core Thief | 10 |
| Final Boss | 10 |

You can fight them earlier if you like. Nothing in the game stops you.

## Checks

There are 31: 12 health pickups, 12 gun pickups and the seven bosses before the final one. You also need the planet's
coordinates when `planet_locks` is on, and the upgrades above for bosses when `combat_logic` is on.

### Planet 1 (Top)

| Check | Abilities needed |
|---|---|
| Health near Ship (Back Plane) | Plane Shift |
| Health above the Climb (Back Plane) | Plane Shift |
| Health in West Water Shaft | Submarine |
| Health in Upper East Cave | Submarine + Plane Shift + Rocket |
| Gun in Back Plane Water Tunnel | Submarine + Plane Shift |
| Gun over the Lava | Submarine + Run + Plane Shift **or** Submarine + Run + Rocket **or** Submarine + Run + Phaze |
| Gun behind Solar Door | Submarine + Plane Shift + Rocket + Solar Flare **or** Submarine + Plane Shift + Rocket + Phaze |
| First Boss | None |
| East Boss | Submarine + Plane Shift |

### Planet 2 (Left)

| Check | Abilities needed |
|---|---|
| Health across the Lava | Submarine + Run |
| Health in Back Plane Water Tunnel | Submarine + Plane Shift |
| Health at Bottom of the Slope | Submarine |
| Gun above the Water Shaft (Back Plane) | Submarine + Plane Shift |
| Gun in West Tunnel (Back Plane) | Submarine + Plane Shift |
| Gun behind Solar Door near West Boss | Submarine + Plane Shift + Solar Flare **or** Submarine + Phaze |
| Gun behind Solar Doors near North Boss | Submarine + Plane Shift + Run + Rocket + Solar Flare **or** Submarine + Plane Shift + Run + Rocket + Phaze |
| West Boss | Submarine |
| North Boss | Submarine + Plane Shift + Run + Rocket |

### Planet 3 (Right)

| Check | Abilities needed |
|---|---|
| Health in Sealed Pocket (Back Plane) | Plane Shift + Run + Phaze |
| Health atop the East Shaft | Plane Shift + Run + Rocket |
| Health behind Solar Door | Submarine + Plane Shift + Run + Solar Flare **or** Submarine + Plane Shift + Run + Phaze |
| Gun behind Solar Door near Ship | Plane Shift + Solar Flare **or** Plane Shift + Phaze |
| Gun atop the West Shaft (Back Plane) | Plane Shift + Run + Rocket |
| Gun behind Solar Door near Far Boss | Submarine + Plane Shift + Run + Rocket + Solar Flare **or** Submarine + Plane Shift + Run + Rocket + Phaze |
| Far Boss | Submarine + Plane Shift + Run |
| Warp Core Thief | Plane Shift + Run + Rocket + Phaze |

### Planet 4 (Bottom)

| Check | Abilities needed |
|---|---|
| Health in West Water Cave | Submarine |
| Health in Sealed Pocket (Back Plane) | Plane Shift + Phaze |
| Gun in East Water Cave | Submarine |
| Gun in Sealed Pocket (Back Plane) | Plane Shift + Phaze |
| Boss | Submarine + Plane Shift + Run + Rocket + Solar Flare **or** Plane Shift + Run + Rocket + Phaze |

The Warp Core Thief counts when the final chase begins. The Final Boss is the goal and needs the same abilities.

## PopTracker

Put `xeodrifter-poptracker.zip` in PopTracker's `packs` folder without unzipping it. Load **Xeodrifter Archipelago**,
click **AP**, and enter your room address and slot name. It needs PopTracker 0.26.2 or newer, or 0.32 or newer for hint
highlights.

- **Green:** in logic now.
- **Yellow:** you can reach it, but combat logic expects more upgrades first.
- **Red:** not reachable yet.
- **Grey:** done.

Striped gold areas on the maps are hidden passages, which is a spoiler. The tracker does not switch map tabs as you
travel. Use the tracker and apworld from the same release, since the tracker follows the apworld's logic.

## Troubleshooting

**The game runs too fast.** Xeodrifter expects a 60 Hz screen. Run it in a window (**Alt+Enter**) and turn on
**View > Throttle**. You may need to do this each launch. Capping the game at 60 fps in your graphics driver also works.

**The client cannot reach the game.** Run both as the same user, with neither or both as administrator.

**The client refuses my save.** It only accepts a file that was started while connected to that seed. Start a NEW MISSION
in an empty file.
