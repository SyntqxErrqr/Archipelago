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

- Area records (verified 2026-11-27 by finishing Sand Central Station with True Believer and Stan Lee): AREA_RECORDS
  holds 0x18-byte records, one per area, indexed by the area's line in levels/areas.txt minus one (story level 1,
  areas.txt index 17, is at live + 0x3E9C). Fields:
    +0x00  story completed (non-zero)
    +0x03  minikits collected, a count (verified: 1 after collecting one in Times Square Off; the game clamps it
           to 10 at exe+0x512F4 and copies it to/from the in-level counter at exe+0x5596F / exe+0xC7375)
    +0x05  bit 0x40: the area has been entered (set by the level loader at exe+0x9BF605 as a level starts, seen for
           Exploratory Laboratory when the story moved into it; not a gate)
    +0x06  bit 0x20: True Believer; bit 0x80: Stan Lee rescued.
  The Stan Lee bit was identified from the completion-% routine (exe+0x862DE9 tests +6 & 0x80 only for areas whose
  definition has the has_peril flag, which the areas.txt parser at exe+0x907464 stores as bit 0x01 of +0x27D).
  The low nibble of +0x06 (read at exe+0x8628EE) is something else, not minikits.
  Story level records also hold a float 600.0 at +0x10. Bonus-level records follow the same indexing but are untested.
- Characters: completing a level sets the unlock bit + byte for characters it gives you (Hulk, Spider-Man, ...) and
  only the bit for characters it makes buyable (Sandman, Roxxon Guard after level 1): the bitfield means "available",
  the byte array "owned". Story-event characters arrive as the next story section starts (Black Widow, id 81, and
  Hawkeye, id 87, as the story moved from Times Square Off to Exploratory Laboratory). Finishing Exploratory
  Laboratory (2026-11-28) gave Venom (id 96, bit + byte) and made Symbiote Scientist (Hazmat) buyable (id 223, bit
  only), as data/characters.py says; about a second later the game cleared and set those flags again. Wolverine and
  Tony Stark (Underwear) ("story 4TheRaft") were not set by the start of Rock up at the Lock up.
- Counters next to the wallet: u16 at live + 0x4502 is the gold brick count (5 -> 7 for finishing Exploratory
  Laboratory with True Believer), byte at live + 0x450A the number of story levels completed, and u16 at
  live + 0x4500 went 33 -> 46 at the same moment (perhaps completion points; not used).
- Story progress checkpoints seem to live in bitfields around live + 0x1435C..0x1436F (they change as hub cutscenes
  play and level checkpoints are reached); not decoded.
- Live + 0x2C holds 300 records of 0x34 bytes that end where AREA_RECORDS start (+0x2C of each is 0xFFFFFFFF).
  Bit 0x04 of a record's +0x26 gets set one record at a time during story levels and in the hub; probably hub events
  (quests, tokens, races), but the records don't follow the order of the hub sub-levels in areas.txt. Not decoded.

Not found yet: Red Brick collected/bought flags, the current area, and a way to keep a level from starting.
"""

EXE_NAME = "LEGOMARVEL.exe"
EXE_SIZE = 27_450_200
"""Size of the Steam build's exe in bytes, used to refuse other builds."""

GAME_DATA = 0x15ADD78
GAME_DATA_TO_SAVE = 0x10
WALLET = 0x44F8
CHAR_UNLOCK_BITS = 0x13DEC
CHAR_UNLOCK_BYTES = 0x13E6C
AREA_RECORDS = 0x3D1C
AREA_RECORD_SIZE = 0x18
RECORD_STORY_COMPLETE = 0x00
RECORD_MINIKITS = 0x03
RECORD_ENTERED = 0x05
FLAG_ENTERED = 0x40
RECORD_FLAGS = 0x06
FLAG_TRUE_BELIEVER = 0x20
FLAG_STAN_LEE = 0x80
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
