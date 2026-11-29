"""Match every GizmoPickup name in the extracted .giz files to the world's characters.

usage: tokenmap.py <dir with gamedata/ from extract.py>  (writes char_pickups.json in the current folder)
"""
import collections
import glob
import json
import os
import re
import struct
import sys
import types

S = sys.argv[1]
pkg = types.ModuleType('lmsh')
pkg.__path__ = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]  # the world folder
sys.modules['lmsh'] = pkg
from lmsh.data.characters import CHARACTERS  # noqa: E402

by_internal = {c.internal_name.lower(): c for c in CHARACTERS}
token_chars = [c for c in CHARACTERS if c.vanilla_unlock == 'token']
found = collections.defaultdict(list)
root = os.path.join(S, 'gamedata')
for f in glob.glob(os.path.join(root, '**', '*.giz'), recursive=True):
    rel = os.path.relpath(f, root).replace(os.sep, '/')
    d = open(f, 'rb').read()
    for m in re.finditer(rb'GizmoPickup', d):
        i = m.start()
        for k in range(i + 12, min(len(d) - 2, i + 0x4000)):
            if d[k:k + 5] == b'Gizmo':
                break
            ln = d[k]
            if 3 <= ln < 40 and k + ln + 12 <= len(d) and d[k + ln] == 0:
                s = d[k + 1:k + ln]
                if re.fullmatch(rb'[A-Za-z0-9_\-]+', s) and s.decode().lower() in by_internal:
                    x, y, z = struct.unpack_from('<3f', d, k + ln + 1)
                    found[s.decode().lower()].append((rel.split('/', 1)[1], round(x, 1), round(y, 1), round(z, 1)))
print('token chars', len(token_chars), 'with a pickup found:',
      sum(1 for c in token_chars if c.internal_name.lower() in found))
print('non-token chars with pickups:', [(n, by_internal[n].vanilla_unlock) for n in found
                                         if by_internal[n].vanilla_unlock != 'token'])
missing = [c.internal_name for c in token_chars if c.internal_name.lower() not in found]
print('token chars without pickup:', len(missing), missing)
json.dump(dict(found), open('char_pickups.json', 'w'), indent=0)
where = collections.Counter('/'.join(v[0][0].split('/')[:3]) for v in found.values())
print(where.most_common(25))
