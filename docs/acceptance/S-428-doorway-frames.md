# Step 428: Doorway frames

[Step 428](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-428-Req-1](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/requirements.md#s-428-req-1) and
[S-428-Req-2](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/requirements.md#s-428-req-2)
([P-5-336](../pillars/P-5-look-and-feel/OPEN.md#p-5-336)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/cards/03-look.md)).

## What changed

At step 414 you said the doorway from room 1 to room 5 should blend in with the wall, unless a
real door was meant to go there, and then it should be made of something else. Before, a
doorway could get posts and a beam made of the room's own wall, so it looked like a lump of
wall. Now:

- A doorway with no door has no posts and no beam. It is a plain hole, flush with the wall.
- A doorway the rules mark for a door (a vault's) keeps its posts and beam, and they are made of
  a doorway material that is never the wall's: timber in a mine; dressed stone trim in a tomb or
  a forge, in a colour that stands out from the wall.
- A locked door doesn't change the walls. Its doorway is plain, and the door hangs in it.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test. A locked door shows as a red marker over its corridor.

## 428.1 The goblin doorway from room 1 to room 5 is plain (seed 59)

Go to **room_1**, then walk to the doorway that leads to **room_5**. This is the doorway you
looked at in step 414.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&seed=59&generate=1&focus=room_1)

- [ ] **[MUST]** Is the doorway a plain hole in the wall, with no posts or beam standing in it?
- [ ] **[MUST]** Does it blend in with the wall around it?

## 428.2 The kobold doorways from room 1 are plain (seed 59)

Go to **room_1** and walk toward **room_10**, through room_5. Look at each doorway on the way.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&layout=graph&verticality=moderate&room_count=12&seed=59&generate=1&focus=room_1)

- [ ] **[MUST]** Is each doorway on the way a plain hole, flush with its wall?
- [ ] **[SHOULD]** Do the doorways still read as ways out of the room?

## 428.3 A locked goblin door hangs in a plain doorway (seed 59, 3 locks)

The same goblin zone with 3 locks. Go to **room_5** and find the doorway to **room_10**: its
corridor has a red lock marker. A lock is only a note for whoever finishes the zone, so it must
not change the walls: the doorway is a plain hole like the others, with no posts or beam. Do
the same at **room_8**'s doorway to **room_11**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&locks=3&seed=59&generate=1&focus=room_5)

- [ ] **[MUST]** Is each locked doorway a plain hole in the wall, with no posts or beam?
- [ ] **[MUST]** Does the zone look the same as in test 428.1, apart from the lock markers?

## 428.4 A vault's doorway gets a stone frame (giant lava forge, seed 4)

A vault is a room the rules mark for a real door. Go to **room_4**, the vault, and look at its
doorways to **room_2** and **room_6**. Each has grey dressed stone posts and a beam standing
just inside the corridor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=giant&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&seed=4&generate=1&focus=room_4)

- [ ] **[MUST]** Does each frame read as a doorway built for a door, not as part of the wall?
- [ ] **[MUST]** Is the grey stone clearly a different material from the forge's walls?
- [ ] **[MUST]** Do the other doorways in this zone, away from the vault, look like plain holes in the wall?
- [ ] **[SHOULD]** Does dressed stone trim fit a vault's door?

## Known, not this step

- The frame stands a few steps inside the corridor from the room, not in the room's wall itself.
  A frame there would stand inside the room's wall.
- Only a vault's doorway is framed, and only when its corridor is long, tall and wide enough
  for posts and a beam and isn't a stair or a bridge, so frames are rare.
- The frame's material is the same size pattern for every race. A giant's doorway frame has
  human-sized planks or stones.
- With the procedural texture mode (not the default) the frame takes the plain wall painter, not
  a picture of its own.

<details>
<summary>Reference</summary>

- The change: `transitions.draw_transition` keeps a frame only where `door` (an end room's table
  in [`rules/rooms/transitions.toml`](../../rules/rooms/transitions.toml) says `door = true`: a
  vault); any other frame the weights draw is none, or a seam where the look changes. Nothing
  there reads the Gates (task 5): task 1 framed a Gate's corridor at its door, so a lock changed
  the TER, against the settled call that gates never touch geometry. `transitions.doorway_material`
  takes the frame's material from [`rules/doors/themes.toml`](../../rules/doors/themes.toml)
  `[doorways]`, as `doorway_<pack picture>_wall` (`textures.library.DOORWAY_PREFIX`).
- Look zones (moderate, 12 rooms): goblin and kobold 59 corr_3 (room_1 to room_5) was a frame
  in the room's rock, now none; goblin 59 with 3 locks: corr_11 (room_5 to room_10) and corr_6
  (room_8 to room_11) are the Gates', plain, and the build's rooms and corridors match the build
  with no locks; giant lava forge 4: corr_3 (room_4 to room_2) and corr_5 (room_4 to room_6),
  the vault's, framed in `floor_stone_trimsheet`.
- Over seeds 1-160 (nine races at home theme and the twelve unraced themes) with no locks,
  frames 3511 to 101 (the vaults'), every one of master's in its room's wall picture and none
  after. A theme with no vault (every race's home, the default dungeon, the cave) frames
  nothing. The rest is in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/archive.md).

</details>
