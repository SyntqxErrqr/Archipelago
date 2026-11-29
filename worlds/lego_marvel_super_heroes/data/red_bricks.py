"""
Red Brick cheats, read from the running game's cheat table ([exe+0x10F9FB0]+0, 0x18-byte entries) on 2026-11-29.
The order is the game's: a cheat's position is its bit in the "bought" bitfield (client/memory_map.py
RED_BRICKS_BOUGHT). Hand-written; text.csv also has labels the game doesn't use (Fast Dig, Stan Lee Detector, ...).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RedBrick:
    bit: int
    label: str
    """The cheat's text label in stuff/text/text.csv."""
    name: str
    price: int
    """Studs it costs in the pause screen's Extras once it is for sale."""
    bonus_level: int | None
    """Number of the bonus level whose Red Brick puts it on sale, or None for cheats on sale from the start."""


RED_BRICK_TABLE: tuple[RedBrick, ...] = (
    RedBrick(0, "CHEAT_SCOREX2", "Studs x2", 1_000_000, None),
    RedBrick(1, "CHEAT_SCOREX4", "Studs x4", 2_000_000, 5),
    RedBrick(2, "CHEAT_SCOREX6", "Studs x6", 3_000_000, 2),
    RedBrick(3, "CHEAT_SCOREX8", "Studs x8", 4_000_000, 7),
    RedBrick(4, "CHEAT_SCOREX10", "Studs x10", 5_000_000, 10),
    RedBrick(5, "CHEAT_DISGUISES", "Disguises", 300_000, None),
    RedBrick(6, "CHEAT_GOLDBRICK_DETECTOR", "Gold Brick Detector", 200_000, 9),
    RedBrick(7, "CHEAT_MINIKIT_DETECTOR", "Minikit Detector", 200_000, 4),
    RedBrick(8, "CHEAT_MINIMIZE_CHARACTERS", "Mini Characters", 100_000, 8),
    RedBrick(9, "CHEAT_COLLECTGHOSTSTUDS", "Collect Ghost Studs", 100_000, 1),
    RedBrick(10, "CHEAT_FASTBUILD", "Fast Build", 100_000, 11),
    RedBrick(11, "CHEAT_STUD_MAGNET", "Attract Studs", 600_000, 6),
    RedBrick(12, "CHEAT_CHARTOKEN_DETECTOR", "Character Token Detector", 800_000, 3),
    RedBrick(13, "CHEAT_CHRISTMAS", "Festive Hats", 100_000, None),
    RedBrick(14, "CHEAT_EXTRAHEARTS", "Extra Hearts", 100_000, None),
)

RED_BRICKS: dict[str, str] = {red_brick.label: red_brick.name for red_brick in RED_BRICK_TABLE}
