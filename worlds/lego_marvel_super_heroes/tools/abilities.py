import os, re, sys, json, collections

root = sys.argv[1]


def files(sub):
    for dat in os.listdir(root):
        d = os.path.join(root, dat, sub)
        if os.path.isdir(d):
            for dp, _, fs in os.walk(d):
                for f in fs:
                    yield os.path.join(dp, f).replace(os.sep, '/')


# ability graph: ability -> sub abilities
graph = collections.defaultdict(set)
for p in files('chars/abilities'):
    cur = None
    for l in open(p, encoding='latin1'):
        l = re.split(r'//|;', l)[0].strip()
        m = re.match(r'(?i)ability_start\s+"([^"]+)"', l)
        if m:
            cur = m.group(1).lower()
            graph.setdefault(cur, set())
            continue
        if re.match(r'(?i)ability_end', l):
            cur = None
            continue
        m = re.match(r'(?i)subability(?:_start)?\s+"?([\w\-]+)"?', l)
        if m and cur:
            graph[cur].add(m.group(1).lower())


def closure(a, seen=None):
    seen = seen if seen is not None else set()
    if a in seen:
        return seen
    seen.add(a)
    for s in graph.get(a, ()):
        closure(s, seen)
    return seen


char_files = {}
for p in files('chars'):
    if not p.endswith('.txt') or '/chars/abilities/' in p:
        continue
    rel = p.split('/chars/', 1)[1]
    if rel.count('/') < 2:
        continue
    char_files[os.path.basename(p)[:-4].lower()] = (p, rel)


def read_char(name, seen=None):
    seen = seen if seen is not None else set()
    ab, fl = set(), set()
    if name in seen or name not in char_files:
        return ab, fl
    seen.add(name)
    for l in open(char_files[name][0], encoding='latin1'):
        l = l.split('//')[0].strip()
        if not l:
            continue
        m = re.match(r'(?i)txt_file\s+"([^"]+)"', l)
        if m:
            inc = os.path.basename(m.group(1).replace('\\', '/')).lower()
            if inc.endswith('.txt'):
                inc = inc[:-4]
            a2, f2 = read_char(inc, seen)
            ab |= a2
            fl |= f2
            continue
        m = re.match(r'(?i)ability\s+"?([\w\-]+)"?', l)
        if m:
            ab |= closure(m.group(1).lower())
        else:
            fl.add(re.split(r'[\s=]', l)[0].lower())
    return ab, fl


chars = {}
for name, (p, rel) in char_files.items():
    ab, fl = read_char(name)
    chars[name] = {'path': rel, 'abilities': sorted(ab), 'flags': sorted(fl)}

json.dump({'graph': {k: sorted(v) for k, v in graph.items()}, 'chars': chars}, open(sys.argv[2], 'w'), indent=0)

if __name__ == '__main__' and len(sys.argv) > 3:
    for a in sys.argv[3].split(','):
        w = [n for n, c in chars.items() if a in c['abilities'] or a in c['flags']]
        print(a, len(w), w[:12])
