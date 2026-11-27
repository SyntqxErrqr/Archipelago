"""Parse LMSH collection.txt + text.csv + resolved abilities into one table."""
import csv, io, json, os, re, shlex, sys

S = sys.argv[1]
G = os.path.join(S, 'gamedata')
rows = list(csv.reader(io.StringIO(open(os.path.join(G, 'GAME.DAT/stuff/text/text.csv'), 'rb').read().decode('utf-8-sig', 'replace'))))
text = {r[0].upper(): r[3] for r in rows[1:] if len(r) > 3}
ab = json.load(open(os.path.join(S, 'chars_abilities.json')))['chars']


def parse(path, dlc):
    out = []
    for line in open(path, encoding='latin1'):
        line = line.split('//')[0].strip()
        if not line.lower().startswith('collect'):
            continue
        # some DLC lines run two entries together
        for chunk in re.split(r'(?i)(?=collect\s+")', line):
            chunk = chunk.strip()
            if not chunk:
                continue
            toks = shlex.split(chunk, posix=True)
            name = toks[1]
            props = {}
            flags = set()
            i = 2
            while i < len(toks):
                t = toks[i].lower()
                if t in ('buy_in_shop', 'cat', 'after_story_area', 'area_complete', 'cheat_code', 'linkedtochar'):
                    props[t] = toks[i + 1]
                    i += 2
                else:
                    flags.add(t)
                    i += 1
            c = ab.get(name.lower())
            out.append({
                'name': name,
                'display': text.get(name.upper()),
                'dlc': dlc,
                'props': props,
                'flags': sorted(flags),
                'char_file': c['path'] if c else None,
                'abilities': c['abilities'] if c else None,
            })
    return out


entries = parse(os.path.join(G, 'GAME.DAT/chars/collection.txt'), None)
entries += parse(os.path.join(G, 'GAME2.DAT/__dlc1__/chars/dlccollection0.txt'), 1)
entries += parse(os.path.join(G, 'GAME2.DAT/__dlc2__/chars/dlccollection1.txt'), 2)
for i, e in enumerate(entries):
    e['index'] = i
json.dump(entries, open(os.path.join(S, 'collection.json'), 'w'), indent=1)
kinds = {}
for e in entries:
    k = 'vehicle' if e['char_file'] and e['char_file'].startswith('vehicles') else ('char' if e['char_file'] else 'nofile')
    kinds.setdefault(k, []).append(e['name'])
for k, v in kinds.items():
    print(k, len(v), v[:15])
print(len(entries))
