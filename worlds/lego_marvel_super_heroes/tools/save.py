"""Snapshot / diff the live save block of LEGOMARVEL.exe.

save.py snap <name>          write saves/<name>.bin
save.py diff <a> <b>         diff two snapshots (names or 'live')
save.py map <name>           list non-zero runs
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAVES = os.path.join(os.getcwd(), 'lmsh_research', 'saves')
SAVE_PTR = 0x141ED3C
SAVE_SIZE = 0x159F4


def live():
    sys.path.insert(0, HERE)
    from mem import attach, pymem, PROCESS
    pm = attach()
    base = pymem.process.module_from_name(pm.process_handle, PROCESS).lpBaseOfDll
    mgr = pm.read_uint(base + SAVE_PTR)
    save = pm.read_uint(mgr + 0x38)
    return pm.read_bytes(save, SAVE_SIZE), save


def load(name):
    if name == 'live':
        return live()[0]
    return open(os.path.join(SAVES, name + '.bin'), 'rb').read()


def runs(d, gap=4):
    out = []
    start = None
    last = None
    for i, b in enumerate(d):
        if b:
            if start is None:
                start = i
            last = i
        elif start is not None and i - last > gap:
            out.append((start, last + 1))
            start = None
    if start is not None:
        out.append((start, last + 1))
    return out


def main():
    cmd = sys.argv[1]
    if cmd == 'snap':
        d, addr = live()
        os.makedirs(SAVES, exist_ok=True)
        open(os.path.join(SAVES, sys.argv[2] + '.bin'), 'wb').write(d)
        print(f'saved {len(d)} bytes from {addr:#x}')
    elif cmd == 'diff':
        a, b = load(sys.argv[2]), load(sys.argv[3])
        diff = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
        groups = []
        for i in diff:
            if groups and i - groups[-1][1] <= 4:
                groups[-1][1] = i
            else:
                groups.append([i, i])
        for s, e in groups:
            print(f'{s:#07x}  {a[s:e + 1].hex()} -> {b[s:e + 1].hex()}')
        print(len(groups), 'groups')
    elif cmd == 'map':
        d = load(sys.argv[2])
        for s, e in runs(d):
            print(f'{s:#07x}-{e:#07x} ({e - s:5d})  {d[s:min(e, s + 48)].hex()}')


if __name__ == '__main__':
    main()
