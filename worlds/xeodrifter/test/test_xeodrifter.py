from test.bases import WorldTestBase

from ..data import CHECKS, GAME


class XeodrifterTest(WorldTestBase):
    game = GAME


class TestDefault(XeodrifterTest):
    def test_start_is_open(self) -> None:
        self.assertGreaterEqual(sum(self.can_reach_location(c.name) for c in CHECKS), 2)


class TestFromNothing(XeodrifterTest):
    options = {"starting_ability": "none"}

    def test_start(self) -> None:
        reachable = [c.name for c in CHECKS if self.can_reach_location(c.name)]
        self.assertEqual(reachable, ["Planet 1: First Boss"])

    def test_vanilla_boss_order(self) -> None:
        self.collect_by_name(["Planet 2 (Left) Coordinates", "Planet 3 (Right) Coordinates",
                              "Planet 4 (Bottom) Coordinates", "Health Upgrade", "Gun Upgrade"])
        order = (("Planet 1: First Boss", "Submarine"), ("Planet 2: West Boss", "Plane Shift"),
                 ("Planet 1: East Boss", "Run"), ("Planet 3: Far Boss", "Rocket"),
                 ("Planet 2: North Boss", "Solar Flare"), ("Planet 4: Boss", "Phaze"))
        for boss, ability in order:
            self.assertTrue(self.can_reach_location(boss), boss)
            self.assertFalse(self.can_reach_location("Final Boss"))
            self.collect_by_name(ability)
        self.assertTrue(self.can_reach_location("Final Boss"))


class TestAllBosses(XeodrifterTest):
    options = {"goal": "all_bosses"}


class TestOpenPlanets(XeodrifterTest):
    options = {"planet_locks": False, "combat_logic": False}


class TestLavaNeedsRun(XeodrifterTest):
    options = {"starting_ability": "none", "planet_locks": False, "combat_logic": False}
    lava = ("Planet 1: Gun over the Lava", "Planet 2: Health across the Lava",
            "Planet 2: Gun behind Solar Doors near North Boss", "Planet 2: North Boss",
            "Planet 3: Health in Sealed Pocket (Back Plane)", "Planet 3: Health atop the East Shaft",
            "Planet 3: Health behind Solar Door", "Planet 3: Gun atop the West Shaft (Back Plane)",
            "Planet 3: Gun behind Solar Door near Far Boss", "Planet 3: Far Boss", "Planet 3: Warp Core Thief",
            "Planet 4: Boss", "Final Boss")

    def test_lava(self) -> None:
        self.collect_all_but(["Run", "Warp Core"])
        for name in self.lava:
            self.assertFalse(self.can_reach_location(name), name)
        self.collect_by_name("Run")
        for name in self.lava:
            self.assertTrue(self.can_reach_location(name), name)


class TestUniversalTracker(XeodrifterTest):
    def test_upgrades_count_only_when_tracking(self) -> None:
        for name in ("Health Upgrade", "Gun Upgrade"):
            self.assertFalse(self.world.create_item(name).advancement)
        self.multiworld.generation_is_fake = True
        for name in ("Health Upgrade", "Gun Upgrade"):
            self.assertTrue(self.world.create_item(name).advancement)
