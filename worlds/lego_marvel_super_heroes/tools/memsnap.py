"""Whole-process snapshots of LEGOMARVEL.exe for change hunting.

memsnap.py snap <name>                     private + mapped regions, and the exe's writable data
memsnap.py diff <noise_a> <noise_b> <a> <b> [--size N] [--max M]
    addresses that changed a->b but not noise_a->noise_b (pass '-' '-' to skip the noise filter)
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(os.getcwd(), 'lmsh_research', 'memsnaps')


def snap(name):
    sys.path.insert(0, HERE)
    from mem import attach, regions, read_region, pymem, PROCESS
    pm = attach()
    mod = pymem.process.module_from_name(pm.process_handle, PROCESS)
    B, E = mod.lpBaseOfDll, mod.lpBaseOfDll + mod.SizeOfImage
    os.makedirs(DIR, exist_ok=True)
    index = []
    with open(os.path.join(DIR, name + '.bin'), 'wb') as f:
        off = 0
        for base, size, typ in regions(pm):
            if typ == 0x1000000 and not (B <= base < E):
                continue  # other modules
            if B <= base < B + 0xBE5000:
                continue  # exe headers/.text/.rdata
            data = read_region(pm, base, size)
            if data is None:
                continue
            f.write(data)
            index.append((base, len(data), off))
            off += len(data)
    json.dump({'regions': index, 'exe_base': B}, open(os.path.join(DIR, name + '.json'), 'w'))
    print(f'{name}: {len(index)} regions, {off // 1024 // 1024} MB, exe base {B:#x}')


def load(name):
    meta = json.load(open(os.path.join(DIR, name + '.json')))
    data = np.memmap(os.path.join(DIR, name + '.bin'), dtype=np.uint8, mode='r')
    return {base: (data[off:off + size]) for base, size, off in meta['regions']}, meta['exe_base']


def changed(a, b):
    out = {}
    for base, da in a.items():
        db = b.get(base)
        if db is None or len(db) != len(da):
            continue
        idx = np.nonzero(da != db)[0]
        if len(idx):
            out[base] = idx
    return out


def diff(na, nb, a_name, b_name, size=1, max_out=200):
    a, B = load(a_name)
    b, _ = load(b_name)
    ch = changed(a, b)
    noise = {}
    if na != '-':
        noise = changed(load(na)[0], load(nb)[0])
    rows = []
    for base, idx in ch.items():
        if base in noise:
            idx = np.setdiff1d(idx, noise[base])
        for i in idx:
            rows.append((base + int(i), int(a[base][i]), int(b[base][i]), base))
    # collapse into runs
    runs = []
    for addr, va, vb, base in sorted(rows):
        if runs and addr - runs[-1][1] <= 3:
            runs[-1][1] = addr
        else:
            runs.append([addr, addr, base])
    print(len(rows), 'bytes changed in', len(runs), 'runs')
    for s, e, base in runs[:max_out]:
        o = s - base
        ba = bytes(a[base][o:o + (e - s + 1)]).hex()
        bb = bytes(b[base][o:o + (e - s + 1)]).hex()
        tag = f' exe+{s - B:x}' if B <= s < B + 0x2000000 else ''
        print(f'{s:#010x}{tag}  {ba} -> {bb}')


def stable(b1, b2, a1, a2, max_out=200, only_exe=False):
    """Bytes equal in b1/b2 (before) and in a1/a2 (after) but different before vs after."""
    s = [load(n) for n in (b1, b2, a1, a2)]
    B = s[0][1]
    rows = []
    for base, d1 in s[0][0].items():
        others = [x[0].get(base) for x in s[1:]]
        if any(o is None or len(o) != len(d1) for o in others):
            continue
        d2, e1, e2 = others
        m = (d1 == d2) & (e1 == e2) & (d2 != e1)
        idx = np.nonzero(m)[0]
        for i in idx:
            rows.append((base + int(i), base))
    runs = []
    for addr, base in sorted(rows):
        if runs and addr - runs[-1][1] <= 3:
            runs[-1][1] = addr
        else:
            runs.append([addr, addr, base])
    print(len(rows), 'stable bytes changed in', len(runs), 'runs')
    shown = 0
    for st, en, base in runs:
        if only_exe and not (B <= st < B + 0x2000000):
            continue
        o = st - base
        before = bytes(s[1][0][base][o:o + en - st + 1]).hex()
        after = bytes(s[2][0][base][o:o + en - st + 1]).hex()
        tag = f' exe+{st - B:x}' if B <= st < B + 0x2000000 else ''
        print(f'{st:#010x}{tag}  {before} -> {after}')
        shown += 1
        if shown >= max_out:
            break


if __name__ == '__main__':
    if sys.argv[1] == 'stable':
        args = [x for x in sys.argv[2:] if not x.startswith('--')]
        mx = next((int(x.split('=')[1]) for x in sys.argv[2:] if x.startswith('--max=')), 200)
        stable(*args[:4], max_out=mx, only_exe='--exe' in sys.argv)
    elif sys.argv[1] == 'snap':
        snap(sys.argv[2])
    elif sys.argv[1] == 'diff':
        args = [x for x in sys.argv[2:] if not x.startswith('--')]
        max_out = 200
        for x in sys.argv[2:]:
            if x.startswith('--max='):
                max_out = int(x.split('=')[1])
        diff(*args[:4], max_out=max_out)
