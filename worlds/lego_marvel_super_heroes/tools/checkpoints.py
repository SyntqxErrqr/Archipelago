"""
The hub's story checkpoints (see client/memory_map.py, "Hub checkpoints"), with the game running and a save loaded.

usage:
  checkpoints.py list                 every checkpoint and its state
  checkpoints.py set Name=value ...   write states (0 inactive, 1 active / played, 2 complete for story levels)
  checkpoints.py skip-story           mark story levels 4-15 complete, as if the story had been played through

skip-story also marks those levels complete in their area records. Afterwards leave the level you are in with
"Return to New York City" (or load the hub some other way) and the game saves the new state. It doesn't give the
characters the story would have unlocked. Back up the save first.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mem import PROCESS, attach, read_region, regions, pymem  # noqa: E402

GAME_DATA, AREA_RECORDS, AREA_RECORD_SIZE, LEVELS_DONE = 0x15ADD78, 0x3D1C, 0x18, 0x450A
NAME, STATE, NEXT, PREV = 0x18, 0x3C, 0x4, 0x8
ANCHOR = b'UnlockedDeadPool\0'

STORY = ['GrandCentral', 'BaxterBuilding', 'Oscorp', 'TheRaft', 'StarkTower', 'HydraBase', 'Asgard', 'XMansion',
         'CastleVonDoom', 'DoomTanker', 'NYPowerPlant', 'AsteroidMIsland', 'AsteroidMSpace', 'AsteroidMDrDoom',
         'GalactusMidtro', 'Galactus']
INTRO_CAMS = ['OscIntroCam', 'RaftIntroCam', 'StarkIntroCam', 'HydraIntroCam', 'AsgardIntroCam', 'XManIntroCam',
              'LatvIntroCam', 'DoomTIntroCam', 'NYPPlantIntroCam', 'AMSpaceIntroCam', 'HeliIntroCam']
STORY_AREA_IDS = range(17, 32)  # areas.txt indices of story levels 1-15


def find_nodes(pm):
    """{name: node address}, found from the name of one checkpoint and the list's links."""
    for base, size, _ in regions(pm, include_image=False):
        buf = read_region(pm, base, size)
        if not buf:
            continue
        i = buf.find(ANCHOR)
        while i != -1:
            node = base + i - NAME
            marker = pm.read_uint(node)
            nxt, prev = pm.read_uint(node + NEXT), pm.read_uint(node + PREV)
            if nxt and prev and pm.read_uint(nxt) == marker and pm.read_uint(prev) == marker:
                return walk(pm, node, marker)
            i = buf.find(ANCHOR, i + 1)
    raise SystemExit('checkpoints not found; is a save loaded?')


def walk(pm, node, marker):
    while (prev := pm.read_uint(node + PREV)) and pm.read_uint(prev) == marker:
        node = prev
    nodes = {}
    while node and pm.read_uint(node) == marker:
        nodes[pm.read_bytes(node + NAME, 0x20).split(b'\0')[0].decode('latin1')] = node
        node = pm.read_uint(node + NEXT)
    return nodes


def state(pm, node):
    return struct.unpack('<f', pm.read_bytes(node + STATE, 4))[0]


def set_state(pm, node, value):
    pm.write_bytes(node + STATE, struct.pack('<f', float(value)), 4)


def main():
    pm = attach()
    nodes = find_nodes(pm)
    command = sys.argv[1] if len(sys.argv) > 1 else 'list'
    if command == 'list':
        for name, node in nodes.items():
            print(f'{name:24} {state(pm, node):g}')
    elif command == 'set':
        for arg in sys.argv[2:]:
            name, _, value = arg.partition('=')
            set_state(pm, nodes[name], value)
            print(f'{name} = {state(pm, nodes[name]):g}')
    elif command == 'skip-story':
        for name in STORY:
            set_state(pm, nodes[name], 2)
        for name in INTRO_CAMS:
            set_state(pm, nodes[name], 1)
        base = pymem.process.module_from_name(pm.process_handle, PROCESS).lpBaseOfDll
        live = pm.read_uint(base + GAME_DATA)
        for area_id in STORY_AREA_IDS:
            record = live + AREA_RECORDS + (area_id - 1) * AREA_RECORD_SIZE
            pm.write_uchar(record, 1)
            pm.write_uchar(record + 5, pm.read_uchar(record + 5) | 0x40)
        pm.write_uchar(live + LEVELS_DONE, len(STORY_AREA_IDS))
        print('Story marked complete. Leave the current level ("Return to New York City") to load the hub.')
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
