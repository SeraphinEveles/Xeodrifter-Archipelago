"""Everything the client knows about XeodrifterSteam.exe (build of 20 Feb 2015).

Addresses are written for the exe's preferred base (0x400000) and rebased at run time.

The game keeps one 0x400 byte block for the save in play:
    +0x000  bit 0 file in use, bits 1-6 the six abilities
    +0x002  max health, +0x003 gun upgrades owned, +0x004 current health
    +0x198  boss rewards taken, +0x19C gun pickups taken, +0x1A0 health pickups taken
"Taken" and "owned" are separate, so a check never has to hand out its normal item. The patches below only stop
the game from granting the vanilla item, relabel the pickup message, and let the star chart refuse locked planets.
Nothing on disk is changed.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass

EXE_NAME = "XeodrifterSteam.exe"
PREFERRED_BASE = 0x400000

SAVE = 0x4AC070
LEVEL = 0xA2D45C          # index in the game's level table
LEVEL_CHASE, LEVEL_FINAL = 25, 26

OFF_FLAGS, OFF_MAX_HEALTH, OFF_GUNS, OFF_HEALTH = 0x0, 0x2, 0x3, 0x4
OFF_BOSSES, OFF_GUN_CHECKS, OFF_HEALTH_CHECKS = 0x198, 0x19C, 0x1A0
OFF_MARK = 0x300          # unused by the game, zeroed when a new file starts: 16 byte seed mark, u32 refills used
MARK_SIZE = 16

ABILITY_MASK = 0x7E
BASE_HEALTH = 3
MAX_UPGRADES = 12
FINAL_BIT = 6

PAGE_SIZE = 0x1000
PAGE_MAGIC = b"XEODRIFTER-AP-1\0"
PAGE_PLANETS, PAGE_TEXT, PAGE_CAVE = 0x10, 0x20, 0x40
PICKUP_TEXT = b"AP CHECK\0"

DOCK = 0x40DB7F           # cmp [esi+5C44], -1 / jne DOCK_OK : is the ship over a planet?
DOCK_REFUSE, DOCK_OK = 0x40DB88, 0x40DB8F
DOCK_BYTES = bytes.fromhex("83BE445C0000FF7507")


class WrongGameVersion(Exception):
    pass


@dataclass(frozen=True)
class Patch:
    address: int
    original: bytes
    replacement: bytes
    operand: int = -1       # offset of an absolute address inside `original` that Windows rebases
    page_operand: int = -1  # offset of an address in `replacement` that must point at the pickup text


def _nop(address: int, original: str, operand: int = -1) -> Patch:
    raw = bytes.fromhex(original)
    return Patch(address, raw, b"\x90" * len(raw), operand)


def _text(address: int, pointer: int) -> Patch:
    return Patch(address, b"\xBB" + struct.pack("<I", pointer), b"\xBB\0\0\0\0", 1, 1)


PATCHES: tuple[Patch, ...] = (
    # boss rewards no longer switch the ability on
    _nop(0x474FD0, "800D70C04A0002", 2), _nop(0x474FF3, "800D70C04A0004", 2), _nop(0x475015, "800D70C04A0008", 2),
    _nop(0x47503B, "800D70C04A0010", 2), _nop(0x475061, "800D70C04A0020", 2), _nop(0x475087, "800D70C04A0040", 2),
    # health and gun totals are no longer recounted from the pickups taken
    _nop(0x46B705, "A273C04A00", 1), _nop(0x46B9FA, "A272C04A00", 1),
    # no forced menu tutorial after gun and Solar Flare pickups
    _nop(0x46B4AE, "C645ED01"), _nop(0x46B4F5, "C645EE01"),
    # pickup message text
    _text(0x4672F5, 0x49265C), _text(0x467301, 0x4926AC), _text(0x46730D, 0x4926FC), _text(0x467319, 0x492700),
    _text(0x467325, 0x492708), _text(0x467331, 0x492714), _text(0x46733F, 0x49271C), _text(0x46734D, 0x492728),
    # and no ability icon under it
    _nop(0x467377, "BE009AA300", 1), _nop(0x467383, "BE489AA300", 1), _nop(0x46738F, "BE909AA300", 1),
    _nop(0x46739B, "BED89AA300", 1), _nop(0x4673AD, "BE209BA300", 1), _nop(0x4673BC, "BE689BA300", 1),
)


@dataclass
class GameState:
    flags: int
    max_health: int
    guns: int
    health: int
    bosses: int
    gun_checks: int
    health_checks: int
    mark: bytes
    refills: int
    level: int

    @property
    def in_use(self) -> bool:
        return bool(self.flags & 1)

    @property
    def has_progress(self) -> bool:
        return bool(self.flags & ABILITY_MASK or self.bosses or self.gun_checks or self.health_checks)

    @property
    def final_boss_beaten(self) -> bool:
        return self.level == LEVEL_FINAL and bool(self.bosses >> FINAL_BIT & 1)


class Game:
    """Xeodrifter seen through a memory object that offers base, read, write, write_code and allocate."""

    def __init__(self, memory):
        self.memory = memory
        self.page = 0

    def at(self, address: int) -> int:
        return address - PREFERRED_BASE + self.memory.base

    def _rebased(self, raw: bytes, operand: int) -> bytes:
        if operand < 0:
            return raw
        value, = struct.unpack_from("<I", raw, operand)
        return raw[:operand] + struct.pack("<I", self.at(value)) + raw[operand + 4:]

    @staticmethod
    def _jump(source: int, target: int, opcode: bytes = b"\xE9") -> bytes:
        return opcode + struct.pack("<i", target - (source + len(opcode) + 4))

    def _cave(self, page: int) -> bytes:
        start = page + PAGE_CAVE
        code = bytes.fromhex("8B86445C0000")                    # mov eax, [esi+5C44]   planet under the ship, or -1
        code += bytes.fromhex("83F8FF")                         # cmp eax, -1
        code += self._jump(start + len(code), self.at(DOCK_REFUSE), b"\x0F\x84")     # je refuse
        code += b"\x0F\xA3\x05" + struct.pack("<I", page + PAGE_PLANETS)              # bt [planets], eax
        code += self._jump(start + len(code), self.at(DOCK_REFUSE), b"\x0F\x83")     # jnc refuse
        code += self._jump(start + len(code), self.at(DOCK_OK))                       # jmp ok
        return code

    def install(self) -> None:
        """Apply the patches, or pick up the ones an earlier client run left in this game process."""
        head = self.memory.read(self.at(DOCK), len(DOCK_BYTES))
        if head[:1] == b"\xE9":
            page = self.at(DOCK) + 5 + struct.unpack_from("<i", head, 1)[0] - PAGE_CAVE
            if self.memory.read(page & 0xFFFFFFFF, len(PAGE_MAGIC)) != PAGE_MAGIC:
                raise WrongGameVersion("Another tool has already modified this copy of Xeodrifter. "
                                       "Restart the game and try again.")
            page &= 0xFFFFFFFF
        elif head == DOCK_BYTES:
            page = 0
        else:
            raise WrongGameVersion("This is not the Steam build of Xeodrifter that the client supports.")

        # check every site before touching any of them
        todo = []
        for patch in PATCHES:
            now = self.memory.read(self.at(patch.address), len(patch.original))
            if now == self._rebased(patch.original, patch.operand):
                todo.append(patch)
            elif not page:
                raise WrongGameVersion(f"Unexpected game code at {patch.address:#x}. The client only supports the "
                                       "current Steam build of Xeodrifter.")
        if not page:
            page = self.memory.allocate(PAGE_SIZE)
            content = bytearray(PAGE_CAVE)
            content[:len(PAGE_MAGIC)] = PAGE_MAGIC
            content[PAGE_TEXT:PAGE_TEXT + len(PICKUP_TEXT)] = PICKUP_TEXT
            self.memory.write(page, bytes(content) + self._cave(page))
        for patch in todo:
            data = patch.replacement
            if patch.page_operand >= 0:
                o = patch.page_operand
                data = data[:o] + struct.pack("<I", page + PAGE_TEXT) + data[o + 4:]
            self.memory.write_code(self.at(patch.address), data)
        if head == DOCK_BYTES:
            jump = self._jump(self.at(DOCK), page + PAGE_CAVE)
            self.memory.write_code(self.at(DOCK), jump + b"\x90" * (len(DOCK_BYTES) - len(jump)))
        self.page = page

    def state(self) -> GameState:
        raw = self.memory.read(self.at(SAVE), OFF_MARK + MARK_SIZE + 4)
        level, = struct.unpack("<I", self.memory.read(self.at(LEVEL), 4))
        bosses, guns, health = struct.unpack_from("<3I", raw, OFF_BOSSES)
        return GameState(raw[OFF_FLAGS], raw[OFF_MAX_HEALTH], raw[OFF_GUNS], raw[OFF_HEALTH], bosses, guns, health,
                         raw[OFF_MARK:OFF_MARK + MARK_SIZE], struct.unpack_from("<I", raw, OFF_MARK + MARK_SIZE)[0],
                         level)

    def _put(self, offset: int, data: bytes) -> None:
        self.memory.write(self.at(SAVE + offset), data)

    def claim(self, mark: bytes) -> None:
        """Tie the save in play to a seed."""
        self._put(OFF_MARK, mark + b"\0\0\0\0")

    def set_planets(self, mask: int) -> None:
        self.memory.write(self.page + PAGE_PLANETS, struct.pack("<I", mask))

    def set_taken(self, state: GameState, bosses: int, guns: int, health: int) -> None:
        """Mark checks as taken that the server already has, so they stay gone after reloading an older save."""
        for offset, have, want in ((OFF_BOSSES, state.bosses, bosses), (OFF_GUN_CHECKS, state.gun_checks, guns),
                                   (OFF_HEALTH_CHECKS, state.health_checks, health)):
            if want & ~have:
                self._put(offset, struct.pack("<I", have | want))

    def set_inventory(self, state: GameState, abilities: int, guns: int, health: int, refills: int) -> None:
        flags = state.flags & ~ABILITY_MASK & 0xFF | abilities & ABILITY_MASK
        if flags != state.flags:
            self._put(OFF_FLAGS, bytes([flags]))
        guns = min(guns, MAX_UPGRADES)
        if guns != state.guns:
            self._put(OFF_GUNS, bytes([guns]))
        top = BASE_HEALTH + min(health, MAX_UPGRADES)
        now = state.health
        if top != state.max_health:
            self._put(OFF_MAX_HEALTH, bytes([top]))
            if now:
                now = max(1, min(top, now + max(0, top - state.max_health)))
        if refills > state.refills and now:
            now = top
            self._put(OFF_MARK + MARK_SIZE, struct.pack("<I", refills))
        if now != state.health and state.health:  # never touch health while the player is dying
            self._put(OFF_HEALTH, bytes([now]))
