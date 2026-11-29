from ..data import (
    BONUS_LEVELS,
    CHARACTER_BY_NAME,
    CHARACTER_UNLOCK_LEVELS,
    FINAL_LEVEL,
    STORY_LEVELS,
    character_unlock_location_name,
    complete_location_name,
    level_unlock_name,
    minikit_location_name,
    peril_location_name,
    token_location_name,
)
from ..data.tokens import TOKENS
from . import LMSHTestBase

DEFAULT_STARTING_CHARACTERS = {"Hulk", "Iron Man (Mark 6)", "Spider-Man"}
STORY_UNLOCKS = sum(1 for character, (_, bonus) in CHARACTER_UNLOCK_LEVELS.items()
                    if not bonus and not character.dlc and character.name not in DEFAULT_STARTING_CHARACTERS)
BONUS_UNLOCKS = sum(1 for character, (_, bonus) in CHARACTER_UNLOCK_LEVELS.items() if bonus and not character.dlc)
TOKEN_CHECKS = len(TOKENS)


class TestDefault(LMSHTestBase):
    def test_locations(self) -> None:
        names = self.location_names()
        self.assertEqual(len(names), 15 * 13 + STORY_UNLOCKS + TOKEN_CHECKS)
        self.assertIn(minikit_location_name(STORY_LEVELS[4], 10), names)
        self.assertFalse(any(name.startswith(BONUS_LEVELS[0].name) for name in names))

    def test_character_unlocks(self) -> None:
        names = self.location_names()
        self.assertIn(character_unlock_location_name(CHARACTER_BY_NAME["Sandman"]), names)
        self.assertIn(character_unlock_location_name(CHARACTER_BY_NAME["Wolverine"]), names)
        self.assertNotIn(character_unlock_location_name(CHARACTER_BY_NAME["Hulk"]), names)  # starting character
        self.assertNotIn(character_unlock_location_name(CHARACTER_BY_NAME["Phoenix"]), names)  # bonus level
        self.assertIn(character_unlock_location_name(CHARACTER_BY_NAME["Black Widow"]), names)  # story event
        self.assertNotIn(character_unlock_location_name(CHARACTER_BY_NAME["Stan Lee"]), names)  # every Stan Lee
        self.assertEqual(CHARACTER_UNLOCK_LEVELS[CHARACTER_BY_NAME["Invisible Woman"]], (STORY_LEVELS[7], False))
        wolverine = character_unlock_location_name(CHARACTER_BY_NAME["Wolverine"])
        raft = STORY_LEVELS[3]
        if raft not in self.world.starting_levels:
            self.assertFalse(self.can_reach_location(wolverine))
            self.collect_by_name(level_unlock_name(raft))
        self.assertTrue(self.can_reach_location(wolverine))

    def test_first_level_is_open(self) -> None:
        self.assertNotIn(level_unlock_name(STORY_LEVELS[0]), self.world_item_names())
        self.assertTrue(self.can_reach_location(complete_location_name(STORY_LEVELS[0])))

    def test_starting_levels(self) -> None:
        self.assertEqual(len(self.world.starting_levels), 2)
        for level in self.world.starting_levels:
            self.assertNotIn(level_unlock_name(level), self.world_item_names())
            self.assertTrue(self.can_reach_location(complete_location_name(level)))

    def test_starting_characters_precollected(self) -> None:
        precollected = [item.name for item in self.multiworld.precollected_items[self.player]
                        if not item.name.endswith(" Unlock")]
        self.assertEqual(sorted(precollected), ["Hulk", "Iron Man (Mark 6)", "Spider-Man"])
        for name in precollected:
            self.assertNotIn(name, self.world_item_names())

    def test_level_needs_unlock(self) -> None:
        level = next(level for level in STORY_LEVELS[1:] if level not in self.world.starting_levels)
        self.assertFalse(self.can_reach_location(complete_location_name(level)))
        self.collect_by_name(level_unlock_name(level))
        self.assertTrue(self.can_reach_location(complete_location_name(level)))

    def test_tokens_need_every_ability(self) -> None:
        leader = token_location_name(CHARACTER_BY_NAME["Leader"])
        self.assertIn(leader, self.location_names())
        self.assertFalse(self.can_reach_location(leader))
        self.collect_by_name([character.name for character in self.world.shuffled_characters])
        self.assertTrue(self.can_reach_location(leader))

    def test_free_play_needs_abilities(self) -> None:
        level = STORY_LEVELS[0]
        self.assertFalse(self.can_reach_location(peril_location_name(level)))
        for ability in level.freeplay_abilities:
            name = next(character.name for character in self.world.logic_characters()
                        if ability in character.abilities)
            self.collect_by_name(name)
        self.assertTrue(self.can_reach_location(peril_location_name(level)))


class TestNoStartingLevels(LMSHTestBase):
    options = {"starting_levels": 0}

    def test_goal_needs_all_story_levels(self) -> None:
        unlocks = [level_unlock_name(level) for level in STORY_LEVELS[1:]]
        self.collect_by_name(unlocks[:-1])
        self.assertFalse(self.multiworld.can_beat_game(self.multiworld.state))
        self.collect_by_name(unlocks[-1])
        self.assertTrue(self.multiworld.can_beat_game(self.multiworld.state))


class TestShortGoal(LMSHTestBase):
    options = {"story_levels_for_goal": 1, "starting_levels": 0}

    def test_final_level_alone_wins(self) -> None:
        self.collect_by_name(level_unlock_name(FINAL_LEVEL))
        self.assertTrue(self.multiworld.can_beat_game(self.multiworld.state))


class TestNoMinikits(LMSHTestBase):
    options = {"minikit_checks": False}

    def test_pool_fits(self) -> None:
        locations = 15 * 3 + STORY_UNLOCKS + TOKEN_CHECKS
        self.assertEqual(len(self.location_names()), locations)
        self.assertEqual(len(self.world_item_names()), locations)
        self.assertEqual(len(self.world.shuffled_characters) + len(self.world.shuffled_red_bricks), locations - 12)


class TestBonusLevels(LMSHTestBase):
    options = {"bonus_levels": True}

    def test_bonus_locations(self) -> None:
        names = self.location_names()
        # Complete, True Believer, Stan Lee in Peril and Red Brick per bonus level
        self.assertEqual(len(names), 15 * 13 + 11 * 4 + STORY_UNLOCKS + BONUS_UNLOCKS + TOKEN_CHECKS)
        self.assertIn(f"{BONUS_LEVELS[0].name}: Red Brick", names)
        self.assertIn(level_unlock_name(BONUS_LEVELS[0]), self.world_item_names())
        self.assertEqual(len(self.world.shuffled_red_bricks), 11)
        self.assertIn("Studs x4 (Red Brick)", self.world_item_names())

    def test_bonus_level_tokens_need_the_level(self) -> None:
        moon_knight = self.multiworld.get_location(token_location_name(CHARACTER_BY_NAME["Moon Knight"]), self.player)
        self.assertEqual(moon_knight.parent_region.name, BONUS_LEVELS[0].name)
        self.collect_by_name([character.name for character in self.world.shuffled_characters])
        self.assertFalse(self.can_reach_location(moon_knight.name))
        self.collect_by_name(level_unlock_name(BONUS_LEVELS[0]))
        self.assertTrue(self.can_reach_location(moon_knight.name))


class TestNoTokenChecks(LMSHTestBase):
    options = {"token_checks": False}

    def test_no_token_locations(self) -> None:
        names = self.location_names()
        self.assertEqual(len(names), 15 * 13 + STORY_UNLOCKS)
        self.assertNotIn(token_location_name(CHARACTER_BY_NAME["Leader"]), names)


class TestDLCCharacters(LMSHTestBase):
    options = {"dlc_characters": True, "starting_characters": ["Thanos"]}

    def test_dlc_start(self) -> None:
        self.assertIn("Thanos", [item.name for item in self.multiworld.precollected_items[self.player]])
        self.assertTrue(CHARACTER_BY_NAME["Thanos"].dlc)


class TestNoStartingCharacters(LMSHTestBase):
    options = {"starting_characters": []}
