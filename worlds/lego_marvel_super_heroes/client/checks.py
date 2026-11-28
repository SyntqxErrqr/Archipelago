"""Which locations the game's area records say are done. No game access here, so it can be tested on its own."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ..data import (
    BONUS_LEVELS,
    CHARACTER_UNLOCK_LEVELS,
    FINAL_LEVEL,
    LOCATION_ID_BONUS_BASE,
    LOCATION_ID_CHARACTER_UNLOCK_BASE,
    LOCATION_ID_STORY_BASE,
    OFFSET_COMPLETE,
    OFFSET_MINIKIT,
    OFFSET_PERIL,
    OFFSET_TRUE_BELIEVER,
    STORY_LEVELS,
    Level,
)
from . import memory_map as mm

MAX_AREA_ID = max(level.area_id for level in STORY_LEVELS + BONUS_LEVELS)


def levels_in_play(slot_data: Mapping[str, Any]) -> list[tuple[Level, bool]]:
    return [*((level, False) for level in STORY_LEVELS),
            *((level, True) for level in (BONUS_LEVELS if slot_data.get("bonus_levels") else ()))]


def is_complete(record: bytes) -> bool:
    return record[mm.RECORD_STORY_COMPLETE] != 0


def completed_locations(records: Sequence[bytes], slot_data: Mapping[str, Any]) -> set[int]:
    """Location ids the records show as done. The server ignores ids that aren't in the seed."""
    done: set[int] = set()
    complete_levels: set[tuple[Level, bool]] = set()
    for level, bonus in levels_in_play(slot_data):
        record = records[level.area_id]
        base = (LOCATION_ID_BONUS_BASE if bonus else LOCATION_ID_STORY_BASE) + level.number * 100
        flags = record[mm.RECORD_FLAGS]
        if is_complete(record):
            done.add(base + OFFSET_COMPLETE)
            complete_levels.add((level, bonus))
        if flags & mm.FLAG_TRUE_BELIEVER:
            done.add(base + OFFSET_TRUE_BELIEVER)
        if flags & mm.FLAG_STAN_LEE:
            done.add(base + OFFSET_PERIL)
        if not bonus and slot_data.get("minikit_checks"):
            for number in range(1, min(flags & mm.FLAG_MINIKIT_COUNT, level.minikits) + 1):
                done.add(base + OFFSET_MINIKIT + number)
    for character, place in CHARACTER_UNLOCK_LEVELS.items():
        if place in complete_levels:
            done.add(LOCATION_ID_CHARACTER_UNLOCK_BASE + character.collection_index)
    return done


def goal_reached(records: Sequence[bytes], slot_data: Mapping[str, Any]) -> bool:
    """The final level is complete and at least story_levels_for_goal story levels are."""
    if not is_complete(records[FINAL_LEVEL.area_id]):
        return False
    completed = sum(1 for level in STORY_LEVELS if is_complete(records[level.area_id]))
    return completed >= int(slot_data.get("story_levels_for_goal", len(STORY_LEVELS)))
