from BaseClasses import Location

from .data import (
    BONUS_LEVELS,
    CHARACTER_UNLOCK_LEVELS,
    GAME_NAME,
    STORY_LEVELS,
    TOKEN_BY_CHARACTER,
    character_unlock_location_name,
    level_location_ids,
    minikit_location_name,
    peril_location_name,
    token_location_name,
    true_believer_location_name,
)


class LMSHLocation(Location):
    game = GAME_NAME


LOCATION_GROUPS: dict[str, set[str]] = {
    **{level.name: set(level_location_ids(level, bonus))
       | {character_unlock_location_name(character) for character, place in CHARACTER_UNLOCK_LEVELS.items()
          if place == (level, bonus)}
       for levels, bonus in ((STORY_LEVELS, False), (BONUS_LEVELS, True)) for level in levels},
    "Character Unlocks": {character_unlock_location_name(character) for character in CHARACTER_UNLOCK_LEVELS},
    "Character Tokens": {token_location_name(character) for character in TOKEN_BY_CHARACTER},
    "Minikits": {minikit_location_name(level, number) for level in STORY_LEVELS
                 for number in range(1, level.minikits + 1)},
    "True Believer": {true_believer_location_name(level) for level in STORY_LEVELS + BONUS_LEVELS},
    "Stan Lee in Peril": {peril_location_name(level) for level in STORY_LEVELS + BONUS_LEVELS},
    "Bonus Levels": {name for level in BONUS_LEVELS for name in level_location_ids(level, True)},
}
