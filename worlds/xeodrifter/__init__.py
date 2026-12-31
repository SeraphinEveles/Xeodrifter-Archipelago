from __future__ import annotations

from BaseClasses import CollectionState, Item, ItemClassification, Location, LocationProgressType, Region, Tutorial
from worlds.AutoWorld import WebWorld, World
from worlds.LauncherComponents import Component, Type, components, launch

from .data import (ABILITIES, CHECKS, GAME, GUN_UPGRADE, HEALTH_UPGRADE, ITEM_IDS, LOCATION_IDS, LOGIC_POWER, PLANET_ITEMS,
                   PLANE, PLANETS, REFILL, SUB, THIEF, VICTORY, Check)
from .options import Goal, StartingAbility, XeodrifterOptions


def launch_client(*args: str) -> None:
    from .client import main
    launch(main, name="XeodrifterClient", args=args)


components.append(Component("Xeodrifter Client", func=launch_client, component_type=Type.CLIENT,
                            game_name=GAME, supports_uri=True))


class XeodrifterItem(Item):
    game = GAME


class XeodrifterLocation(Location):
    game = GAME


class XeodrifterWeb(WebWorld):
    theme = "partyTime"
    tutorials = [Tutorial("Setup Guide", "How to play Xeodrifter with Archipelago.", "English",
                          "setup_en.md", "setup/en", ["Xeodrifter apworld"])]


class XeodrifterWorld(World):
    """Xeodrifter is a small Metroidvania: four planets, eight bosses, and an interstellar drifter whose warp core
    was stolen. Shift between two planes, dive, dash and rocket your way to getting it back."""
    game = GAME
    web = XeodrifterWeb()
    options_dataclass = XeodrifterOptions
    options: XeodrifterOptions
    item_name_to_id = ITEM_IDS
    location_name_to_id = LOCATION_IDS
    item_name_groups = {"Abilities": set(ABILITIES), "Coordinates": set(PLANET_ITEMS.values()),
                        "Upgrades": {HEALTH_UPGRADE, GUN_UPGRADE}}
    location_name_groups = {
        **{f"Planet {n}": {c.name for c in CHECKS if c.planet == n} for n in PLANETS},
        "Bosses": {c.name for c in CHECKS if c.kind == "boss"},
    }
    origin_region_name = "Ship"

    opener: str | None = None

    def generate_early(self) -> None:
        choice = self.options.starting_ability
        if choice == StartingAbility.option_none:
            self.opener = None
        else:
            self.opener = {StartingAbility.option_submarine: SUB, StartingAbility.option_plane_shift: PLANE}.get(
                choice.value) or self.random.choice((SUB, PLANE))
            self.push_precollected(self.create_item(self.opener))
        if self.opener is None or (self.multiworld.players == 1 and self.options.planet_locks and self.opener != SUB):
            # With so few checks open at the start, the fill needs Submarine early to be sure to succeed.
            self.multiworld.early_items[self.player][SUB] = 1
        self.push_precollected(self.create_item(PLANET_ITEMS[1]))
        if not self.options.planet_locks:
            for n in (2, 3, 4):
                self.push_precollected(self.create_item(PLANET_ITEMS[n]))

    def create_item(self, name: str) -> XeodrifterItem:
        if name == VICTORY:
            return XeodrifterItem(name, ItemClassification.progression, None, self.player)
        if name in (HEALTH_UPGRADE, GUN_UPGRADE):
            # Universal Tracker rebuilds the items a player has with this. Any upgrade helps in a fight, so let it count
            # them all and not only the ones that the seed was generated around.
            tracking = getattr(self.multiworld, "generation_is_fake", False)
            kind = ItemClassification.progression if tracking else ItemClassification.useful
        elif name == REFILL:
            kind = ItemClassification.filler
        else:
            kind = ItemClassification.progression
        return XeodrifterItem(name, kind, ITEM_IDS[name], self.player)

    def get_filler_item_name(self) -> str:
        return REFILL

    def create_items(self) -> None:
        pool = [name for name in ABILITIES if name != self.opener]
        if self.options.planet_locks:
            pool += [PLANET_ITEMS[n] for n in (2, 3, 4)]
        room = len(CHECKS) - len(pool)
        health = min(12, (room + 1) // 2)
        guns = min(12, room - health)
        pool += [HEALTH_UPGRADE] * health + [GUN_UPGRADE] * guns
        pool += [REFILL] * (len(CHECKS) - len(pool))
        items = [self.create_item(name) for name in pool]
        if self.options.combat_logic:
            # Only as many upgrades as the hardest boss asks for take part in logic. Making all of them progression
            # would choke the single check that is open at the start.
            for name in (HEALTH_UPGRADE, GUN_UPGRADE):
                for item in [i for i in items if i.name == name][:LOGIC_POWER // 2]:
                    item.classification = ItemClassification.progression_deprioritized_skip_balancing
        self.multiworld.itempool += items

    def create_regions(self) -> None:
        ship = Region("Ship", self.player, self.multiworld)
        self.multiworld.regions.append(ship)
        for n, name in PLANETS.items():
            region = Region(name, self.player, self.multiworld)
            self.multiworld.regions.append(region)
            region.add_locations({c.name: LOCATION_IDS[c.name] for c in CHECKS if c.planet == n}, XeodrifterLocation)
            ship.connect(region, f"Land on {name}", lambda state, key=PLANET_ITEMS[n]: state.has(key, self.player))
        final = XeodrifterLocation(self.player, "Final Boss", None, self.get_region(PLANETS[THIEF.planet]))
        final.place_locked_item(self.create_item(VICTORY))
        final.parent_region.locations.append(final)

    def pre_fill(self) -> None:
        # Alone with no starting ability, the first two checks open one at a time. If the second holds something that
        # opens nothing, the seed runs dry.
        if self.multiworld.players > 1 or self.opener is not None or not self.options.planet_locks:
            return
        spot = self.get_location("Planet 1: Health in West Water Shaft")
        keys = [item for item in self.multiworld.itempool if item.player == self.player
                and item.name in (PLANE, PLANET_ITEMS[2], PLANET_ITEMS[4])]
        if keys and spot.item is None and spot.progress_type != LocationProgressType.EXCLUDED:
            item = self.random.choice(keys)
            self.multiworld.itempool.remove(item)
            spot.place_locked_item(item)

    def fill_hook(self, progitempool: list[Item], usefulitempool: list[Item], filleritempool: list[Item],
                  fill_locations: list[Location]) -> None:
        # The fill works from the end of the list and has the most room at the beginning, so place the upgrades that
        # combat logic counts first and leave the abilities to fit around them.
        progitempool.sort(key=lambda item: item.player == self.player and item.name in (HEALTH_UPGRADE, GUN_UPGRADE))

    def can_do(self, state: CollectionState, check: Check) -> bool:
        if self.options.combat_logic and check.power \
                and state.count_from_list((HEALTH_UPGRADE, GUN_UPGRADE), self.player) < check.power:
            return False
        return any(state.has_all(needs, self.player) for needs in check.needs)

    def set_rules(self) -> None:
        for check in CHECKS:
            self.get_location(check.name).access_rule = lambda state, c=check: self.can_do(state, c)
        final = self.get_location("Final Boss")
        if self.options.goal == Goal.option_all_bosses:
            bosses = [self.get_location(c.name) for c in CHECKS if c.kind == "boss"]
            final.access_rule = lambda state: all(boss.can_reach(state) for boss in bosses)
            for boss in bosses:
                self.multiworld.register_indirect_condition(boss.parent_region,
                                                            self.get_entrance(f"Land on {boss.parent_region.name}"))
        else:
            final.access_rule = lambda state: self.can_do(state, THIEF)
        self.multiworld.completion_condition[self.player] = lambda state: state.has(VICTORY, self.player)

    def fill_slot_data(self) -> dict:
        return {"goal": self.options.goal.value, "planet_locks": bool(self.options.planet_locks),
                "combat_logic": bool(self.options.combat_logic)}
