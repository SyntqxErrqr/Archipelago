# Research tools

Scripts used to build the world's data tables and to map the game's memory. Nothing here is imported by the world
or the client. Run them with Python 3.12+ and `-I` from any folder; memory tools need the game running and `pymem`.

## Data tables (`data/levels.py`, `data/characters.py`)

1. `ttdat.py <GAME.DAT>` lists a .DAT archive (TT Games "info type -5" format: file table at the offset stored in
   the first 4 bytes, offsets shifted left by 8, names in a parent/sibling tree). Compressed (LZ2K) files are not
   supported, but every table we need is stored uncompressed.
2. `extract.py <game dir> <out dir> <glob>...` pulls files out of every .DAT, e.g.
   `"chars/*.txt" "levels/*.txt" "stuff/text/text.csv" "__dlc*"`.
3. `abilities.py <out dir> <chars_abilities.json>` resolves each character's abilities through `txt_file` includes
   and the `ability_start`/`subability` tree in `chars/abilities/*.txt`.
4. `collection.py <scratch dir>` merges `chars/collection.txt` (and the two DLC collections), display names from
   `text.csv` and the abilities into `collection.json`.
5. `dump_char_ids.py <collection.json> <char_ids.json>` reads the game's internal character ids from its runtime
   collection table (game running, a save loaded).
6. `gen_data.py <scratch dir> <world data dir>` writes the two data modules.

`data/red_bricks.py` is written by hand from the game's runtime cheat table (see its docstring).

`data/tokens.py`: extract every `levels/manhattan/**/*.giz`, then `tokenmap.py <dir with gamedata/>` matches the
GizmoPickup names to the characters (writes `char_pickups.json`) and `gen_tokens.py <char_pickups.json>
<data/tokens.py>` writes the table.

Story levels come from `levels/areas.txt`: the areas with `minikit` are the 15 story levels, the other `hero_area`
areas are the 11 bonus levels. `freeplayonly_abilities` is what the world's free play logic uses.

## Memory

- `mem.py`: attach, region walk, snapshot, search helpers.
- `live.py snap|diff|show`: the live game data at `[exe+0x15ADD78]` (see `client/memory_map.py`). Snapshot it before
  and after doing something in game and diff; it is quiet (only a play-time float ticks), so diffs are clean.
- `save.py`: the same for the save buffer, which only changes when the game saves.
- `memsnap.py snap|stable`: whole-process snapshots and a "stable before, stable after, different" filter, for
  values that live outside the game data.
- `watch.py [hours]`: records every change to the live game data (and copies each save) while someone plays.
- `checkpoints.py list|set|skip-story`: the hub's story checkpoints. `skip-story` marks the whole story
  complete so the hub, bonus levels and Red Bricks can be tested without playing through; leave the current
  level with "Return to New York City" afterwards and the game saves it. Back up the save first.
- `teleport.py x y z`: moves player 1, e.g. onto a token from `data/tokens.py`'s source .giz positions.

Output goes to `lmsh_research/` in the current folder.
