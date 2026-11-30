"""
Which locations the game's area records say are done. No game access here, so it can be tested on its own.

The game's story is linear and the client can't open levels out of order, so you play story levels in the game's
order whatever you have received, and a level's checks are sent as soon as they are done. Level Unlock items don't
hold anything back: holding a level's checks until its Unlock arrived (as 0.1.0 did) gave nothing for levels the
story makes you play anyway.
"""
from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from typing import Any

from ..data import (
    BONUS_LEVELS,
    CHARACTER_UNLOCK_LEVELS,
    FINAL_LEVEL,
    ITEM_ID_CHARACTER_BASE,
    ITEM_ID_RED_BRICK_BASE,
    LOCATION_ID_BONUS_BASE,
    LOCATION_ID_CHARACTER_UNLOCK_BASE,
    LOCATION_ID_STORY_BASE,
    OFFSET_COMPLETE,
    OFFSET_MINIKIT,
    OFFSET_PERIL,
    OFFSET_RED_BRICK,
    OFFSET_TRUE_BELIEVER,
    RED_BRICK_BY_LABEL,
    STORY_LEVELS,
    TOKEN_BY_CHARACTER,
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
        if bonus and level.red_brick and record[mm.RECORD_ENTERED] & mm.FLAG_RED_BRICK_FOUND:
            done.add(base + OFFSET_RED_BRICK)
        if not bonus and slot_data.get("minikit_checks"):
            for number in range(1, min(record[mm.RECORD_MINIKITS], level.minikits) + 1):
                done.add(base + OFFSET_MINIKIT + number)
    for character, place in CHARACTER_UNLOCK_LEVELS.items():
        if place in complete_levels:
            done.add(LOCATION_ID_CHARACTER_UNLOCK_BASE + character.collection_index)
    return done


MAX_TOKEN_GAME_ID = max(character.game_id or 0 for character in TOKEN_BY_CHARACTER)


def collected_tokens(available_bits: bytes, slot_data: Mapping[str, Any], received: Collection[int]) -> set[int]:
    """
    Character Token checks. Collecting a token sets its character's "available" bit (the character goes on sale), and
    with token checks on the client never sets that bit itself (it gives these characters through the "owned" flag
    only), so a set bit means the token was found. Entering the character's code counts too.

    The game hides the token of a character you own, so a token character you have received (or start with) can't be
    found any more: its token check is sent as soon as you have the character. That only ever makes a check available
    earlier than the logic expects.
    """
    if not slot_data.get("token_checks"):
        return set()
    starting = set(slot_data.get("starting_characters", ()))
    done: set[int] = set()
    for character in TOKEN_BY_CHARACTER:
        game_id = character.game_id
        index = character.collection_index
        if (game_id is not None and available_bits[game_id // 8] >> (game_id % 8) & 1
                or index in starting or ITEM_ID_CHARACTER_BASE + index in received):
            done.add(LOCATION_ID_CHARACTER_UNLOCK_BASE + index)
    return done


def red_bricks_bought_mask(bought: int, slot_data: Mapping[str, Any], received: Collection[int]) -> int:
    """
    The Red Brick bitfield to write: received Red Bricks bought, shuffled ones not yet received unbought (so finding one
    in its bonus level and buying it doesn't give it early). Red Bricks that aren't shuffled keep the game's value.
    """
    for label in slot_data.get("shuffled_red_bricks", ()):
        bit = 1 << RED_BRICK_BY_LABEL[label].bit
        if ITEM_ID_RED_BRICK_BASE + RED_BRICK_BY_LABEL[label].bit in received:
            bought |= bit
        else:
            bought &= ~bit
    return bought


def goal_reached(records: Sequence[bytes], slot_data: Mapping[str, Any]) -> bool:
    """The final level is complete, and so are at least story_levels_for_goal story levels."""
    if not is_complete(records[FINAL_LEVEL.area_id]):
        return False
    completed = sum(1 for level in STORY_LEVELS if is_complete(records[level.area_id]))
    return completed >= int(slot_data.get("story_levels_for_goal", len(STORY_LEVELS)))
