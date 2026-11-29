import unittest

from ..data import (
    ABILITIES,
    BASE_GAME_CHARACTERS,
    BONUS_LEVEL_RED_BRICKS,
    BONUS_LEVELS,
    CHARACTER_BY_NAME,
    CHARACTER_UNLOCK_LEVELS,
    CHARACTERS,
    ITEM_NAME_TO_ID,
    LOCATION_NAME_TO_ID,
    RED_BRICK_TABLE,
    STORY_LEVELS,
    TOKEN_BY_CHARACTER,
    TOKENS,
)


class TestData(unittest.TestCase):
    def test_ids_unique(self) -> None:
        self.assertEqual(len(set(ITEM_NAME_TO_ID.values())), len(ITEM_NAME_TO_ID))
        self.assertEqual(len(set(LOCATION_NAME_TO_ID.values())), len(LOCATION_NAME_TO_ID))

    def test_level_tables(self) -> None:
        self.assertEqual([level.number for level in STORY_LEVELS], list(range(1, 16)))
        self.assertEqual([level.number for level in BONUS_LEVELS], list(range(1, 12)))
        self.assertTrue(all(level.minikits == 10 for level in STORY_LEVELS))
        self.assertTrue(all(level.red_brick for level in BONUS_LEVELS))

    def test_every_free_play_ability_has_a_base_game_character(self) -> None:
        for level in STORY_LEVELS + BONUS_LEVELS:
            for ability in level.freeplay_abilities:
                with self.subTest(level=level.name, ability=ability):
                    self.assertTrue(any(ability in character.abilities for character in BASE_GAME_CHARACTERS))

    def test_character_names_unique(self) -> None:
        names = [character.name for character in CHARACTERS]
        self.assertEqual(len(set(names)), len(names))
        indices = [character.collection_index for character in CHARACTERS]
        self.assertEqual(len(set(indices)), len(indices))

    def test_game_ids(self) -> None:
        ids = [character.game_id for character in BASE_GAME_CHARACTERS]
        self.assertNotIn(None, ids)
        self.assertEqual(len(set(ids)), len(ids))
        by_name = {character.name: character.game_id for character in CHARACTERS}
        # checked in game by entering their codes
        self.assertEqual(by_name["Iron Man (Heartbreaker)"], 102)
        self.assertEqual(by_name["Spider-Man (F.F.)"], 188)

    def test_red_bricks_match_bonus_levels(self) -> None:
        self.assertEqual([red_brick.bit for red_brick in RED_BRICK_TABLE], list(range(15)))
        self.assertEqual(len(BONUS_LEVEL_RED_BRICKS), 11)
        for level in BONUS_LEVELS:
            with self.subTest(level=level.name):
                [red_brick] = [rb for rb in RED_BRICK_TABLE if rb.bonus_level == level.number]
                self.assertEqual(red_brick.name, level.red_brick)
        self.assertEqual(ITEM_NAME_TO_ID["Studs x4 (Red Brick)"], 3_001)  # bit 1, checked in game

    def test_tokens(self) -> None:
        self.assertEqual(len(TOKENS), 74)
        self.assertEqual(len({token.collection_index for token in TOKENS}), 74)
        for character, token in TOKEN_BY_CHARACTER.items():
            with self.subTest(character=character.name):
                self.assertEqual(character.vanilla_unlock, "token")
                self.assertIsNotNone(character.game_id)
                self.assertNotIn(character, CHARACTER_UNLOCK_LEVELS)  # location ids are shared
        leader = CHARACTER_BY_NAME["Leader"]
        self.assertEqual((leader.game_id, TOKEN_BY_CHARACTER[leader].place), (95, "chartoken23"))  # checked in game
        self.assertEqual(TOKEN_BY_CHARACTER[CHARACTER_BY_NAME["Moon Knight"]].bonus_level, 1)
        self.assertEqual(TOKEN_BY_CHARACTER[CHARACTER_BY_NAME["The Thing (F.F.)"]].bonus_level, 7)  # Reptilian Ruckus

    def test_abilities_are_known(self) -> None:
        for character in CHARACTERS:
            self.assertLessEqual(character.abilities, set(ABILITIES))
