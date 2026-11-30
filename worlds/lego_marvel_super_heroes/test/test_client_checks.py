import unittest

from ..client.checks import (
    MAX_AREA_ID,
    MAX_TOKEN_GAME_ID,
    collected_tokens,
    completed_locations,
    goal_reached,
    red_bricks_bought_mask,
)
from ..data import (
    BONUS_LEVELS,
    CHARACTER_BY_NAME,
    FINAL_LEVEL,
    ITEM_ID_CHARACTER_BASE,
    ITEM_ID_RED_BRICK_BASE,
    LOCATION_NAME_TO_ID,
    STORY_LEVELS,
    character_unlock_location_name,
    complete_location_name,
    minikit_location_name,
    peril_location_name,
    red_brick_location_name,
    token_location_name,
    true_believer_location_name,
)
from ..client.game import set_unlocked

SLOT_DATA = {"minikit_checks": True, "bonus_levels": False, "story_levels_for_goal": 15, "starting_levels": [3]}
# Records read from the game: Sand Central Station finished with True Believer and Stan Lee, Times Square Off
# finished with True Believer and one minikit, and Exploratory Laboratory finished with True Believer only.
SAND_CENTRAL_DONE = bytes.fromhex("01000000" "0040a000" "0000000000000000" "00001644" "00000000")
TIMES_SQUARE_DONE = bytes.fromhex("01000001" "00402000" "0000000000000000" "00001644" "00000000")
EXPLORATORY_LAB_DONE = bytes.fromhex("01000000" "00402000" "0000000000000000" "00001644" "00000000")


def blank_records() -> list[bytes]:
    return [b""] + [bytes(24) for _ in range(MAX_AREA_ID)]


def ids(*names: str) -> set[int]:
    return {LOCATION_NAME_TO_ID[name] for name in names}


class TestClientChecks(unittest.TestCase):
    def test_nothing_done(self) -> None:
        self.assertEqual(completed_locations(blank_records(), SLOT_DATA), set())

    def test_recorded_first_level(self) -> None:
        records = blank_records()
        level = STORY_LEVELS[0]
        records[level.area_id] = SAND_CENTRAL_DONE
        done = completed_locations(records, SLOT_DATA)
        expected = ids(complete_location_name(level), true_believer_location_name(level), peril_location_name(level),
                       character_unlock_location_name(CHARACTER_BY_NAME["Sandman"]),
                       character_unlock_location_name(CHARACTER_BY_NAME["Roxxon Guard"]))
        self.assertLessEqual(expected, done)
        # The starting characters' unlocks are in the table but not in a default seed; the server ignores them.
        self.assertFalse(done & ids(minikit_location_name(level, 1)))

    def test_minikit_count(self) -> None:
        records = blank_records()
        level = STORY_LEVELS[2]
        records[level.area_id] = bytes([0, 0, 0, 3]) + bytes(20)
        done = completed_locations(records, SLOT_DATA)
        self.assertEqual(done, ids(*(minikit_location_name(level, n) for n in (1, 2, 3))))
        self.assertEqual(completed_locations(records, {**SLOT_DATA, "minikit_checks": False}), set())

    def test_recorded_second_level(self) -> None:
        records = blank_records()
        level = STORY_LEVELS[1]
        records[level.area_id] = TIMES_SQUARE_DONE
        done = completed_locations(records, SLOT_DATA)
        self.assertEqual(done, ids(complete_location_name(level), true_believer_location_name(level),
                                   minikit_location_name(level, 1),
                                   *(character_unlock_location_name(CHARACTER_BY_NAME[name])
                                     for name in ("Doctor Octopus", "H.E.R.B.I.E.", "Black Widow", "Hawkeye"))))

    def test_recorded_third_level(self) -> None:
        records = blank_records()
        level = STORY_LEVELS[2]
        records[level.area_id] = EXPLORATORY_LAB_DONE
        done = completed_locations(records, SLOT_DATA)
        self.assertEqual(done, ids(complete_location_name(level), true_believer_location_name(level),
                                   *(character_unlock_location_name(CHARACTER_BY_NAME[name])
                                     for name in ("Venom", "Symbiote Scientist (Hazmat)"))))

    def test_red_brick_found(self) -> None:
        records = blank_records()
        level = BONUS_LEVELS[4]  # Tabloid Tidy Up, whose Red Brick puts Studs x4 on sale
        records[level.area_id] = bytes([0, 0, 0, 0, 0, 0x02]) + bytes(18)  # as set by hand in game
        self.assertEqual(completed_locations(records, SLOT_DATA), set())  # bonus levels not in the seed
        done = completed_locations(records, {**SLOT_DATA, "bonus_levels": True})
        self.assertEqual(done, ids(red_brick_location_name(level)))

    def test_red_bricks_bought(self) -> None:
        slot_data = {"shuffled_red_bricks": ["CHEAT_SCOREX4", "CHEAT_FASTBUILD"]}
        studs_x4, fast_build, studs_x2 = 1 << 1, 1 << 10, 1 << 0
        # Received: bought. Shuffled but not received: unbought even if bought in game. Not shuffled: left alone.
        self.assertEqual(red_bricks_bought_mask(fast_build | studs_x2, slot_data, {ITEM_ID_RED_BRICK_BASE + 1}),
                         studs_x4 | studs_x2)
        self.assertEqual(red_bricks_bought_mask(0, {}, set()), 0)

    def test_collected_tokens(self) -> None:
        leader = CHARACTER_BY_NAME["Leader"]  # game id 95: its token set bit 95, as seen in game
        bits = bytearray(MAX_TOKEN_GAME_ID // 8 + 1)
        bits[95 // 8] |= 1 << (95 % 8)
        slot_data = {**SLOT_DATA, "token_checks": True}
        self.assertEqual(collected_tokens(bytes(bits), slot_data, set()), ids(token_location_name(leader)))
        self.assertEqual(collected_tokens(bytes(bits), {**SLOT_DATA, "token_checks": False}, set()), set())
        # The game hides the token of a character you own, so having the character sends its token check.
        nova = CHARACTER_BY_NAME["Nova"]
        empty = bytes(len(bits))
        self.assertEqual(collected_tokens(empty, slot_data, {ITEM_ID_CHARACTER_BASE + nova.collection_index}),
                         ids(token_location_name(nova)))
        self.assertEqual(collected_tokens(empty, {**slot_data, "starting_characters": [nova.collection_index]}, set()),
                         ids(token_location_name(nova)))
        self.assertEqual(collected_tokens(empty, slot_data, set()), set())

    def test_token_characters_are_given_through_owned_only(self) -> None:
        bits, flags = bytearray(16), bytearray(128)
        set_unlocked(bits, flags, 95, True, owned_only=True)
        self.assertEqual((bits[95 // 8], flags[95]), (0, 1))
        bits[95 // 8] = 0x80  # token collected
        set_unlocked(bits, flags, 95, False, owned_only=True)
        self.assertEqual((bits[95 // 8], flags[95]), (0x80, 0))  # locked again, token stays collected
        set_unlocked(bits, flags, 95, False)
        self.assertEqual((bits[95 // 8], flags[95]), (0, 0))

    def test_checks_dont_wait_for_the_unlock(self) -> None:
        # Story order is fixed, so a level played without its Unlock (and not a starting level) still sends its checks.
        records = blank_records()
        level = STORY_LEVELS[3]
        records[level.area_id] = SAND_CENTRAL_DONE
        done = completed_locations(records, {**SLOT_DATA, "starting_levels": []})
        self.assertLessEqual(ids(complete_location_name(level), true_believer_location_name(level),
                                 character_unlock_location_name(CHARACTER_BY_NAME["Wolverine"])), done)

    def test_goal(self) -> None:
        records = blank_records()
        self.assertFalse(goal_reached(records, {**SLOT_DATA, "story_levels_for_goal": 0}))
        records[FINAL_LEVEL.area_id] = bytes([1]) + bytes(23)
        self.assertTrue(goal_reached(records, {**SLOT_DATA, "story_levels_for_goal": 1}))
        self.assertFalse(goal_reached(records, SLOT_DATA))
        for level in STORY_LEVELS:
            records[level.area_id] = bytes([1]) + bytes(23)
        self.assertTrue(goal_reached(records, SLOT_DATA))
