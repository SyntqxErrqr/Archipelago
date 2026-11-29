"""
Where each token character's Character Token is. Found by matching the GizmoPickup names in the hub's .giz
files (levels/manhattan/...) to chars/collection.txt with tools/tokenmap.py, then written by
tools/gen_tokens.py. Collecting a token makes its character buyable: the game sets the character's "available"
bit (checked in game on 2026-11-29 with the Leader's token, and clearing the bit brought the token back).
Iron Man (Heartbreaker) has no token anywhere in the hub (only its code) and is left out.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Token:
    collection_index: int
    kind: str
    """Hub folder the token is in: chartokens, charmissions, interiors (bonus levels), extraevents, ..."""
    place: str
    """The hub sub-level, e.g. chartoken23 or capmission2."""
    bonus_level: int | None = None
    """Number of the bonus level the token is in, for tokens inside bonus levels."""


TOKENS: tuple[Token, ...] = (
    Token(0, "charmissions", "heimdallmission1"),  # Iron Man (Heroic Age)
    Token(12, "charmissions", "ghostmission1"),  # Spider-Man (F.F.)
    Token(16, "charmissions", "ghostmission2"),  # Mister Fantastic (F.F.)
    Token(20, "interiors", "4intfogwellsgym", 4),  # Wolverine (Cowl)
    Token(24, "interiors", "9intjotenheim", 8),  # Thor (Classic)
    Token(26, "extraevents", "taximission01"),  # Cyclops (Astonishing)
    Token(33, "interiors", "14intsanctorum", 11),  # Invisible Woman (F.F.)
    Token(35, "interiors", "8intreptopia", 7),  # The Thing (F.F.)
    Token(37, "charmissions", "mariahillmission3"),  # Maria Hill
    Token(40, "chartokens", "chartoken01"),  # Absorbing Man
    Token(43, "chartokens", "chartoken03"),  # Ant-Man
    Token(44, "chartokens", "chartoken02"),  # Archangel
    Token(46, "charmissions", "deadpoolmission3"),  # Aunt May
    Token(47, "chartokens", "chartoken05"),  # Beetle
    Token(48, "charmissions", "gambitmission1"),  # Black Bolt
    Token(49, "chartokens", "chartoken06"),  # Black Cat
    Token(50, "charmissions", "blackpanthermission3"),  # Black Panther
    Token(51, "charmissions", "blademission3"),  # Blade
    Token(53, "chartokens", "chartoken09"),  # Bullseye
    Token(54, "charmissions", "capmission3"),  # Captain Britain
    Token(55, "chartokens", "chartoken10"),  # Carnage
    Token(56, "chartokens", "chartoken11"),  # Colossus
    Token(59, "chartokens", "chartoken04"),  # Damage Control
    Token(65, "interiors", "5intdailybugle", 5),  # Doctor Octopus (Ultimate)
    Token(70, "charmissions", "draxmission3"),  # Drax
    Token(72, "extraevents", "taximission02"),  # Electro (Ultimate)
    Token(73, "chartokens", "chartoken13"),  # Elektra
    Token(74, "charmissions", "profxmission2"),  # Emma Frost
    Token(78, "charmissions", "gambitmission3"),  # Gambit
    Token(79, "charmissions", "draxmission1"),  # Gamora
    Token(82, "interiors", "3inttheraft", 3),  # Green Goblin (Ultimate)
    Token(83, "charmissions", "grootmission3"),  # Groot
    Token(84, "charmissions", "draxmission2"),  # Gwen Stacy
    Token(85, "chartokens", "chartoken16"),  # Havok
    Token(86, "charmissions", "heimdallmission3"),  # Heimdall
    Token(89, "chartokens", "chartoken28"),  # Hydra Agent
    Token(90, "charmissions", "blademission2"),  # Iron Fist
    Token(91, "chartokens", "chartoken19"),  # Iron Man (Hulkbuster)
    Token(95, "interiors", "2intfisktower", 2),  # Kingpin Henchman
    Token(96, "chartokens", "chartoken17"),  # Kraven the Hunter
    Token(97, "chartokens", "chartoken42"),  # Kurse
    Token(99, "chartokens", "chartoken23"),  # Leader
    Token(105, "interiors", "6intcircustent", 6),  # Mandarin (film)
    Token(107, "chartokens", "chartoken25"),  # Mary Jane Watson
    Token(109, "specialevents", "sentinelattack01"),  # Mini Sentinel
    Token(111, "interiors", "1intfederalbank", 1),  # Moon Knight
    Token(112, "interiors", "10intmarvelhq", 9),  # Ms. Marvel
    Token(116, "chartokens", "chartoken27"),  # Nova
    Token(117, "charmissions", "blackpanthermission1"),  # Pepper Potts
    Token(119, "chartokens", "chartoken24"),  # Power Man
    Token(120, "charmissions", "profxmission3"),  # Professor X
    Token(121, "charmissions", "capmission2"),  # Psylocke
    Token(122, "charmissions", "punishermission3"),  # Punisher
    Token(125, "chartokens", "chartoken07"),  # Red Hulk
    Token(127, "charmissions", "blackpanthermission2"),  # Rescue
    Token(130, "charmissions", "rraccoonmission3"),  # Rocket Raccoon
    Token(131, "chartokens", "chartoken08"),  # Ronan the Accuser
    Token(135, "chartokens", "chartoken35"),  # Sandman Goon
    Token(136, "chartokens", "chartoken33"),  # She-Hulk
    Token(137, "chartokens", "chartoken41"),  # S.H.I.E.L.D. Agent
    Token(139, "chartokens", "chartoken34"),  # Silver Samurai
    Token(140, "charmissions", "surfermission3"),  # Silver Surfer
    Token(141, "chartokens", "chartoken31"),  # Spider-Woman
    Token(142, "chartokens", "chartoken15"),  # Squirrel Girl
    Token(144, "charmissions", "rraccoonmission2"),  # Star-Lord
    Token(145, "skydives", "skydive04"),  # Superior Spider-Man
    Token(146, "chartokens", "chartoken40"),  # Super-Skrull
    Token(149, "chartokens", "chartoken38"),  # Taskmaster
    Token(150, "charmissions", "toadmission3"),  # Toad
    Token(154, "chartokens", "chartoken20"),  # Viper
    Token(157, "chartokens", "chartoken14"),  # Iron Patriot
    Token(158, "chartokens", "chartoken36"),  # Wasp
    Token(159, "chartokens", "chartoken29"),  # Whiplash
    Token(160, "chartokens", "chartoken37"),  # Wizard
)
