# Step 343: Dirt drifts

[Step 343](../pillars/P-5-look-and-feel/slices/S-343-dirt-drifts/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-343-Req-1](../pillars/P-5-look-and-feel/slices/S-343-dirt-drifts/requirements.md#s-343-req-1),
[S-343-Req-2](../pillars/P-5-look-and-feel/slices/S-343-dirt-drifts/requirements.md#s-343-req-2) and
[S-343-Req-3](../pillars/P-5-look-and-feel/slices/S-343-dirt-drifts/requirements.md#s-343-req-3). It
comes from your looks at [338.1](S-338-covered-fades.md#3381-the-abandoned-temples-drifts): "There is
partial dirt in stair towers , only on one level. the dirt looks patchy at time", and at
[338.2](S-338-covered-fades.md#3382-the-mines-floor-spilling-into-the-ruined-temple): "could we just
add a slight lip to the floor to indicate where the tiled floor ends and the dirt floor begins? or
inversely, i would expect the transition from dirt to clean floor to be logarithmic where it's stark
at first and quickly fades". Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-343-dirt-drifts/cards/04-look.md)).

## What changed

**The abandoned temple.** Before, the dirt was a random pattern laid over the floor. A stair tower's
two ends sat in different parts of that pattern, so one end of every level had dirt and the other
had none, and small round spots of dirt dotted the edges. Now the dirt lies where dirt gathers: along
the paths people walk between the doors, piled against the walls and thickest in the corners, and
thin in the open middle of a big room. Every hall and every level of a stair has its share. The
edges of the dirt are a few wide, soft curves, not little spots.

**The ruined temple's door.** Before, the mine's dirt faded slowly and evenly into the tiles, and
you could see faint stripes in the fade. Now the dirt is thick at the door and thins out fast, like
dirt kicked in from the passage. The floor is cut finer where the dirt changes fast, so the stripes
are gone. Where the laid tiles meet the passage's dirt floor, the tiles end in a low lip: a raised
edge, clean of dirt, about a third of a step high. You walk over it.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in the test.

## 343.1 The abandoned temple's drifts and stair towers

The zone of [338.1](S-338-covered-fades.md#3381-the-abandoned-temples-drifts). Look at the temple from
above first, then walk it: **room_8** and **room_9** (three doors each), **room_11** (one door), and
the two stair towers, **room_5 to room_8** and **room_8 to room_9**. Walk each tower top to bottom.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Does every level of both stair towers, every landing and every flight, have some dirt?
- [ ] **[MUST]** In room_8 and room_9, does the dirt follow the paths between the doors, and gather
      along the walls and in the corners?
- [ ] **[MUST]** Are the dirt's edges a few soft curves, with no small round spots?
- [ ] **[SHOULD]** Is the open middle of a big room (room_11) cleaner than its walls and its path?
- [ ] **[SHOULD]** Do the drifts carry on from each room into its halls with no line at the door?

## 343.2 The mine's dirt at the ruined temple's door

The zone of [338.2](S-338-covered-fades.md#3382-the-mines-floor-spilling-into-the-ruined-temple). Go
to **room_3** and stand at its east door, where the mine's passage comes in. Look along the floor
into the room, then walk over the door.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2005&generate=1)

- [ ] **[MUST]** Is there a low, clean lip of tile across the door where the tiles start?
- [ ] **[MUST]** Is the dirt thick right past the lip and then gone quickly, a few steps into the room?
- [ ] **[MUST]** Are there no stripes or bands in the fade?
- [ ] **[MUST]** Can you walk over the lip without catching on it?
- [ ] **[SHOULD]** Is the edge of the dirt uneven, not a neat half circle round the door?

## Known, not this step

- The lip is only where a room's laid floor meets a passage's natural floor and the room's floor
  has dirt fading on it. A plain room's door to a cave passage, and a laid corridor that ends in a
  cave room, have no lip yet.
- A dug breach's strip of dirt and a collapse's rubble patch still meet the tiles on the tile grid
  ([step 281](S-281-covered-floors.md)).
- The fades and their finer cuts raise the floor's face count.
- Not looked at in the game itself (the client).

<details>
<summary>Reference</summary>

Code: `generators/covered.py` `drift_cause` (walked lines, walls and corners, the hall's share),
`walk_lines`, `drift_lobes` and `drift_warp` (the soft lobes), `spill_fall` (the door's stark, then
quick, fall), `fade_amount`; `generators/geometry.py` `MeshBuilder._refine_fade` (the finer cuts,
`FADE_STEP`), `lip_doors`, `_lay_lips` and `_bare_lips` (the lip, `LIP_H`).

Seed 2031's stair towers, the mean dirt weight per level (4 u of height): room_5 to room_8 before
0.00 or 0.01 on 21 of 27 levels and 0.36 to 0.91 on the rest; after 0.45 to 0.62 on every level. Room_8 to
room_9 before 0.11 to 1.00; after 0.58 to 0.74.

Drifts over seeds 2001-2040 (mine_delve, temple; 10 abandoned rooms, 10 halls, 2 towers), dirt
showing more than half on a 1 u grid: small patches (dirt or clean, under 64 u²) 16 (up to 5 a
room) before, 5 (up to 3) after; halls with a bare level 2 before, 0 after; dirt share per room
mean 0.56 before, 0.48 after (0.06 to 0.87). Warren, temple (11 rooms): small patches 16 to 13,
halls with a bare level 4 to 0.

The spill, seeds 2001-2010: the largest weight change between two neighbouring corners off the lip,
seed 2005 room_3 0.30 before, 0.10 after; seed 2009 0.41, 0.11. Lips, only where the room's floor
fades: seeds 2005, 2009 and 2031, each 0.35 u high. The walk check reaches every room and hall before
and after: mine, temple over seeds 2001-2010, 2031 and 2033, 144 of 144 rooms and 141 of 141 halls;
warren, temple over seeds 2001-2010, 120 of 120 and 131 of 131.

</details>
