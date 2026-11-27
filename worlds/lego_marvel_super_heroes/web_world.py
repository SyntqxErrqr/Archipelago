from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld

from .options import option_groups


class LMSHWebWorld(WebWorld):
    game = "LEGO Marvel Super Heroes"
    theme = "partyTime"
    setup_en = Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up LEGO Marvel Super Heroes for Archipelago.",
        "English",
        "setup_en.md",
        "setup/en",
        ["SyntqxErrqr"],
    )
    tutorials = [setup_en]
    option_groups = option_groups
