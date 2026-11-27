"""Generate the world's data tables from files extracted out of the LEGO Marvel Super Heroes .DAT archives.

usage: gen_data.py <scratch dir with gamedata/, collection.json> <world data dir>
"""
import csv, io, json, os, re, sys

S, OUT = sys.argv[1], sys.argv[2]
G = os.path.join(S, 'gamedata')
rows = list(csv.reader(io.StringIO(open(os.path.join(G, 'GAME.DAT/stuff/text/text.csv'), 'rb').read().decode('utf-8-sig', 'replace'))))
text = {r[0].upper(): r[3] for r in rows[1:] if len(r) > 3}

# Ability names used by areas.txt freeplayonly_abilities -> how the world names them.
LOGIC_ABILITIES = {
    'captainamericashieldboomerang': 'Shield Throw',
    'can_charge_up': 'Electric Charge',
    'cosmicspell': 'Cosmic Power',
    'destroygoldlego': 'Gold LEGO Destruction',
    'dig': 'Dig',
    'fireicebeam': 'Ice Beam',
    'flameon': 'Flame On',
    'flying': 'Flight',
    'grapples': 'Grapple',
    'laserwallcutting': 'Laser Wall Cutting',
    'magic': 'Magic',
    'magnetism': 'Magnetism',
    'mindcontrol': 'Mind Control',
    'sandslurp': 'Sand Travel',
    'smash': 'Smash',
    'stickybomb': 'Explosives',
    'super_sense': 'Super Sense',
    'super_strength': 'Super Strength',
    'swordswitch': 'Sword Switch',
    'symbioteslurp': 'Symbiote Travel',
    'techno': 'Tech Panels',
    'ventslurp': 'Vent Travel',
}

# ---- areas ----
areas_txt = open(os.path.join(G, 'GAME.DAT/levels/areas.txt'), encoding='latin1').read()
blocks = re.findall(r'area_start(.*?)area_end', areas_txt, re.S)
story, bonus = [], []
for area_id, b in enumerate(blocks):
    lines = [l.split('//')[0].strip() for l in b.strip().splitlines()]
    lines = [l for l in lines if l]
    name = next((l[5:].split(';')[0].strip() for l in lines if l.startswith('name ')), None)
    if not name or not any(l == 'hero_area' for l in lines):
        continue
    props = {}
    for l in lines:
        if l.startswith('story_coins'):
            props['true_believer'] = int(l.split()[1])
        elif l.startswith('freeplayonly_abilities'):
            props['abilities'] = sorted({a.lower() for a in l.split()[1:]})
        elif l.startswith('redbrick_extra'):
            props['red_brick'] = l.split('"')[1]
    levels = [l.split('"')[1] for l in lines if l.startswith('level ')]
    entry = dict(area_id=area_id, area=name, name=text[name.upper()], levels=levels,
                 has_peril='has_peril' in lines, minikits='minikit' in lines, **props)
    (story if entry['minikits'] else bonus).append(entry)
assert len(story) == 15 and len(bonus) == 11, (len(story), len(bonus))
for e in story + bonus:
    for a in e['abilities']:
        assert a in LOGIC_ABILITIES, a

# ---- characters ----
coll = json.load(open(os.path.join(S, 'collection.json')))
char_ids = json.load(open(os.path.join(S, 'char_ids.json')))  # read from the game's runtime collection table
DISPLAY_FIXES = {
    'THETHING': 'The Thing',
    'THETHINGFF': 'The Thing (F.F.)',
    'HowardTheDuckSmall': 'Howard the Duck',
    'RocketRaccoonSmall': 'Rocket Raccoon',
}
# Story-area folder names used by after_story_area / area_complete -> area internal name
area_dirs = {}
for e in story + bonus:
    for lv in e['levels']:
        m = re.match(r'(\d+)([A-Za-z]+)', lv)
        if m:
            area_dirs.setdefault(m.group(1) + m.group(2), e['area'])
chars = []
for e in coll:
    if not e['char_file'] or e['char_file'].startswith('vehicles'):
        continue
    if 'do_not_show' in e['flags'] or 'linkedtochar' in e['props'] or e['name'].lower().startswith('custom_'):
        continue
    display = DISPLAY_FIXES.get(e['name'], e['display']) or text.get(e['name'].upper().rstrip('2'))
    if not display:
        print('no display name, skipped:', e['name'])
        continue
    abilities = sorted(LOGIC_ABILITIES[a] for a in LOGIC_ABILITIES if a in (e['abilities'] or []))
    if e['name'].lower() == 'captainamerica':
        abilities = sorted(set(abilities) | {'Shield Throw'})
    p = e['props']
    if 'after_story_area' in p:
        vanilla = 'story ' + p['after_story_area']
    elif 'area_complete' in p:
        vanilla = 'complete ' + p['area_complete']
    elif 'cheat_code_only' in e['flags']:
        vanilla = 'story event'
    elif 'token' in e['flags']:
        vanilla = 'token'
    else:
        vanilla = 'shop'
    chars.append(dict(index=e['index'], game_id=char_ids.get(e['name']), internal=e['name'], name=display, dlc=e['dlc'] or 0,
                      bigfig='bigfig' in e['flags'], price=int(p.get('buy_in_shop', 0)), vanilla=vanilla,
                      abilities=abilities))
names = [c['name'] for c in chars]
dupes = {n for n in names if names.count(n) > 1}
assert not dupes, dupes

# ---- red bricks ----
cheats = [k for k in text if k.startswith('CHEAT_')]
red_bricks = sorted(cheats)

os.makedirs(OUT, exist_ok=True)


def q(s):
    return json.dumps(s, ensure_ascii=False)


with open(os.path.join(OUT, 'levels.py'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('"""Story and bonus levels. Generated from levels/areas.txt and stuff/text/text.csv in the game\'s GAME.DAT,\n'
            'then edited by hand where noted."""\n')
    f.write('from __future__ import annotations\n\nfrom dataclasses import dataclass\n\n\n')
    f.write('@dataclass(frozen=True)\nclass Level:\n'
            '    number: int\n    """1-15 for story levels in story order, 1-11 for bonus levels."""\n'
            '    area_id: int\n    """Index of the area in levels/areas.txt."""\n'
            '    area: str\n    """Internal area name."""\n'
            '    name: str\n'
            '    true_believer_studs: int\n'
            '    freeplay_abilities: tuple[str, ...]\n'
            '    """Abilities the game lists for the area\'s free play (freeplayonly_abilities)."""\n'
            '    minikits: int\n'
            '    red_brick: str | None = None\n'
            '    """The cheat the area\'s Red Brick unlocks (bonus levels only)."""\n\n\n')
    for var, entries, mk in (('STORY_LEVELS', story, 10), ('BONUS_LEVELS', bonus, 0)):
        f.write(f'{var}: tuple[Level, ...] = (\n')
        for n, e in enumerate(entries, 1):
            ab = ', '.join(q(LOGIC_ABILITIES[a]) for a in e['abilities'])
            rb = f', red_brick={q(text[e["red_brick"].upper()])}' if e.get('red_brick') else ''
            f.write(f'    Level({n}, {e["area_id"]}, {q(e["area"])}, {q(e["name"])}, {e["true_believer"]},\n'
                    f'          ({ab}{"," if len(e["abilities"]) == 1 else ""}), {mk}{rb}),\n')
        f.write(')\n\n')

with open(os.path.join(OUT, 'characters.py'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('"""Playable characters. Generated from chars/collection.txt, the character .txt files and their ability\n'
            'definitions in the game\'s .DAT archives, then edited by hand where noted."""\n')
    f.write('from __future__ import annotations\n\nfrom dataclasses import dataclass\n\n\n')
    f.write('@dataclass(frozen=True)\nclass Character:\n'
            '    collection_index: int\n    """Line of the character in chars/collection.txt (DLC packs follow the base list)."""\n'
            '    game_id: int | None\n'
            '    """The game\'s internal character id, which indexes its unlock flags. None where unknown (DLC)."""\n'
            '    internal_name: str\n'
            '    name: str\n'
            '    abilities: frozenset[str]\n'
            '    vanilla_unlock: str\n'
            '    """How the base game unlocks it: "story <area>", "complete <area>", "story event", "token" or "shop"."""\n'
            '    price: int = 0\n'
            '    bigfig: bool = False\n'
            '    dlc: int = 0\n\n\n')
    f.write('def _c(index: int, game_id: int | None, internal: str, name: str, abilities: tuple[str, ...], vanilla: str,\n'
            '       price: int = 0, bigfig: bool = False, dlc: int = 0) -> Character:\n'
            '    return Character(index, game_id, internal, name, frozenset(abilities), vanilla, price, bigfig, dlc)\n\n\n')
    f.write('CHARACTERS: tuple[Character, ...] = (\n')
    for c in chars:
        ab = ', '.join(q(a) for a in c['abilities'])
        extra = ''
        if c['price']:
            extra += f', {c["price"]}'
        if c['bigfig']:
            extra += ', bigfig=True'
        if c['dlc']:
            extra += f', dlc={c["dlc"]}'
        f.write(f'    _c({c["index"]}, {c["game_id"]}, {q(c["internal"])}, {q(c["name"])}, ({ab}{"," if len(c["abilities"]) == 1 else ""}),'
                f' {q(c["vanilla"])}{extra}),\n')
    f.write(')\n')

with open(os.path.join(OUT, 'red_bricks.py'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('"""Red Brick cheats, from the CHEAT_ labels in stuff/text/text.csv."""\n\n')
    f.write('RED_BRICKS: dict[str, str] = {\n')
    for k in red_bricks:
        f.write(f'    {q(k)}: {q(text[k])},\n')
    f.write('}\n')

print(len(story), len(bonus), len(chars), len(red_bricks))
print('characters per ability:')
for a in sorted(LOGIC_ABILITIES.values()):
    print(' ', a, sum(1 for c in chars if a in c['abilities'] and not c['dlc']))
