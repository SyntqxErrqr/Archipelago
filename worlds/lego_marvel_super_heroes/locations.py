from BaseClasses import Location

from .data import (
    BONUS_LEVELS,
    GAME_NAME,
    STORY_LEVELS,
    level_location_ids,
    minikit_location_name,
    peril_location_name,
    true_believer_location_name,
)


class LMSHLocation(Location):
    game = GAME_NAME


LOCATION_GROUPS: dict[str, set[str]] = {
    **{level.name: set(level_location_ids(level, False)) for level in STORY_LEVELS},
    **{level.name: set(level_location_ids(level, True)) for level in BONUS_LEVELS},
    "Minikits": {minikit_location_name(level, number) for level in STORY_LEVELS
                 for number in range(1, level.minikits + 1)},
    "True Believer": {true_believer_location_name(level) for level in STORY_LEVELS + BONUS_LEVELS},
    "Stan Lee in Peril": {peril_location_name(level) for level in STORY_LEVELS + BONUS_LEVELS},
    "Bonus Levels": {name for level in BONUS_LEVELS for name in level_location_ids(level, True)},
}
