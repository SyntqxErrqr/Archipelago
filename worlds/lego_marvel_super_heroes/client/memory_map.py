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
  Story level records also hold a float 600.0 at +0x10. Bonus-level records use the same indexing (the cheat table's
  area indices point at them); their completion and True Believer fields haven't been seen set in game yet.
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
- Bits around live + 0x1435C..0x1436F change as cutscenes play and level checkpoints are reached; not decoded.
- Live + 0x28 ([exe+0x15AFC88]) holds 300 records of 0x34 bytes that end where AREA_RECORDS start. Bit 0x04 of a
  record's +0x2A gets set one record at a time during story levels and in the hub; the cheat code at exe+0x79BDFB
  treats bit 0x10 of +0x2A as "done". Probably hub events (quests, tokens, races), but the records don't follow the
  order of the hub sub-levels in areas.txt. Not decoded.

Red Bricks (verified 2026-11-29 in the pause screen's Extras list):
- The cheat table is at [CHEATS]+0: 15 entries of 0x18 bytes (+0 name struct, +4 price, +8 code, +0xF area record
  index or -1, +0x10 hub record index or -1, +0x17 bonus level number - 1). data/red_bricks.py lists them.
- A cheat is on sale (exe+0x79BDB0) when its area record has bit FLAG_RED_BRICK_FOUND (0x02) at +0x05: the Red Brick
  of that bonus level was found. Setting the bit by hand turned "Red Brick 1: Locked" into "Studs x4: Available to
  Buy". Cheats with no area (Studs x2, Disguises, Festive Hats, Extra Hearts) are on sale from the start.
- RED_BRICKS_BOUGHT (live + 0x44C4, u32): bit n = cheat n bought. Setting bit 1 turned the entry into "Studs x4: Off",
  which the player can switch on. The hub script's GetAllRedBricksCollected (exe+0xDA3C0) unlocks Deadpool when all
  15 bits are set. CHEATS+0x2C points here, CHEATS+0x3C at live + 0x44B8 (not decoded).

Hub checkpoints (verified 2026-11-29):
- The hub scripts' GetCheckPoint/SetCheckPoint names (BaxterBuilding, OscIntroCam, GBDTheRaft, CharToken07, ...) are
  heap nodes in a linked list, not in the live game data: +0x4 next, +0x8 prev, +0x18 name (char[0x20]), +0x3C state
  as a float (an index into the checkpoint's states). Story levels use 0 inactive, 1 active, 2 complete; intro cams
  0/1 = not played/played. There are 253 of them. The save keeps them after the live data as (name hash, float) pairs.
- Writing 2.0 into TheRaft .. Galactus (plus 1.0 into the intro cams) and setting those levels' area records, then
  leaving the level with "Return to New York City", loaded the hub in its after-the-story state, and the game saved
  that. tools/skip_story.py does this.

Character tokens (verified 2026-11-29): a token is a GizmoPickup named after its character in a hub sub-level's .giz
(token quests, character missions, bonus-level interiors, ...; data/tokens.py). Collecting the Leader's token
(chartoken23, teleported onto at (-60.4, 2.4, 62.0)) set only the Leader's "available" bit (id 95), nothing else in the
live data or the hub records. Clearing that bit brought the token back, so the bit is the token's collected state.
Setting "owned" with "available" clear makes a character playable (picked the Leader from the character grid that way).
The token is hidden while its character is owned (owned set, available clear: no token; owned cleared: it was there
and collecting it set the bit).
Most tokens only appear after their challenge (combo hits, destroying objects, a race, ...).
- Player 1's position (PLAYER_1 -> +PLAYER_POSITION) can be written to teleport; .giz positions are world positions.
- The hub's 300 records (live + 0x28) are the levels.txt levels with force_autotest, in file order (CharToken01 is
  record 213). Bit 0x04 of +0x2A gets set when the player first enters the sub-level. Their first 10 dwords hold FNV
  hashes of collected pickups (exe+0x7A5AC0 stores them, exe+0x804EB0 hides pickups already listed), but token
  pickups don't use them.

Not found yet: the current area, and a way to keep a level from starting.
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
FLAG_RED_BRICK_FOUND = 0x02
"""In RECORD_ENTERED's byte of a bonus level's record: its Red Brick was found."""
RECORD_FLAGS = 0x06
FLAG_TRUE_BELIEVER = 0x20
FLAG_STAN_LEE = 0x80
RED_BRICKS_BOUGHT = 0x44C4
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
