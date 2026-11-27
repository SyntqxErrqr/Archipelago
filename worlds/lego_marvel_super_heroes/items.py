from __future__ import annotations

from BaseClasses import Item

from .data import (
    ABILITIES,
    BONUS_LEVELS,
    CHARACTERS,
    FIRST_LEVEL,
    GAME_NAME,
    RED_BRICK_LABELS,
    STORY_LEVELS,
    level_unlock_name,
    red_brick_item_name,
)


class LMSHItem(Item):
    game = GAME_NAME


USEFUL_RED_BRICKS = frozenset({
    "CHEAT_SCOREX2", "CHEAT_SCOREX4", "CHEAT_SCOREX6", "CHEAT_SCOREX8", "CHEAT_SCOREX10", "CHEAT_STUD_MAGNET",
    "CHEAT_MINIKIT_DETECTOR", "CHEAT_PERIL_DETECTOR", "CHEAT_FASTBUILD", "CHEAT_REGENERATE_HEARTS",
})

ITEM_GROUPS: dict[str, set[str]] = {
    "Story Levels": {level_unlock_name(level) for level in STORY_LEVELS if level is not FIRST_LEVEL},
    "Bonus Levels": {level_unlock_name(level) for level in BONUS_LEVELS},
    "Characters": {character.name for character in CHARACTERS},
    "Big Figures": {character.name for character in CHARACTERS if character.bigfig},
    "Red Bricks": {red_brick_item_name(label) for label in RED_BRICK_LABELS},
    **{f"{ability} Characters": {character.name for character in CHARACTERS if ability in character.abilities}
       for ability in ABILITIES},
}
