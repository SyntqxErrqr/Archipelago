"""Record every change to the live game data while someone plays.

usage: watch.py [max_hours]

Writes to lmsh_research/watch/ in the current folder:
- log.txt: time, live offset, old -> new bytes for every change (the play-time float at +0x4514 is skipped)
- snap_<n>.bin: the whole live struct after each burst of changes, plus base.bin at the start
- save_<n>.bin: a copy of each save file the game writes
Stops when the game exits.
"""
import glob
import os
import shutil
import sys
import time

from mem import PROCESS, attach, pymem

GAME_DATA = 0x15ADD78
SIZE = 0x143A0
IGNORE = range(0x4514, 0x4518)
SAVES = r'C:\Program Files (x86)\Steam\userdata\*\249130\remote\savedgames\slot*\*'
OUT = os.path.join(os.getcwd(), 'lmsh_research', 'watch')


def groups(a, b):
    out = []
    for i in range(min(len(a), len(b))):
        if a[i] != b[i] and i not in IGNORE:
            if out and i - out[-1][1] <= 3:
                out[-1][1] = i
            else:
                out.append([i, i])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    deadline = time.time() + float(sys.argv[1] if len(sys.argv) > 1 else 3) * 3600
    while True:
        try:
            pm = attach()
            break
        except Exception:
            if time.time() > deadline:
                return
            time.sleep(2)
    time.sleep(5)  # let the module list settle
    base = pymem.process.module_from_name(pm.process_handle, PROCESS).lpBaseOfDll
    log = open(os.path.join(OUT, 'log.txt'), 'a', encoding='utf-8', buffering=1)
    saves = {p: os.path.getmtime(p) for p in glob.glob(SAVES)}
    pointer, prev, n, saved = None, None, 0, 0
    start = time.time()
    while time.time() < deadline:
        try:
            p = pm.read_uint(base + GAME_DATA)
            data = pm.read_bytes(p, SIZE) if p else None
        except Exception:
            log.write(f'{time.time() - start:8.1f}s game gone, stopping\n')
            break
        stamp = f'{time.time() - start:8.1f}s'
        if p != pointer:
            log.write(f'{stamp} game data at {p:#x}\n')
            pointer, prev = p, data
            if data:
                open(os.path.join(OUT, 'base.bin' if n == 0 else f'reload_{n}.bin'), 'wb').write(data)
        elif data and prev:
            changes = groups(prev, data)
            if changes:
                for s, e in changes:
                    log.write(f'{stamp} {s:#07x} {prev[s:e + 1][:48].hex()} -> {data[s:e + 1][:48].hex()}\n')
                n += 1
                open(os.path.join(OUT, f'snap_{n}.bin'), 'wb').write(data)
                prev = data
        for path in glob.glob(SAVES):
            mtime = os.path.getmtime(path)
            if saves.get(path) != mtime:
                saves[path] = mtime
                saved += 1
                shutil.copy(path, os.path.join(OUT, f'save_{saved}.bin'))
                log.write(f'{stamp} save written: {path} -> save_{saved}.bin\n')
        time.sleep(0.25)
    log.close()


if __name__ == '__main__':
    main()
