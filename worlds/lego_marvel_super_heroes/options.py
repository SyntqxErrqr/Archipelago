from dataclasses import dataclass

from Options import DefaultOnToggle, OptionGroup, OptionSet, PerGameCommonOptions, Range, StartInventoryPool, Toggle

from .data import BASE_GAME_CHARACTERS, CHARACTERS, STORY_LEVELS


class StoryLevelsForGoal(Range):
    """
    How many story levels you need to have completed for beating Galactus in The Good, the Bad and the Hungry to win.
    The final level counts toward this.
    """
    display_name = "Story Levels For Goal"
    range_start = 1
    range_end = len(STORY_LEVELS)
    default = len(STORY_LEVELS)


class StartingLevels(Range):
    """
    How many random story levels, besides Sand Central Station, are open from the start. Their unlocks aren't
    shuffled. Fewer starting levels means a slower start: with none, only Sand Central Station's checks are open.
    """
    display_name = "Starting Levels"
    range_start = 0
    range_end = len(STORY_LEVELS) - 1
    default = 2


class MinikitChecks(DefaultOnToggle):
    """
    Each of the 10 minikits in every story level is a check. Minikits are in logic once you have the level and
    characters with every ability its free play uses.
    """
    display_name = "Minikit Checks"


class TokenChecks(DefaultOnToggle):
    """
    Collecting each of the 74 Character Tokens in Manhattan is a check (the token quests, the character missions and
    the tokens inside bonus levels). Tokens are in logic once you have characters with every ability, since what each
    token's challenge needs isn't mapped; a token inside a bonus level also needs that bonus level with the Bonus
    Levels option on. The game hides the tokens of characters you have, so receiving a token character sends its
    token check.
    """
    display_name = "Token Checks"


class BonusLevels(Toggle):
    """
    Add the 11 bonus levels inside Manhattan's buildings (A Shock Withdrawal, Feeling Fisky, ...). Each one is
    locked behind an item and has Complete, True Believer, Stan Lee in Peril and Red Brick checks.
    Not yet tested in game.
    """
    display_name = "Bonus Levels"


class DLCCharacters(Toggle):
    """
    Shuffle the characters from the Asgard and Super Packs. Only turn this on if you own both packs.
    """
    display_name = "DLC Characters"


class StartingCharacters(OptionSet):
    """
    Characters you start with. They are not shuffled into the multiworld.
    """
    display_name = "Starting Characters"
    valid_keys = frozenset(character.name for character in CHARACTERS)
    default = frozenset({"Iron Man (Mark 6)", "Hulk", "Spider-Man"})


@dataclass
class LMSHOptions(PerGameCommonOptions):
    start_inventory_from_pool: StartInventoryPool
    story_levels_for_goal: StoryLevelsForGoal
    starting_levels: StartingLevels
    minikit_checks: MinikitChecks
    token_checks: TokenChecks
    bonus_levels: BonusLevels
    dlc_characters: DLCCharacters
    starting_characters: StartingCharacters


option_groups = [
    OptionGroup("Goal", [StoryLevelsForGoal]),
    OptionGroup("Levels", [StartingLevels]),
    OptionGroup("Checks", [MinikitChecks, TokenChecks, BonusLevels]),
    OptionGroup("Characters", [StartingCharacters, DLCCharacters]),
]

assert StartingCharacters.default <= {character.name for character in BASE_GAME_CHARACTERS}
