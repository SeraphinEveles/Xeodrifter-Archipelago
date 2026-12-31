# Changelog

## v1.0.1 (2026-12-31)

### Archipelago world and client
- Universal Tracker now counts every health and gun upgrade you have. Before, it only counted 10 of them, so it could say you were not in go mode when you were.

### PopTracker pack
- The planet icons and the headings on the All Planets tab now say where each planet is: Top, Left, Right or Bottom.
- The pack can now tell you when a new version is out.

## v1.0.0 (2026-12-26)

Xeodrifter for Archipelago is out of beta.

### Logic
- **Lava pools always need Run.** Rocket and Phaze no longer count as ways across, which affects 12 checks on all four planets, plus the Final Boss. Before this, a few checks could expect very fast Phaze presses or taking damage.
- **Later bosses are pushed further back.** With combat logic on, they now expect more health and gun upgrades:

| Boss | Before | Now |
|---|---|---|
| Planet 3: Far Boss | 2 | 4 |
| Planet 2: North Boss | 3 | 6 |
| Planet 4: Boss | 4 | 8 |
| Warp Core Thief and Final Boss | 6 | 10 |

### Generation
- Seeds with `starting_ability: none` now place Submarine early in every case, and solo ones get a useful second check. This avoids seeds that could fail to generate.

### PopTracker pack
- Updated to match the new logic.

### Documentation
- Added `DOCUMENTATION.md`, covering setup, options, logic and what every check needs.

### Updating
- Finish your current seed first. The new logic applies to seeds generated with 1.0.0.
- Update the apworld, the yaml and the tracker together.

### Known issues
- **The game runs too fast on monitors above 60 Hz.** This is the game itself. In windowed mode (Alt+Enter), turn on **View > Throttle**. You may need to do this each launch.
- The tracker does not switch map tabs as you travel between planets.

## v0.1 - Beta (2026-12-24)

First public beta of Xeodrifter for Archipelago.

### Archipelago world and client
- 31 checks: 12 health pickups, 12 gun pickups and the seven bosses before the final one.
- Shuffles all six abilities, health and gun upgrades, and the landing coordinates for planets 2, 3 and 4.
- Two goals: beat the final boss, or beat all eight bosses.
- Options for planet locks, starting ability and combat logic.
- The client works on the running game in memory and does not modify your game files.
- Each save file is linked to its seed, so normal saves and saves from other seeds are left alone.

### PopTracker pack
- Joined-up maps of all four planets, plus an overview tab, made from the game's own art.
- Automatically tracks items, checks, hints, seed options and the final boss.
- Marks the back plane, water, lava, bosses and hidden passages. **Hidden passages are a spoiler.**

### Known issues
- **The game runs too fast on monitors above 60 Hz.** This is the game itself, not the randomizer. In windowed mode (Alt+Enter), turn on **View > Throttle**. You may need to do this each launch.
- The tracker does not switch map tabs as you travel between planets.
- This is a beta and has had limited testing in the real game. If an item doesn't arrive or a check doesn't send, please open an issue with the check's name and what the client window says.
