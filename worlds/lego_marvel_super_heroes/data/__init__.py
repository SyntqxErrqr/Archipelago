"""Names, ids and lookup tables shared by the world and the client."""
from __future__ import annotations

from .characters import CHARACTERS, Character
from .levels import BONUS_LEVELS, STORY_LEVELS, Level
from .red_bricks import RED_BRICKS

GAME_NAME = "LEGO Marvel Super Heroes"

FIRST_LEVEL = STORY_LEVELS[0]
"""A new game plays Sand Central Station straight away, so it is always open."""
FINAL_LEVEL = STORY_LEVELS[-1]
MINIKITS_PER_LEVEL = 10

STUDS = "Studs"
STUDS_PER_ITEM = 25_000
VICTORY = "Victory"

# Abilities a character can bring to free play, as the world names them (see data/levels.py).
ABILITIES: tuple[str, ...] = tuple(sorted({ability for character in CHARACTERS for ability in character.abilities}
                                          | {ability for level in STORY_LEVELS + BONUS_LEVELS
                                             for ability in level.freeplay_abilities}))


def level_unlock_name(level: Level) -> str:
    return f"{level.name} Unlock"


def red_brick_item_name(label: str) -> str:
    return f"{RED_BRICKS[label]} (Red Brick)"


def complete_location_name(level: Level) -> str:
    return f"{level.name}: Complete"


def true_believer_location_name(level: Level) -> str:
    return f"{level.name}: True Believer"


def peril_location_name(level: Level) -> str:
    return f"{level.name}: Stan Lee in Peril"


def minikit_location_name(level: Level, number: int) -> str:
    return f"{level.name}: Minikit {number}"


def red_brick_location_name(level: Level) -> str:
    return f"{level.name}: Red Brick"


# ---- ids ----
# Items
ITEM_ID_STORY_LEVEL_BASE = 1_000  # + story level number (2-15; Sand Central Station has no item)
ITEM_ID_BONUS_LEVEL_BASE = 1_100  # + bonus level number
ITEM_ID_CHARACTER_BASE = 2_000  # + collection index
ITEM_ID_RED_BRICK_BASE = 3_000  # + position in RED_BRICK_LABELS
ITEM_ID_STUDS = 4_000

# Locations: base + level number * 100 + offset
LOCATION_ID_STORY_BASE = 10_000
LOCATION_ID_BONUS_BASE = 20_000
OFFSET_COMPLETE = 0
OFFSET_TRUE_BELIEVER = 1
OFFSET_PERIL = 2
OFFSET_RED_BRICK = 3
OFFSET_MINIKIT = 10  # + minikit number (1-10)

RED_BRICK_LABELS: tuple[str, ...] = tuple(RED_BRICKS)

CHARACTER_BY_NAME: dict[str, Character] = {character.name: character for character in CHARACTERS}
CHARACTER_BY_INDEX: dict[int, Character] = {character.collection_index: character for character in CHARACTERS}
BASE_GAME_CHARACTERS: tuple[Character, ...] = tuple(character for character in CHARACTERS if not character.dlc)
DLC_CHARACTERS: tuple[Character, ...] = tuple(character for character in CHARACTERS if character.dlc)


def level_location_ids(level: Level, bonus: bool) -> dict[str, int]:
    base = (LOCATION_ID_BONUS_BASE if bonus else LOCATION_ID_STORY_BASE) + level.number * 100
    ids = {
        complete_location_name(level): base + OFFSET_COMPLETE,
        true_believer_location_name(level): base + OFFSET_TRUE_BELIEVER,
        peril_location_name(level): base + OFFSET_PERIL,
    }
    if bonus and level.red_brick:
        ids[red_brick_location_name(level)] = base + OFFSET_RED_BRICK
    for number in range(1, level.minikits + 1):
        ids[minikit_location_name(level, number)] = base + OFFSET_MINIKIT + number
    return ids


ITEM_NAME_TO_ID: dict[str, int] = {
    **{level_unlock_name(level): ITEM_ID_STORY_LEVEL_BASE + level.number
       for level in STORY_LEVELS if level is not FIRST_LEVEL},
    **{level_unlock_name(level): ITEM_ID_BONUS_LEVEL_BASE + level.number for level in BONUS_LEVELS},
    **{character.name: ITEM_ID_CHARACTER_BASE + character.collection_index for character in CHARACTERS},
    **{red_brick_item_name(label): ITEM_ID_RED_BRICK_BASE + i for i, label in enumerate(RED_BRICK_LABELS)},
    STUDS: ITEM_ID_STUDS,
}

LOCATION_NAME_TO_ID: dict[str, int] = {
    **{name: id_ for level in STORY_LEVELS for name, id_ in level_location_ids(level, False).items()},
    **{name: id_ for level in BONUS_LEVELS for name, id_ in level_location_ids(level, True).items()},
}

__all__ = [
    "ABILITIES", "BASE_GAME_CHARACTERS", "BONUS_LEVELS", "CHARACTERS", "CHARACTER_BY_INDEX", "CHARACTER_BY_NAME",
    "Character", "DLC_CHARACTERS", "FINAL_LEVEL", "FIRST_LEVEL", "GAME_NAME", "ITEM_ID_BONUS_LEVEL_BASE",
    "ITEM_ID_CHARACTER_BASE", "ITEM_ID_RED_BRICK_BASE", "ITEM_ID_STORY_LEVEL_BASE", "ITEM_ID_STUDS",
    "ITEM_NAME_TO_ID", "LOCATION_ID_BONUS_BASE", "LOCATION_ID_STORY_BASE", "LOCATION_NAME_TO_ID", "Level",
    "MINIKITS_PER_LEVEL", "OFFSET_COMPLETE", "OFFSET_MINIKIT", "OFFSET_PERIL", "OFFSET_RED_BRICK",
    "OFFSET_TRUE_BELIEVER", "RED_BRICKS", "RED_BRICK_LABELS", "STORY_LEVELS", "STUDS", "STUDS_PER_ITEM", "VICTORY",
    "complete_location_name", "level_location_ids", "level_unlock_name", "minikit_location_name",
    "peril_location_name", "red_brick_item_name", "red_brick_location_name", "true_believer_location_name",
]
