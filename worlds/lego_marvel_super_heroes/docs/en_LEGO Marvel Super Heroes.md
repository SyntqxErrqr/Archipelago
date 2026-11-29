# LEGO Marvel Super Heroes

## Where is the options page?

The [player options page for this game](../player-options) contains all the options you need to configure and export a
config file.

## What does randomization do to this game?

Story levels and characters become items.

- **Story levels**: the game's story is linear, so you always play story levels in their usual order. Each level
  except Sand Central Station has an "Unlock" item, and a level's checks (completing it, True Believer, Stan Lee,
  minikits, the characters it unlocks) only count once you have that item. If you play ahead, nothing is lost: the
  client sends those checks as soon as the Unlock arrives. A few random levels (2 by default) are open from the start.
- **Characters**: most playable characters are items. You start with a few (Iron Man (Mark 6), Hulk and Spider-Man by
  default). Characters you haven't received stay locked even if the story would normally unlock them. When there are
  more characters than locations, the extra characters keep their usual unlock (story, token or shop).
- **Red Bricks**: the 11 Red Bricks found in bonus levels are items. When you receive one, its extra is bought for
  you; switch it on in the pause screen's Extras. Shuffled ones you haven't received can't be bought. Studs x2,
  Disguises, Festive Hats and Extra Hearts are on sale from the start as usual.
- **Studs** fill any leftover slots.

## What counts as a check?

For every story level:

- Completing it in Story mode
- Reaching True Believer
- Rescuing Stan Lee in Peril
- Its minikits (can be turned off). The game only counts minikits per level, so "Minikit 3" means the third
  minikit you collect in that level, whichever one it is.

Characters are checks too: "Unlock <character>" is sent when you complete the level that unlocks them in the base
game, either by joining you (Wolverine after The Raft) or by becoming buyable (Sandman after Sand Central Station).
Characters who join between levels count the same way (Captain America and Mister Fantastic after Sand Central
Station, Black Widow and Hawkeye after Times Square Off). Characters that need a token, every Stan Lee or every Red
Brick don't have a check yet.

With the Bonus Levels option on, the 11 bonus levels inside Manhattan's buildings add Complete, True Believer, Stan
Lee in Peril and Red Brick checks, and each needs its own Unlock item. (The Red Brick check is read from the flag
the game uses to put that Red Brick on sale; playing a bonus level hasn't been tested yet.)

## How does the logic work?

Completing a level, True Believer and character unlocks only need the level, since Story mode gives you its
characters. Stan Lee, the
minikits and Red Bricks are in logic once you also have characters with every ability the game lists for that level's
free play (for example Magnetism, Flight or Super Sense). This is cautious: the game's list covers everything in the
level, so many of these checks can really be done earlier.

## What is the goal?

Defeat Galactus in The Good, the Bad and the Hungry after completing the number of story levels set by Story Levels
For Goal (all 15 by default).

## Which items can be in another player's world?

Any level unlock, character or Studs.

## What does another world's item look like in LEGO Marvel Super Heroes?

There is no in-game display yet; the client's window shows what you send and receive.
