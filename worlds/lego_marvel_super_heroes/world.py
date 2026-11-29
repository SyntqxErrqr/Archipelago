from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping
from typing import Any, ClassVar, TextIO

from BaseClasses import ItemClassification, Region
from rule_builder.rules import Has, HasAny, HasFromList, Rule, True_
from worlds.AutoWorld import World

from . import items, locations
from .data import (
    ABILITIES,
    BASE_GAME_CHARACTERS,
    BONUS_LEVEL_RED_BRICKS,
    BONUS_LEVELS,
    CHARACTER_BY_INDEX,
    CHARACTER_BY_NAME,
    CHARACTER_UNLOCK_LEVELS,
    CHARACTERS,
    FINAL_LEVEL,
    FIRST_LEVEL,
    GAME_NAME,
    ITEM_NAME_TO_ID,
    LOCATION_NAME_TO_ID,
    RED_BRICK_LABELS,
    STORY_LEVELS,
    STUDS,
    STUDS_PER_ITEM,
    TOKEN_BY_CHARACTER,
    VICTORY,
    Character,
    Level,
    character_unlock_location_name,
    complete_location_name,
    level_unlock_name,
    minikit_location_name,
    peril_location_name,
    red_brick_item_name,
    red_brick_location_name,
    token_location_name,
    true_believer_location_name,
)
from .items import LMSHItem
from .locations import LMSHLocation
from .options import LMSHOptions
from .web_world import LMSHWebWorld

GOAL_EVENT = "Galactus Defeated"
WORLD_VERSION_KEY = "world_version"


class LMSHWorld(World):
    """
    LEGO Marvel Super Heroes: Marvel's heroes and villains team up in LEGO form to stop Doctor Doom and Loki from
    collecting Cosmic Bricks. In this randomizer, story levels and characters are items; completing levels, True
    Believer stud targets, minikits and Stan Lee rescues send items out.
    """

    game = GAME_NAME
    web = LMSHWebWorld()
    options_dataclass = LMSHOptions
    options: LMSHOptions
    item_name_to_id: ClassVar[dict[str, int]] = ITEM_NAME_TO_ID
    location_name_to_id: ClassVar[dict[str, int]] = LOCATION_NAME_TO_ID
    item_name_groups = items.ITEM_GROUPS
    location_name_groups = locations.LOCATION_GROUPS
    origin_region_name = "Manhattan"

    starting_levels: list[Level]
    """Story levels open from the start besides Sand Central Station."""
    starting_characters: list[Character]
    shuffled_characters: list[Character]
    shuffled_red_bricks: list[str]
    needed_abilities: set[str] | frozenset[str] = frozenset(ABILITIES)
    """Abilities free play needs in this seed. Item link groups never run generate_early and keep every ability."""

    # ---- setup ----

    def generate_early(self) -> None:
        passthrough = getattr(self.multiworld, "re_gen_passthrough", {}).get(self.game)
        if passthrough:
            self.apply_passthrough(passthrough)
            return

        allowed = CHARACTERS if self.options.dlc_characters else BASE_GAME_CHARACTERS
        allowed_names = {character.name for character in allowed}
        dropped = sorted(set(self.options.starting_characters.value) - allowed_names)
        if dropped:
            logging.warning(f"{self.player_name}: DLC Characters is off, so these starting characters were dropped: "
                            f"{', '.join(dropped)}")
        self.starting_characters = sorted(
            (CHARACTER_BY_NAME[name] for name in self.options.starting_characters.value if name in allowed_names),
            key=lambda character: character.collection_index)
        self.starting_levels = sorted(self.random.sample(STORY_LEVELS[1:], self.options.starting_levels.value),
                                      key=lambda level: level.number)
        self.needed_abilities = self.compute_needed_abilities()
        self.pick_item_pool([character for character in allowed if character not in self.starting_characters])
        if not self.starting_levels:
            # Only Sand Central Station's two story checks are open, so make sure one of them opens another level.
            self.multiworld.local_early_items[self.player][self.random.choice(self.level_unlock_names())] = 1

    def apply_passthrough(self, slot_data: Mapping[str, Any]) -> None:
        """Universal Tracker regenerates the world from slot data; reuse what the real generation picked."""
        self.options.story_levels_for_goal.value = slot_data["story_levels_for_goal"]
        self.starting_levels = [STORY_LEVELS[number - 1] for number in slot_data["starting_levels"]]
        self.options.starting_levels.value = len(self.starting_levels)
        self.options.minikit_checks.value = int(slot_data["minikit_checks"])
        self.options.token_checks.value = int(slot_data.get("token_checks", False))
        self.options.bonus_levels.value = int(slot_data["bonus_levels"])
        self.options.dlc_characters.value = int(slot_data["dlc_characters"])
        self.starting_characters = [CHARACTER_BY_INDEX[i] for i in slot_data["starting_characters"]]
        self.shuffled_characters = [CHARACTER_BY_INDEX[i] for i in slot_data["shuffled_characters"]]
        self.shuffled_red_bricks = list(slot_data["shuffled_red_bricks"])
        self.needed_abilities = self.compute_needed_abilities()

    def levels(self) -> list[tuple[Level, bool]]:
        """(level, is_bonus) for every level that has checks in this seed."""
        return [*((level, False) for level in STORY_LEVELS),
                *((level, True) for level in (BONUS_LEVELS if self.options.bonus_levels else ()))]

    def free_play_location_names(self, level: Level, bonus: bool) -> list[str]:
        names = [peril_location_name(level)]
        if bonus and level.red_brick:
            names.append(red_brick_location_name(level))
        if not bonus and self.options.minikit_checks:
            names += [minikit_location_name(level, number) for number in range(1, level.minikits + 1)]
        return names

    def story_location_names(self, level: Level, bonus: bool) -> list[str]:
        """Checks that only need the level: completing it, True Believer and the characters it unlocks."""
        return [complete_location_name(level), true_believer_location_name(level),
                *(character_unlock_location_name(character) for character in self.unlock_characters(level, bonus))]

    def unlock_characters(self, level: Level, bonus: bool) -> list[Character]:
        """Characters whose Unlock check is completing this level (story joins and characters it makes buyable)."""
        allowed = CHARACTERS if self.options.dlc_characters else BASE_GAME_CHARACTERS
        return [character for character in allowed if CHARACTER_UNLOCK_LEVELS.get(character) == (level, bonus)
                and character not in self.starting_characters]

    def token_characters(self) -> list[Character]:
        """Characters whose Character Token is a check in this seed."""
        return list(TOKEN_BY_CHARACTER) if self.options.token_checks else []

    def token_region_name(self, character: Character) -> str:
        """Tokens inside a bonus level sit behind that level's Unlock when bonus levels are in the seed."""
        bonus_level = TOKEN_BY_CHARACTER[character].bonus_level
        if bonus_level and self.options.bonus_levels:
            return BONUS_LEVELS[bonus_level - 1].name
        return self.origin_region_name

    def location_count(self) -> int:
        return (sum(len(self.story_location_names(level, bonus)) + len(self.free_play_location_names(level, bonus))
                    for level, bonus in self.levels())
                + len(self.token_characters()))

    def token_abilities(self) -> set[str]:
        """Token challenges aren't mapped, so tokens need every ability the allowed characters have."""
        if not self.options.token_checks:
            return set()
        allowed = CHARACTERS if self.options.dlc_characters else BASE_GAME_CHARACTERS
        return {ability for character in allowed for ability in character.abilities}

    def compute_needed_abilities(self) -> set[str]:
        return ({ability for level, bonus in self.levels() if self.free_play_location_names(level, bonus)
                 for ability in level.freeplay_abilities}
                | self.token_abilities())

    def level_unlock_names(self) -> list[str]:
        """Level unlocks that go into the item pool."""
        return [level_unlock_name(level) for level, _ in self.levels()
                if level is not FIRST_LEVEL and level not in self.starting_levels]

    def pick_item_pool(self, candidates: list[Character]) -> None:
        """
        Every level unlock is an item. Characters and the 11 Red Bricks fill the remaining locations, starting with
        enough characters to cover every ability free play needs. Characters and Red Bricks that don't fit keep the
        unlock the base game gives them; Studs fill whatever is left.
        """
        slots = self.location_count() - len(self.level_unlock_names())
        covered = {ability for character in self.starting_characters for ability in character.abilities}
        key: list[Character] = []
        for ability in sorted(self.needed_abilities - covered):
            if any(ability in character.abilities for character in key):
                continue
            options = [character for character in candidates if ability in character.abilities]
            if not options:
                raise Exception(f"{self.player_name}: no character with {ability} is available to shuffle.")
            key.append(self.random.choice(options))
        if len(key) > slots:
            raise Exception(f"{self.player_name}: {len(key)} characters are needed for free play but there are only "
                            f"{slots} locations for them.")

        rest: list[Character | str] = [character for character in candidates if character not in key]
        rest += BONUS_LEVEL_RED_BRICKS
        self.random.shuffle(rest)
        chosen = rest[:slots - len(key)]
        if len(chosen) < len(rest):
            logging.info(f"{self.player_name}: {len(rest) - len(chosen)} characters and Red Bricks don't fit in the "
                         f"item pool and keep their usual unlock.")
        self.shuffled_characters = sorted(key + [entry for entry in chosen if isinstance(entry, Character)],
                                          key=lambda character: character.collection_index)
        self.shuffled_red_bricks = sorted(entry for entry in chosen if isinstance(entry, str))

    # ---- regions and rules ----

    def logic_characters(self) -> list[Character]:
        return [*self.starting_characters, *self.shuffled_characters]

    def abilities_rule(self, abilities: Iterable[str]) -> Rule:
        """A character for each ability, from the starting and shuffled characters."""
        characters = self.logic_characters()
        rule: Rule = True_()
        for ability in sorted(abilities):
            names = sorted(character.name for character in characters if ability in character.abilities)
            rule = rule & HasAny(*names)
        return rule

    def free_play_rule(self, level: Level) -> Rule:
        return self.abilities_rule(level.freeplay_abilities)

    def create_regions(self) -> None:
        manhattan = Region(self.origin_region_name, self.player, self.multiworld)
        self.multiworld.regions.append(manhattan)
        for level, bonus in self.levels():
            region = Region(level.name, self.player, self.multiworld)
            self.multiworld.regions.append(region)
            if level is FIRST_LEVEL:
                self.create_entrance(manhattan, region)
            else:
                self.create_entrance(manhattan, region, Has(level_unlock_name(level)))
            names = self.story_location_names(level, bonus) + self.free_play_location_names(level, bonus)
            region.add_locations({name: LOCATION_NAME_TO_ID[name] for name in names}, LMSHLocation)
            if level is FINAL_LEVEL:
                region.add_event(GOAL_EVENT, VICTORY, location_type=LMSHLocation, item_type=LMSHItem)
        for character in self.token_characters():
            name = token_location_name(character)
            self.get_region(self.token_region_name(character)).add_locations({name: LOCATION_NAME_TO_ID[name]},
                                                                             LMSHLocation)

    def set_rules(self) -> None:
        for level, bonus in self.levels():
            rule = self.free_play_rule(level)
            for name in self.free_play_location_names(level, bonus):
                self.set_rule(self.get_location(name), rule)
        if self.options.token_checks:
            token_rule = self.abilities_rule(self.token_abilities())
            for character in self.token_characters():
                self.set_rule(self.get_location(token_location_name(character)), token_rule)

        story_unlocks = [level_unlock_name(level) for level in STORY_LEVELS if level is not FIRST_LEVEL]
        others_needed = max(0, self.options.story_levels_for_goal.value - 1)
        if others_needed:
            self.set_rule(self.get_location(GOAL_EVENT), HasFromList(*story_unlocks, count=others_needed))
        self.set_completion_rule(Has(VICTORY))

    # ---- items ----

    def item_classification(self, name: str) -> ItemClassification:
        if name == STUDS:
            return ItemClassification.filler
        character = CHARACTER_BY_NAME.get(name)
        if character is not None:
            if character.abilities & self.needed_abilities:
                return ItemClassification.progression
            return ItemClassification.useful
        for label in RED_BRICK_LABELS:
            if red_brick_item_name(label) == name:
                return ItemClassification.useful if label in items.USEFUL_RED_BRICKS else ItemClassification.filler
        return ItemClassification.progression

    def create_item(self, name: str) -> LMSHItem:
        return LMSHItem(name, self.item_classification(name), ITEM_NAME_TO_ID[name], self.player)

    def create_items(self) -> None:
        for character in self.starting_characters:
            self.push_precollected(self.create_item(character.name))
        for level in self.starting_levels:
            self.push_precollected(self.create_item(level_unlock_name(level)))
        pool = [self.create_item(name) for name in self.level_unlock_names()]
        pool += [self.create_item(character.name) for character in self.shuffled_characters]
        pool += [self.create_item(red_brick_item_name(label)) for label in self.shuffled_red_bricks]
        unfilled = len(self.multiworld.get_unfilled_locations(self.player))
        pool += [self.create_filler() for _ in range(unfilled - len(pool))]
        self.multiworld.itempool += pool

    def get_filler_item_name(self) -> str:
        return STUDS

    # ---- output ----

    def fill_slot_data(self) -> Mapping[str, Any]:
        return {
            WORLD_VERSION_KEY: self.world_version.as_simple_string(),
            "story_levels_for_goal": self.options.story_levels_for_goal.value,
            "starting_levels": [level.number for level in self.starting_levels],
            "minikit_checks": bool(self.options.minikit_checks),
            "token_checks": bool(self.options.token_checks),
            "bonus_levels": bool(self.options.bonus_levels),
            "dlc_characters": bool(self.options.dlc_characters),
            "starting_characters": [character.collection_index for character in self.starting_characters],
            "shuffled_characters": [character.collection_index for character in self.shuffled_characters],
            "shuffled_red_bricks": self.shuffled_red_bricks,
            "studs_per_item": STUDS_PER_ITEM,
        }

    @staticmethod
    def interpret_slot_data(slot_data: dict[str, Any]) -> dict[str, Any]:
        """Universal Tracker hook: hand slot data back to generate_early as re_gen_passthrough."""
        return slot_data

    def write_spoiler_header(self, spoiler_handle: TextIO) -> None:
        player_name = self.multiworld.get_player_name(self.player)
        spoiler_handle.write(f"\n{player_name}'s starting levels: "
                             f"{', '.join(level.name for level in [FIRST_LEVEL, *self.starting_levels])}\n")
        spoiler_handle.write(f"{player_name}'s starting characters: "
                             f"{', '.join(character.name for character in self.starting_characters)}\n")
        unshuffled = self.unshuffled(self.logic_characters())
        if unshuffled:
            spoiler_handle.write(f"{player_name}'s characters with their usual unlock: {', '.join(unshuffled)}\n")

    def unshuffled(self, shuffled: Iterable[Character]) -> list[str]:
        allowed = CHARACTERS if self.options.dlc_characters else BASE_GAME_CHARACTERS
        shuffled = set(shuffled)
        return [character.name for character in allowed if character not in shuffled]
