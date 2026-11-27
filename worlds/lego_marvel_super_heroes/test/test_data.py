import unittest

from ..data import (
    ABILITIES,
    BASE_GAME_CHARACTERS,
    BONUS_LEVELS,
    CHARACTERS,
    ITEM_NAME_TO_ID,
    LOCATION_NAME_TO_ID,
    STORY_LEVELS,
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

    def test_abilities_are_known(self) -> None:
        for character in CHARACTERS:
            self.assertLessEqual(character.abilities, set(ABILITIES))
