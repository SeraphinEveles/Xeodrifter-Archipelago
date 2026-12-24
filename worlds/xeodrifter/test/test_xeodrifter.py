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
