import sys, os, fnmatch
sys.path.insert(0, os.path.dirname(__file__))
from ttdat import read_index, read_file
game_dir, out_dir, *wanted = sys.argv[1:]
for dat in sorted(os.listdir(game_dir)):
    if not dat.upper().endswith('.DAT'):
        continue
    f, idx = read_index(os.path.join(game_dir, dat))
    for p, e in idx.items():
        if any(fnmatch.fnmatchcase(p, w) for w in wanted):
            data, size, flags = read_file(f, e)
            if flags != 0:
                print('compressed, skipped', dat, p); continue
            dst = os.path.join(out_dir, dat, p)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(data)
            print(dat, p, len(data))
