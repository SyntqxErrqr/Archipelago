"""Reading and writing the running game's memory."""
from __future__ import annotations

import logging
import os
import struct

import pymem
import pymem.exception
import pymem.process

from . import memory_map as mm

logger = logging.getLogger("LMSHClient")


class GameNotRunning(Exception):
    pass


class UnsupportedGameVersion(Exception):
    pass


class Game:
    """One attached LEGOMARVEL.exe process."""

    def __init__(self) -> None:
        try:
            self.pm = pymem.Pymem(mm.EXE_NAME)
        except pymem.exception.ProcessNotFound as e:
            raise GameNotRunning(f"{mm.EXE_NAME} is not running") from e
        module = pymem.process.module_from_name(self.pm.process_handle, mm.EXE_NAME)
        if module is None:
            self.close()
            raise GameNotRunning(f"{mm.EXE_NAME} has no main module yet")
        self.base: int = module.lpBaseOfDll
        exe_path = module.filename
        size = os.path.getsize(exe_path) if exe_path and os.path.exists(exe_path) else None
        if size is not None and size != mm.EXE_SIZE:
            self.close()
            raise UnsupportedGameVersion(f"{exe_path} is {size} bytes; only the current Steam build "
                                         f"({mm.EXE_SIZE} bytes) is supported")

    def close(self) -> None:
        try:
            self.pm.close_process()
        except Exception:  # noqa: BLE001 - closing a dead handle
            pass

    @property
    def alive(self) -> bool:
        try:
            self.pm.read_uint(self.base)
            return True
        except Exception:  # noqa: BLE001 - any read failure means the game is gone
            return False

    # ---- game data ----

    def game_data(self) -> int | None:
        """Address of the live game data, or None if no save is loaded."""
        address = self.pm.read_uint(self.base + mm.GAME_DATA)
        if not address:
            return None
        bits = self.pm.read_uchar(address + mm.CHAR_UNLOCK_BITS + mm.ALWAYS_UNLOCKED_ID // 8)
        return address if bits >> (mm.ALWAYS_UNLOCKED_ID % 8) & 1 else None

    def add_studs(self, data: int, amount: int) -> None:
        wallet = self.pm.read_ulonglong(data + mm.WALLET)
        self.pm.write_ulonglong(data + mm.WALLET, wallet + amount)

    def wallet(self, data: int) -> int:
        return self.pm.read_ulonglong(data + mm.WALLET)

    def character_unlocks(self, data: int, max_id: int) -> tuple[bytearray, bytearray]:
        """The unlock bitfield and byte array, covering ids 0..max_id."""
        bits = bytearray(self.pm.read_bytes(data + mm.CHAR_UNLOCK_BITS, max_id // 8 + 1))
        flags = bytearray(self.pm.read_bytes(data + mm.CHAR_UNLOCK_BYTES, max_id + 1))
        return bits, flags

    def write_character_unlocks(self, data: int, bits: bytearray, flags: bytearray) -> None:
        self.pm.write_bytes(data + mm.CHAR_UNLOCK_BITS, bytes(bits), len(bits))
        self.pm.write_bytes(data + mm.CHAR_UNLOCK_BYTES, bytes(flags), len(flags))

    def red_bricks_bought(self, data: int) -> int:
        """Bitfield of bought Red Brick cheats (bit = data/red_bricks.py RedBrick.bit)."""
        return self.pm.read_uint(data + mm.RED_BRICKS_BOUGHT)

    def write_red_bricks_bought(self, data: int, bits: int) -> None:
        self.pm.write_uint(data + mm.RED_BRICKS_BOUGHT, bits)

    def area_records(self, data: int, max_area_id: int) -> list[bytes]:
        """Area records for areas.txt indices 1..max_area_id; entry i is the record of area i (entry 0 is empty)."""
        raw = self.pm.read_bytes(data + mm.AREA_RECORDS, mm.AREA_RECORD_SIZE * max_area_id)
        size = mm.AREA_RECORD_SIZE
        return [b""] + [raw[i * size:(i + 1) * size] for i in range(max_area_id)]

    # ---- other ----

    @property
    def level_studs(self) -> int:
        return self.pm.read_ulonglong(self.base + mm.LEVEL_STUDS)

    def player_position(self) -> tuple[float, float, float] | None:
        """Player one's position, or None in menus, loading screens and cutscenes (all zeros there)."""
        player = self.pm.read_uint(self.base + mm.PLAYER_1)
        if not player:
            return None
        position = struct.unpack("<3f", self.pm.read_bytes(player + mm.PLAYER_POSITION, 12))
        return None if position == (0.0, 0.0, 0.0) else position


def set_unlocked(bits: bytearray, flags: bytearray, game_id: int, unlocked: bool, owned_only: bool = False) -> None:
    """
    Set one character's flags in copies of the two unlock arrays. owned_only leaves the "available" bit to the game:
    for token characters it records whether their token was collected, and "owned" alone makes them playable.
    """
    flags[game_id] = 1 if unlocked else 0
    if owned_only:
        return
    byte, mask = game_id // 8, 1 << (game_id % 8)
    if unlocked:
        bits[byte] |= mask
    else:
        bits[byte] &= ~mask & 0xFF
