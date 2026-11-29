"""Names, ids and lookup tables shared by the world and the client."""
from __future__ import annotations

import re

from .characters import CHARACTERS, Character
from .levels import BONUS_LEVELS, STORY_LEVELS, Level
from .red_bricks import RED_BRICK_TABLE, RED_BRICKS, RedBrick
from .tokens import TOKENS, Token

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
ITEM_ID_RED_BRICK_BASE = 3_000  # + the cheat's bit (data/red_bricks.py)
ITEM_ID_STUDS = 4_000

# Locations: base + level number * 100 + offset
LOCATION_ID_STORY_BASE = 10_000
LOCATION_ID_BONUS_BASE = 20_000
LOCATION_ID_CHARACTER_UNLOCK_BASE = 30_000  # + collection index; also Character Tokens (never the same character)
OFFSET_COMPLETE = 0
OFFSET_TRUE_BELIEVER = 1
OFFSET_PERIL = 2
OFFSET_RED_BRICK = 3
OFFSET_MINIKIT = 10  # + minikit number (1-10)

RED_BRICK_BY_LABEL: dict[str, RedBrick] = {red_brick.label: red_brick for red_brick in RED_BRICK_TABLE}
BONUS_LEVEL_RED_BRICKS: tuple[str, ...] = tuple(red_brick.label for red_brick in RED_BRICK_TABLE
                                                if red_brick.bonus_level is not None)
"""The 11 cheats found as Red Bricks, one per bonus level; these are the Red Brick items. The other four (Studs x2,
Disguises, Festive Hats, Extra Hearts) are on sale from the start and stay as they are."""
RED_BRICK_LABELS = BONUS_LEVEL_RED_BRICKS

CHARACTER_BY_NAME: dict[str, Character] = {character.name: character for character in CHARACTERS}
CHARACTER_BY_INDEX: dict[int, Character] = {character.collection_index: character for character in CHARACTERS}
BASE_GAME_CHARACTERS: tuple[Character, ...] = tuple(character for character in CHARACTERS if not character.dlc)
DLC_CHARACTERS: tuple[Character, ...] = tuple(character for character in CHARACTERS if character.dlc)


def character_unlock_location_name(character: Character) -> str:
    return f"Unlock {character.name}"


def token_location_name(character: Character) -> str:
    return f"{character.name} Character Token"


TOKEN_BY_CHARACTER: dict[Character, Token] = {CHARACTER_BY_INDEX[token.collection_index]: token for token in TOKENS}
"""Characters whose base-game unlock is a Character Token found in the hub (data/tokens.py)."""


def _level_for_area_name(area: str) -> tuple[Level, bool] | None:
    """The level a collection.txt area name ("4TheRaft", "13INTStarkTowerArea") refers to."""
    match = re.match(r"(\d+)(INT)?", area)
    if not match:
        return None  # Bonus_Marvel and the like
    number = int(match.group(1))
    if match.group(2):
        return next(((level, True) for level in BONUS_LEVELS if level.area.upper().startswith(f"LEVEL_{number}")
                     and level.area[6 + len(str(number))].isalpha()), None)
    return (STORY_LEVELS[number - 1], False) if 1 <= number <= len(STORY_LEVELS) else None


STORY_EVENT_UNLOCK_LEVELS: dict[str, int] = {
    # From the hub script levels/manhattan/ai/level.sf, which adds these to the collection once the story is past
    # the given level (and that level's follow-up hub cutscene has played). Stan Lee (every Stan Lee in Peril) and
    # Deadpool (every Red Brick) are left out.
    "captainamerica": 1,
    "mrfantastic": 1,
    "blackwidow": 2,
    "hawkeye": 2,
    "jeangrey": 7,
    "cyclops": 7,
    "InvisibleWoman": 8,
}


def character_unlock_level(character: Character) -> tuple[Level, bool] | None:
    """
    The level whose completion unlocks the character in the base game (story characters join, the others become
    buyable), or None for characters unlocked by tokens, Bonus_Marvel, every Stan Lee or every Red Brick.
    """
    if character.internal_name in STORY_EVENT_UNLOCK_LEVELS:
        return STORY_LEVELS[STORY_EVENT_UNLOCK_LEVELS[character.internal_name] - 1], False
    kind, _, area = character.vanilla_unlock.partition(" ")
    if kind not in ("story", "complete"):
        return None
    return _level_for_area_name(area)


CHARACTER_UNLOCK_LEVELS: dict[Character, tuple[Level, bool]] = {
    character: level for character in CHARACTERS if (level := character_unlock_level(character)) is not None
}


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
    **{red_brick_item_name(label): ITEM_ID_RED_BRICK_BASE + RED_BRICK_BY_LABEL[label].bit
       for label in RED_BRICK_LABELS},
    STUDS: ITEM_ID_STUDS,
}

LOCATION_NAME_TO_ID: dict[str, int] = {
    **{name: id_ for level in STORY_LEVELS for name, id_ in level_location_ids(level, False).items()},
    **{name: id_ for level in BONUS_LEVELS for name, id_ in level_location_ids(level, True).items()},
    **{character_unlock_location_name(character): LOCATION_ID_CHARACTER_UNLOCK_BASE + character.collection_index
       for character in CHARACTER_UNLOCK_LEVELS},
    **{token_location_name(character): LOCATION_ID_CHARACTER_UNLOCK_BASE + character.collection_index
       for character in TOKEN_BY_CHARACTER},
}

__all__ = [
    "ABILITIES", "BASE_GAME_CHARACTERS", "BONUS_LEVELS", "CHARACTERS", "CHARACTER_BY_INDEX", "CHARACTER_BY_NAME",
    "CHARACTER_UNLOCK_LEVELS", "LOCATION_ID_CHARACTER_UNLOCK_BASE", "character_unlock_level",
    "character_unlock_location_name",
    "Character", "DLC_CHARACTERS", "FINAL_LEVEL", "FIRST_LEVEL", "GAME_NAME", "ITEM_ID_BONUS_LEVEL_BASE",
    "ITEM_ID_CHARACTER_BASE", "ITEM_ID_RED_BRICK_BASE", "ITEM_ID_STORY_LEVEL_BASE", "ITEM_ID_STUDS",
    "ITEM_NAME_TO_ID", "LOCATION_ID_BONUS_BASE", "LOCATION_ID_STORY_BASE", "LOCATION_NAME_TO_ID", "Level",
    "MINIKITS_PER_LEVEL", "OFFSET_COMPLETE", "OFFSET_MINIKIT", "OFFSET_PERIL", "OFFSET_RED_BRICK",
    "OFFSET_TRUE_BELIEVER", "BONUS_LEVEL_RED_BRICKS", "RED_BRICKS", "RED_BRICK_BY_LABEL", "RED_BRICK_LABELS",
    "RED_BRICK_TABLE", "RedBrick", "STORY_LEVELS", "STUDS", "STUDS_PER_ITEM", "TOKENS", "TOKEN_BY_CHARACTER", "Token",
    "VICTORY", "token_location_name",
    "complete_location_name", "level_location_ids", "level_unlock_name", "minikit_location_name",
    "peril_location_name", "red_brick_item_name", "red_brick_location_name", "true_believer_location_name",
]
