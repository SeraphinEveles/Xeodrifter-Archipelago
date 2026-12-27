"""Items, locations and what each check needs. No Archipelago imports, so the client can share it."""
from __future__ import annotations

from typing import NamedTuple

GAME = "Xeodrifter"
BASE_ID = 0x5844000

SUB, PLANE, RUN, ROCKET, SOLAR, PHAZE = ABILITIES = (
    "Submarine", "Plane Shift", "Run", "Rocket", "Solar Flare", "Phaze")
ABILITY_BITS = {name: 2 << i for i, name in enumerate(ABILITIES)}  # bits in the save's flag byte

PLANETS = {1: "Planet 1 (Top)", 2: "Planet 2 (Left)", 3: "Planet 3 (Right)", 4: "Planet 4 (Bottom)"}
PLANET_ITEMS = {n: f"{name} Coordinates" for n, name in PLANETS.items()}

HEALTH_UPGRADE, GUN_UPGRADE, REFILL = "Health Upgrade", "Gun Upgrade", "Health Refill"
VICTORY = "Warp Core"

ITEM_IDS = {name: BASE_ID + i for i, name in enumerate(
    (*ABILITIES, *PLANET_ITEMS.values(), HEALTH_UPGRADE, GUN_UPGRADE, REFILL), 1)}


class Check(NamedTuple):
    name: str
    planet: int
    kind: str                          # "boss", "gun" or "health"
    index: int                         # bit in the save
    needs: tuple[tuple[str, ...], ...]  # any one of these sets of abilities
    power: int = 0                     # health + gun upgrades expected when combat logic is on


# The ability sets come from simulating the game's own movement code over its level data for all 64 combinations,
# with the jump shortened by about half a tile so that nothing in logic is pixel perfect. Crossing a lava pool always
# needs Run, even where Rocket or Phaze could get over it.
CHECKS: tuple[Check, ...] = (
    Check("Planet 1: Health near Ship (Back Plane)", 1, "health", 0, ((PLANE,),)),
    Check("Planet 1: Health above the Climb (Back Plane)", 1, "health", 1, ((PLANE,),)),
    Check("Planet 1: Health in West Water Shaft", 1, "health", 2, ((SUB,),)),
    Check("Planet 1: Health in Upper East Cave", 1, "health", 3, ((SUB, PLANE, ROCKET),)),
    Check("Planet 1: Gun in Back Plane Water Tunnel", 1, "gun", 0, ((SUB, PLANE),)),
    Check("Planet 1: Gun over the Lava", 1, "gun", 1, ((SUB, RUN, PLANE), (SUB, RUN, ROCKET), (SUB, RUN, PHAZE))),
    Check("Planet 1: Gun behind Solar Door", 1, "gun", 2, ((SUB, PLANE, ROCKET, SOLAR), (SUB, PLANE, ROCKET, PHAZE))),
    Check("Planet 1: First Boss", 1, "boss", 0, ((),)),
    Check("Planet 1: East Boss", 1, "boss", 2, ((SUB, PLANE),)),

    Check("Planet 2: Health across the Lava", 2, "health", 4, ((SUB, RUN),)),
    Check("Planet 2: Health in Back Plane Water Tunnel", 2, "health", 5, ((SUB, PLANE),)),
    Check("Planet 2: Health at Bottom of the Slope", 2, "health", 6, ((SUB,),)),
    Check("Planet 2: Gun above the Water Shaft (Back Plane)", 2, "gun", 3, ((SUB, PLANE),)),
    Check("Planet 2: Gun in West Tunnel (Back Plane)", 2, "gun", 4, ((SUB, PLANE),)),
    Check("Planet 2: Gun behind Solar Door near West Boss", 2, "gun", 5, ((SUB, PLANE, SOLAR), (SUB, PHAZE))),
    Check("Planet 2: Gun behind Solar Doors near North Boss", 2, "gun", 6,
          ((SUB, PLANE, RUN, ROCKET, SOLAR), (SUB, PLANE, RUN, ROCKET, PHAZE))),
    Check("Planet 2: West Boss", 2, "boss", 1, ((SUB,),)),
    Check("Planet 2: North Boss", 2, "boss", 4, ((SUB, PLANE, RUN, ROCKET),), 6),

    Check("Planet 3: Health in Sealed Pocket (Back Plane)", 3, "health", 7, ((PLANE, RUN, PHAZE),)),
    Check("Planet 3: Health atop the East Shaft", 3, "health", 8, ((PLANE, RUN, ROCKET),)),
    Check("Planet 3: Health behind Solar Door", 3, "health", 9,
          ((SUB, PLANE, RUN, SOLAR), (SUB, PLANE, RUN, PHAZE))),
    Check("Planet 3: Gun behind Solar Door near Ship", 3, "gun", 7, ((PLANE, SOLAR), (PLANE, PHAZE))),
    Check("Planet 3: Gun atop the West Shaft (Back Plane)", 3, "gun", 8, ((PLANE, RUN, ROCKET),)),
    Check("Planet 3: Gun behind Solar Door near Far Boss", 3, "gun", 9,
          ((SUB, PLANE, RUN, ROCKET, SOLAR), (SUB, PLANE, RUN, ROCKET, PHAZE))),
    Check("Planet 3: Far Boss", 3, "boss", 3, ((SUB, PLANE, RUN),), 4),
    Check("Planet 3: Warp Core Thief", 3, "boss", 6, ((PLANE, RUN, ROCKET, PHAZE),), 10),

    Check("Planet 4: Health in West Water Cave", 4, "health", 10, ((SUB,),)),
    Check("Planet 4: Health in Sealed Pocket (Back Plane)", 4, "health", 11, ((PLANE, PHAZE),)),
    Check("Planet 4: Gun in East Water Cave", 4, "gun", 10, ((SUB,),)),
    Check("Planet 4: Gun in Sealed Pocket (Back Plane)", 4, "gun", 11, ((PLANE, PHAZE),)),
    Check("Planet 4: Boss", 4, "boss", 5,
          ((SUB, PLANE, RUN, ROCKET, SOLAR), (PLANE, RUN, ROCKET, PHAZE)), 8),
)
THIEF = next(c for c in CHECKS if c.kind == "boss" and c.index == 6)
LOCATION_IDS = {check.name: BASE_ID + i for i, check in enumerate(CHECKS, 1)}
LOGIC_POWER = max(check.power for check in CHECKS)  # upgrades that count for combat logic, half health and half gun
