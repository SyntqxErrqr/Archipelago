"""Live game-data struct at [LEGOMARVEL.exe+0x15ADD78] (save body offset = live offset + 0x10).

live.py snap <name> | diff <a> <b> | show <name|live> <offset> [len]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAVES = os.path.join(os.getcwd(), 'lmsh_research', 'saves')
LIVE_PTR = 0x15ADD78
SIZE = 0x143A0


def read_live():
    sys.path.insert(0, HERE)
    from mem import attach, pymem, PROCESS
    pm = attach()
    B = pymem.process.module_from_name(pm.process_handle, PROCESS).lpBaseOfDll
    p = pm.read_uint(B + LIVE_PTR)
    return pm.read_bytes(p, SIZE), p


def load(n):
    return read_live()[0] if n == 'live' else open(os.path.join(SAVES, 'L_' + n + '.bin'), 'rb').read()


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'snap':
        d, p = read_live()
        os.makedirs(SAVES, exist_ok=True)
        open(os.path.join(SAVES, 'L_' + sys.argv[2] + '.bin'), 'wb').write(d)
        print(f'live struct at {p:#x} saved as {sys.argv[2]}')
    elif cmd == 'diff':
        a, b = load(sys.argv[2]), load(sys.argv[3])
        groups = []
        for i in range(min(len(a), len(b))):
            if a[i] != b[i]:
                if groups and i - groups[-1][1] <= 2:
                    groups[-1][1] = i
                else:
                    groups.append([i, i])
        for s, e in groups:
            print(f'{s:#07x}  {a[s:e + 1].hex()} -> {b[s:e + 1].hex()}')
        print(len(groups), 'groups')
    elif cmd == 'show':
        d = load(sys.argv[2])
        off = int(sys.argv[3], 0)
        n = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0x40
        for i in range(off, off + n, 16):
            print(f'{i:#07x}  ' + ' '.join(f'{x:02x}' for x in d[i:i + 16]))
