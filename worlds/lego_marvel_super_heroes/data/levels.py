"""Story and bonus levels. Generated from levels/areas.txt and stuff/text/text.csv in the game's GAME.DAT,
then edited by hand where noted."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Level:
    number: int
    """1-15 for story levels in story order, 1-11 for bonus levels."""
    area_id: int
    """Index of the area in levels/areas.txt."""
    area: str
    """Internal area name."""
    name: str
    true_believer_studs: int
    freeplay_abilities: tuple[str, ...]
    """Abilities the game lists for the area's free play (freeplayonly_abilities)."""
    minikits: int
    red_brick: str | None = None
    """The cheat the area's Red Brick unlocks (bonus levels only)."""


STORY_LEVELS: tuple[Level, ...] = (
    Level(1, 17, "LEVEL1_GRANDCENTRAL", "Sand Central Station", 70000,
          ("Electric Charge", "Gold LEGO Destruction", "Dig", "Ice Beam", "Grapple", "Laser Wall Cutting", "Magic", "Mind Control", "Sand Travel", "Super Sense"), 10),
    Level(2, 18, "LEVEL2_BAXTER", "Times Square Off", 170000,
          ("Electric Charge", "Cosmic Power", "Gold LEGO Destruction", "Dig", "Magic", "Magnetism", "Smash", "Explosives", "Super Strength", "Symbiote Travel"), 10),
    Level(3, 19, "LEVEL3_OSCORP", "Exploratory Laboratory", 100000,
          ("Electric Charge", "Shield Throw", "Cosmic Power", "Gold LEGO Destruction", "Dig", "Ice Beam", "Magic", "Magnetism", "Mind Control", "Smash", "Sword Switch", "Vent Travel"), 10),
    Level(4, 20, "LEVEL4_RAFT", "Rock up at the Lock up", 150000,
          ("Electric Charge", "Gold LEGO Destruction", "Ice Beam", "Grapple", "Magic", "Magnetism", "Sand Travel", "Super Sense", "Vent Travel"), 10),
    Level(5, 21, "LEVEL5_STARK", "Rebooted, Resuited", 145000,
          ("Electric Charge", "Gold LEGO Destruction", "Ice Beam", "Flight", "Grapple", "Magic", "Magnetism", "Mind Control", "Sand Travel", "Super Sense", "Super Strength"), 10),
    Level(6, 22, "LEVEL6_HYDRA", "Red Head Detention", 95000,
          ("Electric Charge", "Cosmic Power", "Dig", "Ice Beam", "Grapple", "Magic", "Magnetism", "Mind Control", "Super Sense", "Vent Travel"), 10),
    Level(7, 23, "LEVEL7_ASGARD", "Bifrosty Reception", 95000,
          ("Grapple", "Magic", "Magnetism", "Explosives", "Super Sense", "Super Strength"), 10),
    Level(8, 24, "LEVEL8_XMANSION", "Juggernauts and Crosses", 105000,
          ("Shield Throw", "Dig", "Grapple", "Magnetism", "Sand Travel", "Explosives", "Super Strength", "Vent Travel"), 10),
    Level(9, 25, "LEVEL9_CASTLE", "Doctor in the House", 100000,
          ("Electric Charge", "Dig", "Ice Beam", "Grapple", "Magic", "Magnetism", "Explosives", "Super Sense"), 10),
    Level(10, 26, "LEVEL10_DOOM", "That Sinking Feeling", 90000,
          ("Shield Throw", "Cosmic Power", "Dig", "Magic", "Magnetism", "Super Strength"), 10),
    Level(11, 27, "LEVEL11_PPLANT", "Taking Liberties", 95000,
          ("Cosmic Power", "Ice Beam", "Magic", "Magnetism", "Explosives"), 10),
    Level(12, 28, "LEVEL12_ISLAND", "Rapturous Rise", 85000,
          ("Dig", "Grapple", "Magic", "Magnetism", "Sand Travel", "Explosives", "Super Sense"), 10),
    Level(13, 29, "LEVEL13_SPACE", "Magnetic Personality", 100000,
          ("Cosmic Power", "Ice Beam", "Magic", "Magnetism", "Mind Control", "Super Strength", "Vent Travel"), 10),
    Level(14, 30, "LEVEL14_SHOWDOWN", "A Doom With a View", 85000,
          ("Cosmic Power", "Gold LEGO Destruction", "Dig", "Flight", "Magnetism", "Explosives"), 10),
    Level(15, 31, "LEVEL15_GALACTUS", "The Good, the Bad and the Hungry", 75000,
          ("Electric Charge", "Gold LEGO Destruction", "Dig", "Ice Beam", "Magic", "Magnetism", "Sand Travel"), 10),
)

BONUS_LEVELS: tuple[Level, ...] = (
    Level(1, 6, "LEVEL_1BANK", "A Shock Withdrawal", 35000,
          ("Gold LEGO Destruction", "Magnetism", "Mind Control"), 0, red_brick="Collect Ghost Studs"),
    Level(2, 7, "LEVEL_2FISK", "Feeling Fisky", 50000,
          ("Electric Charge", "Gold LEGO Destruction", "Ice Beam", "Magic"), 0, red_brick="Studs x6"),
    Level(3, 8, "LEVEL_3Raft", "The Thrill of the Chess", 35000,
          ("Electric Charge", "Sword Switch", "Symbiote Travel"), 0, red_brick="Character Token Detector"),
    Level(4, 9, "LEVEL_4GYM", "Put up your Dukes", 25000,
          ("Magnetism", "Tech Panels", "Vent Travel"), 0, red_brick="Minikit Detector"),
    Level(5, 10, "LEVEL_5BUGLE", "Tabloid Tidy Up", 25000,
          ("Gold LEGO Destruction", "Dig", "Magic"), 0, red_brick="Studs x4"),
    Level(6, 11, "LEVEL_6CIRCUS", "Stunt Show Surprise", 25000,
          ("Gold LEGO Destruction", "Flight", "Magic", "Magnetism"), 0, red_brick="Attract Studs"),
    Level(7, 12, "LEVEL_8REPT", "Reptilian Ruckus", 45000,
          ("Electric Charge", "Gold LEGO Destruction", "Dig", "Magic", "Explosives", "Vent Travel"), 0, red_brick="Studs x8"),
    Level(8, 13, "LEVEL_9JOTEN", "Bro-tunheim", 25000,
          ("Dig", "Flame On", "Magnetism", "Explosives"), 0, red_brick="Mini Characters"),
    Level(9, 14, "LEVEL_10HQ", "Nuff Said", 40000,
          ("Flame On", "Magic", "Magnetism"), 0, red_brick="Gold Brick Detector"),
    Level(10, 15, "LEVEL_13STARK", "House Party Protocol", 90000,
          ("Magic",), 0, red_brick="Studs x10"),
    Level(11, 16, "LEVEL_14SANCTUM", "Stranger Danger", 45000,
          ("Grapple", "Sand Travel", "Explosives", "Super Sense"), 0, red_brick="Fast Build"),
)

