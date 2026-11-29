"""
Teleport player 1 (positions are world positions, as in the .giz files): teleport.py x y z [seconds to keep writing]
| teleport.py (print the position). Leaving an area and coming back reloads its pickups.
"""
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mem import PROCESS, attach, pymem  # noqa: E402

PLAYER_1, POSITION = 0x15B0884, 0x70

pm = attach()
base = pymem.process.module_from_name(pm.process_handle, PROCESS).lpBaseOfDll
player = pm.read_uint(base + PLAYER_1)


def position():
    return tuple(round(v, 2) for v in struct.unpack('<3f', pm.read_bytes(player + POSITION, 12)))


print('player at', position())
if len(sys.argv) >= 4:
    target = struct.pack('<3f', *(float(v) for v in sys.argv[1:4]))
    end = time.time() + (float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
    while time.time() < end:  # keep writing for a moment so physics doesn't undo it
        pm.write_bytes(player + POSITION, target, 12)
        time.sleep(0.02)
    time.sleep(1.0)
    print('now at', position())
