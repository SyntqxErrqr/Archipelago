"""Write data/tokens.py from tokenmap.py's char_pickups.json: gen_tokens.py <char_pickups.json> <out>."""
import json
import os
import re
import sys
import types

pickups = json.load(open(sys.argv[1]))
pkg = types.ModuleType('lmsh')
pkg.__path__ = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]  # the world folder
sys.modules['lmsh'] = pkg
from lmsh.data.characters import CHARACTERS  # noqa: E402
from lmsh.data.levels import BONUS_LEVELS  # noqa: E402

by_internal = {c.internal_name.lower(): c for c in CHARACTERS}
rows = []
for name, places in pickups.items():
    character = by_internal[name]
    if character.vanilla_unlock != 'token':
        continue  # Deadpool: every Red Brick
    path = places[0][0]  # e.g. levels/manhattan/chartokens/chartoken01/chartoken01.giz
    parts = path.split('/')
    place = parts[3]
    bonus = None
    if parts[2] == 'interiors':
        number = int(re.match(r'(\d+)', place).group(1))
        [level] = [lv for lv in BONUS_LEVELS if re.match(rf'LEVEL_{number}[A-Za-z]', lv.area)]
        bonus = level.number
    rows.append((character.collection_index, character.internal_name, character.name, parts[2], place, bonus))
rows.sort()
with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
    f.write('"""\n'
            'Where each token character\'s Character Token is. Found by matching the GizmoPickup names in the hub\'s .giz\n'
            'files (levels/manhattan/...) to chars/collection.txt with tools/tokenmap.py, then written by\n'
            'tools/gen_tokens.py. Collecting a token makes its character buyable: the game sets the character\'s "available"\n'
            'bit (checked in game on 2026-11-29 with the Leader\'s token, and clearing the bit brought the token back).\n'
            'Iron Man (Heartbreaker) has no token anywhere in the hub (only its code) and is left out.\n'
            '"""\n'
            'from __future__ import annotations\n\n'
            'from dataclasses import dataclass\n\n\n'
            '@dataclass(frozen=True)\n'
            'class Token:\n'
            '    collection_index: int\n'
            '    kind: str\n'
            '    """Hub folder the token is in: chartokens, charmissions, interiors (bonus levels), extraevents, ..."""\n'
            '    place: str\n'
            '    """The hub sub-level, e.g. chartoken23 or capmission2."""\n'
            '    bonus_level: int | None = None\n'
            '    """Number of the bonus level the token is in, for tokens inside bonus levels."""\n\n\n'
            'TOKENS: tuple[Token, ...] = (\n')
    for index, internal, name, kind, place, bonus in rows:
        extra = f', {bonus}' if bonus else ''
        f.write(f'    Token({index}, "{kind}", "{place}"{extra}),  # {name}\n')
    f.write(')\n')
print(len(rows), 'tokens written')
