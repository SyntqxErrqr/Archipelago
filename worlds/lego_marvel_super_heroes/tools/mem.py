"""Memory exploration helpers for LEGOMARVEL.exe (32-bit)."""
import ctypes
import ctypes.wintypes as wt
import struct
import sys

import pymem

PROCESS = 'LEGOMARVEL.exe'
MEM_COMMIT = 0x1000
PAGE_GUARD = 0x100
PAGE_NOACCESS = 0x01
READABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80}


class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p), ('AllocationProtect', wt.DWORD),
                ('PartitionId', wt.WORD), ('RegionSize', ctypes.c_size_t), ('State', wt.DWORD), ('Protect', wt.DWORD),
                ('Type', wt.DWORD)]


def attach():
    pm = pymem.Pymem(PROCESS)
    return pm


def regions(pm, include_image=True):
    k32 = ctypes.windll.kernel32
    k32.VirtualQueryEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
    addr = 0
    mbi = MBI()
    while addr < 0x7FFF0000:
        if not k32.VirtualQueryEx(pm.process_handle, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
            break
        base = mbi.BaseAddress or 0
        size = mbi.RegionSize
        if mbi.State == MEM_COMMIT and (mbi.Protect & 0xFF) in READABLE and not (mbi.Protect & PAGE_GUARD):
            if include_image or mbi.Type != 0x1000000:
                yield base, size, mbi.Type
        addr = base + size


def read_region(pm, base, size):
    try:
        return pm.read_bytes(base, size)
    except Exception:
        return None


def snapshot(pm, include_image=True, max_region=64 * 1024 * 1024):
    out = []
    for base, size, typ in regions(pm, include_image):
        if size > max_region:
            continue
        data = read_region(pm, base, size)
        if data is not None:
            out.append((base, data))
    return out


def find_all(snap, needle):
    hits = []
    for base, data in snap:
        i = data.find(needle)
        while i != -1:
            hits.append(base + i)
            i = data.find(needle, i + 1)
    return hits


def u32(pm, a):
    return pm.read_uint(a)


def dump(pm, a, n=256):
    d = pm.read_bytes(a, n)
    for i in range(0, n, 16):
        row = d[i:i + 16]
        print(f'{a + i:08x}  ' + ' '.join(f'{b:02x}' for b in row) + '  ' +
              ''.join(chr(b) if 32 <= b < 127 else '.' for b in row))
