from __future__ import annotations

import asyncio
import hashlib
import logging
from collections import Counter

import Utils
from CommonClient import (ClientCommandProcessor, CommonContext, get_base_parser, gui_enabled, handle_url_arg, logger,
                          server_loop)
from NetUtils import ClientStatus

from .data import (ABILITIES, ABILITY_BITS, CHECKS, GAME, GUN_UPGRADE, HEALTH_UPGRADE, ITEM_IDS, LOCATION_IDS,
                   PLANET_ITEMS, PLANETS, REFILL, THIEF)
from .game import EXE_NAME, LEVEL_CHASE, LEVEL_FINAL, MARK_SIZE, Game, GameState, WrongGameVersion
from .memory import ProcessGone, ProcessMemory

ITEM_NAMES = {code: name for name, code in ITEM_IDS.items()}
POLL_SECONDS = 0.1


class XeodrifterCommands(ClientCommandProcessor):
    ctx: "XeodrifterContext"

    def _cmd_xeodrifter(self) -> None:
        """Show the game connection, your abilities and the planets you can land on."""
        have = self.ctx.inventory()
        self.output(self.ctx.status)
        self.output("Abilities: " + (", ".join(a for a in ABILITIES if have[a]) or "none yet"))
        self.output("Planets: " + ", ".join(PLANETS[n] for n, item in PLANET_ITEMS.items() if have[item]))
        self.output(f"Upgrades: {have[HEALTH_UPGRADE]} health, {have[GUN_UPGRADE]} gun")


class XeodrifterContext(CommonContext):
    game = GAME
    items_handling = 0b111
    command_processor = XeodrifterCommands

    def __init__(self, server_address: str | None, password: str | None):
        super().__init__(server_address, password)
        self.link: Game | None = None
        self.slot_data: dict = {}
        self.status = "Waiting for the Archipelago server."
        self.seed_mark = b""
        self.final_beaten = False
        self.told_to_beat_bosses = False

    async def server_auth(self, password_requested: bool = False) -> None:
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def reset_server_state(self) -> None:
        super().reset_server_state()
        self.slot_data = {}
        self.seed_mark = b""
        self.final_beaten = self.told_to_beat_bosses = False

    @property
    def final_key(self) -> str:
        return f"xeodrifter_final_{self.team}_{self.slot}"

    def on_package(self, cmd: str, args: dict) -> None:
        if cmd == "RoomInfo":
            self.seed_name = args.get("seed_name")
        elif cmd == "Connected":
            self.slot_data = args.get("slot_data") or {}
            source = f"{self.seed_name}|{self.team}|{self.slot}".encode()
            self.seed_mark = hashlib.sha256(source).digest()[:MARK_SIZE]
            self.set_notify(self.final_key)
        elif cmd in ("Retrieved", "SetReply") and self.stored_data.get(self.final_key):
            self.final_beaten = True

    def inventory(self) -> Counter:
        return Counter(ITEM_NAMES.get(item.item) for item in self.items_received)

    def say(self, status: str, level: int = logging.INFO) -> None:
        if status != self.status:
            self.status = status
            logger.log(level, status)

    # ---- one pass over the game ----

    async def tick(self) -> None:
        if not self.seed_mark or self.slot is None:
            self.say("Waiting for the Archipelago server.")
            return
        if self.link is None:
            memory = ProcessMemory.attach(EXE_NAME)
            if memory is None:
                self.say("Connected to the server. Start Xeodrifter whenever you're ready.")
                return
            link = Game(memory)
            try:
                link.install()
            except BaseException:
                memory.close()
                raise
            self.link = link

        have = self.inventory()
        self.link.set_planets(sum(1 << n - 1 for n, item in PLANET_ITEMS.items() if have[item]))

        state = self.link.state()
        if not state.in_use:
            self.say("Attached to Xeodrifter. Start a NEW MISSION in an empty file.")
            return
        if state.mark != self.seed_mark:
            if any(state.mark) or state.has_progress:
                self.say("This save file belongs to another game or seed, so it is being left alone. "
                         "Go back to the title screen and start a NEW MISSION in an empty file.", logging.WARNING)
                return
            self.link.claim(self.seed_mark)
            state = self.link.state()
        self.say("Playing. Your save file is linked to this seed.")

        await self.send_progress(state)
        self.link.set_inventory(state, sum(bit for name, bit in ABILITY_BITS.items() if have[name]),
                                have[GUN_UPGRADE], have[HEALTH_UPGRADE], have[REFILL])
        taken = {"boss": 0, "gun": 0, "health": 0}
        for check in CHECKS:
            if check is not THIEF and LOCATION_IDS[check.name] in self.checked_locations:
                taken[check.kind] |= 1 << check.index
        self.link.set_taken(state, taken["boss"], taken["gun"], taken["health"])

    async def send_progress(self, state: GameState) -> None:
        bits = {"boss": state.bosses, "gun": state.gun_checks, "health": state.health_checks}
        found = {LOCATION_IDS[c.name] for c in CHECKS if c is not THIEF and bits[c.kind] >> c.index & 1}
        if state.level in (LEVEL_CHASE, LEVEL_FINAL):  # beating the thief starts the final chase
            found.add(LOCATION_IDS[THIEF.name])
        self.locations_checked |= found
        await self.check_locations(found)

        if state.final_boss_beaten and not self.final_beaten:
            self.final_beaten = True
            await self.send_msgs([{"cmd": "Set", "key": self.final_key, "default": False, "want_reply": False,
                                   "operations": [{"operation": "replace", "value": True}]}])
        if self.final_beaten and not self.finished_game:
            bosses = {LOCATION_IDS[c.name] for c in CHECKS if c.kind == "boss"}
            left = bosses - self.checked_locations - found if self.slot_data.get("goal") else set()
            if not left:
                self.finished_game = True
                await self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
            elif not self.told_to_beat_bosses:
                self.told_to_beat_bosses = True
                logger.info(f"Final boss beaten! Your goal also needs the other bosses: {len(left)} left.")

    def detach(self) -> None:
        if self.link:
            self.link.memory.close()
            self.link = None

    async def watch_game(self) -> None:
        while not self.exit_event.is_set():
            try:
                await self.tick()
                delay = POLL_SECONDS if self.link else 1.0
            except ProcessGone:
                self.detach()
                self.say("Xeodrifter closed.")
                delay = 2.0
            except (WrongGameVersion, PermissionError, OSError) as error:
                self.detach()
                self.say(str(error), logging.ERROR)
                delay = 5.0
            except Exception:
                self.detach()
                logger.exception("Unexpected problem while talking to Xeodrifter; retrying.")
                delay = 5.0
            try:
                await asyncio.wait_for(self.exit_event.wait(), delay)
            except asyncio.TimeoutError:
                pass
        self.detach()

    def make_gui(self):
        ui = super().make_gui()
        ui.base_title = "Archipelago Xeodrifter Client"
        return ui


async def _run(args) -> None:
    ctx = XeodrifterContext(args.connect, args.password)
    ctx.auth = args.name
    ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
    if gui_enabled:
        ctx.run_gui()
    ctx.run_cli()
    watcher = asyncio.create_task(ctx.watch_game(), name="game watcher")
    await ctx.exit_event.wait()
    await watcher
    await ctx.shutdown()


def main(*argv: str) -> None:
    Utils.init_logging("XeodrifterClient", exception_logger="Client")
    parser = get_base_parser(description="Xeodrifter Client for Archipelago.")
    parser.add_argument("--name", default=None, help="Slot name to connect as.")
    parser.add_argument("url", nargs="?", help="Archipelago connection url")
    args = handle_url_arg(parser.parse_args(argv), parser=parser)

    import colorama
    colorama.just_fix_windows_console()
    asyncio.run(_run(args))
    colorama.deinit()
