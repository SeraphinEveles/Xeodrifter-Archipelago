from dataclasses import dataclass

from Options import Choice, DefaultOnToggle, PerGameCommonOptions, StartInventoryPool


class PlanetLocks(DefaultOnToggle):
    """Lock planets 2, 3 and 4 until their Coordinates are found. The star chart refuses to land on a locked planet.

    You always start with Planet 1. The three Coordinates take the place of a few upgrades."""
    display_name = "Planet Locks"


class Goal(Choice):
    """What it takes to finish.

    Final Boss: beat the last boss and take the Warp Core.
    All Bosses: also beat the other seven bosses first."""
    display_name = "Goal"
    option_final_boss = 0
    option_all_bosses = 1
    default = 0


class CombatLogic(DefaultOnToggle):
    """Expect health or gun upgrades before the tougher bosses: more of them for each later boss.

    Turn this off if you are happy to fight any boss with the starting gun and three health."""
    display_name = "Combat Logic"


class StartingAbility(Choice):
    """Start with an ability. Without one, only a single check is open at the start.

    Random Opener: Submarine or Plane Shift, picked at random.
    None: start with nothing, like the original game."""
    display_name = "Starting Ability"
    option_random_opener = 0
    option_submarine = 1
    option_plane_shift = 2
    option_none = 3
    default = 0


@dataclass
class XeodrifterOptions(PerGameCommonOptions):
    goal: Goal
    planet_locks: PlanetLocks
    starting_ability: StartingAbility
    combat_logic: CombatLogic
    start_inventory_from_pool: StartInventoryPool
