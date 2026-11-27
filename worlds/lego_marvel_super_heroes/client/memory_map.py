"""
Addresses in LEGOMARVEL.exe, Steam build 329428 (32-bit, ASLR: module-relative unless noted).

Game data
---------
[GAME_DATA] points at the live game data: the same layout as the save file's body, shifted by GAME_DATA_TO_SAVE
(save offset = live offset + 0x10). The save file is an "HMGR" container: a 0x2028-byte header, then the body.
The game copies the live data into the save buffer ([[SAVE_MANAGER]+SAVE_DATA]) only when it saves (level end).

Verified in game (2026-11-26):
- WALLET (live + 0x44F8, u64): banked studs. Stays written. While in a level the HUD shows only the level's studs
  (LEVEL_STUDS), which are banked at level end by the routine at exe+0x7E1070 (its caller at exe+0x51809 passes
  [GAME_DATA]+0x44F8).
- Character unlocks: a bitfield at live + CHAR_UNLOCK_BITS and a byte array at live + CHAR_UNLOCK_BYTES, both indexed
  by the game's internal character id (data/characters.py game_id). Entering a code sets both; clearing both makes
  the game treat the character as locked again (re-entering its code says "Unlocked" again).
  Internal ids come from the runtime collection table: 48-byte entries, u16 id then u16 chars/collection.txt line.
  A new game already has the customisable slots (ids 262-271, 277-286) and some vehicles (724+) set.
- LEVEL_STUDS: the level's stud count shown on the HUD (u64). Written by the game from its own tally, so writing it
  does nothing lasting.
- PLAYER_1 -> +PLAYER_POSITION: player one's position (3 floats, all zero during cutscenes).
- CHEATS -> +CHEATS_ACTIVE: 64-bit mask of active Red Brick cheats; the stud pickup routine checks bits 0x4/0x8/...
  for the stud multipliers.

Not found yet (need a finished level to diff): level completion, True Believer, Stan Lee and minikit flags, Red Brick
collected/bought flags, the current area, and a way to keep a level from starting.
"""

EXE_NAME = "LEGOMARVEL.exe"
EXE_SIZE = 27_450_200
"""Size of the Steam build's exe in bytes, used to refuse other builds."""

GAME_DATA = 0x15ADD78
GAME_DATA_TO_SAVE = 0x10
WALLET = 0x44F8
CHAR_UNLOCK_BITS = 0x13DEC
CHAR_UNLOCK_BYTES = 0x13E6C
ALWAYS_UNLOCKED_ID = 262
"""Custom character slot 1: unlocked in every save, so a set bit means the game data is loaded."""

SAVE_MANAGER = 0x141ED3C
SAVE_DATA = 0x38
SAVE_DATA_SIZE = 0x159F4

LEVEL_STUDS = 0x15AD878
PLAYER_1 = 0x15B0884
PLAYER_POSITION = 0x70
CHEATS = 0x10F9FB0
CHEATS_ACTIVE = 0x10
