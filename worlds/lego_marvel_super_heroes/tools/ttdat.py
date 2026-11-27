"""Minimal reader for TT Games .DAT archives (info type -5, as used by LEGO Marvel Super Heroes)."""
import struct, sys, os

def read_index(path):
    f = open(path, 'rb')
    info_off, info_size = struct.unpack('<II', f.read(8))
    f.seek(info_off)
    t, n = struct.unpack('<iI', f.read(8))
    assert t == -5, t
    files = [struct.unpack('<IIII', f.read(16)) for _ in range(n)]
    nn, = struct.unpack('<I', f.read(4))
    ents = [struct.unpack('<hhII', f.read(12)) for _ in range(nn)]
    sz, = struct.unpack('<I', f.read(4))
    strs = f.read(sz)
    def s(o): return strs[o:strs.index(b'\0', o)].decode('latin1')
    parent = [0] * nn
    path = [''] * nn
    out = {}
    for i, (nxt, prev, off, _) in enumerate(ents):
        if i == 0:
            continue
        parent[i] = parent[prev] if prev else i - 1
        p = path[parent[i]]
        path[i] = (p + '/' if p else '') + s(off)
        if nxt <= 0:
            out[path[i]] = files[-nxt]
    return f, out

def read_file(f, ent):
    off, zsize, size, flags = ent
    f.seek(off << 8)
    return f.read(zsize), size, flags

if __name__ == '__main__':
    f, idx = read_index(sys.argv[1])
    for p, e in sorted(idx.items()):
        print(f'{p}\t{e[1]}\t{e[2]}\t{e[3]}')
