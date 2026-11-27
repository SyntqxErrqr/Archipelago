"""Dump the game's internal character ids from its runtime collection table (game must be running).

usage: dump_char_ids.py <collection.json> <out char_ids.json>

The table has one 48-byte entry per chars/collection.txt line: u16 internal id, u16 line number, ..., u32 price at +8,
the cheat code at +16. It is found by looking for Iron Man (Heartbreaker) (id 102, line 1) followed 11 entries later
by Spider-Man (F.F.) (id 188, line 12).
"""
import json
import struct
import sys

from mem import attach, find_all, snapshot

STRIDE = 48


def main() -> None:
    collection = json.load(open(sys.argv[1]))
    pm = attach()
    first = struct.pack('<HH', 102, 1)
    for address in find_all(snapshot(pm), first):
        if pm.read_bytes(address + 11 * STRIDE, 4) == struct.pack('<HH', 188, 12):
            table = address - STRIDE
            break
    else:
        raise SystemExit('collection table not found')
    ids = {}
    for line in range(len(collection)):
        game_id, index = struct.unpack('<HH', pm.read_bytes(table + line * STRIDE, 4))
        if index != line:
            break
        ids[collection[line]['name']] = game_id
    json.dump(ids, open(sys.argv[2], 'w'), indent=0)
    print(f'{len(ids)} ids from the table at {table:#x}')


if __name__ == '__main__':
    main()
