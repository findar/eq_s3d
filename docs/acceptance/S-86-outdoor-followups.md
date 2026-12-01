# Step 86: Outdoor follow-ups

[Step 86](../pillars/P-7-engaging/slices/S-86-outdoor-followups/tasks.md) is part of [P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md).

## What changed

Small fixes for outdoor dungeons (a dungeon built into a hill in open country).

- **Spots for buildings keep off a big dungeon's path.** The zone picks spots for buildings (a farm, a hut) before the
  dungeon's way in is placed. It already kept one farm spot off the path from the way in, but it guessed the path was
  narrower than it is: a little on the usual hill, and a lot on a big hill, like a giant's
  ([P-7-60](../pillars/P-7-engaging/OPEN.md#p-7-60)). Now the guess is wider and grows with the hill.
- **Each Size gives its own zone, and an open approach keeps its gap.** A small and a medium human dungeon now get
  different zones ([P-7-50](../pillars/P-7-engaging/OPEN.md#p-7-50)), and a dungeon with no mountain behind its hill
  still gets wide, open ground in front of its way in ([P-7-49](../pillars/P-7-engaging/OPEN.md#p-7-49)). Step 66 made
  both of these; this step checked them again.
- The rule-set docs now list `linear.toml`, and a comment in the World recordings now says what they hold. Nothing to
  look at in 3D for these.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

The viewer does not mark the Spawn. Each test says where it is. Fly there first, then walk to the way in.

## 86.1 A giant's outdoor dungeon

A giant's dungeon of 5 rooms. Its hill is big, and its way in is a wide cave mouth on the **south** side, well west of
the hill's middle. The Spawn is out to the south, a little east of the middle.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=5&seed=16&generate=1)

- [ ] **[MUST]** Can you walk from the Spawn to the cave mouth without jumping?
- [ ] **[MUST]** Is the ground in front of the cave mouth free of buildings, fences and pens?
- [ ] **[MUST]** Is there wide, open ground between the cave mouth and the south edge?
- [ ] **[SHOULD]** Do the buildings stand off to the sides, as if the path to the dungeon was kept clear on purpose?

## 86.2 A small and a medium human dungeon

The same human dungeon of 5 rooms, once at the **small** Size and once at the **medium** Size. Open both, one after
the other. In both, the way in is a cave mouth in a cliff on your **right** (east), and the Spawn is out on the east
side, near the middle.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&size=small&seed=1&generate=1)
- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&size=medium&seed=1&generate=1)

- [ ] **[MUST]** Is the medium zone wider (east to west) than the small one?
- [ ] **[MUST]** In both, can you walk from the Spawn to the cave mouth without jumping?
- [ ] **[SHOULD]** Does the medium zone feel roomier, with more open country round the hill?

## 86.3 A dungeon with no mountain behind it

A human dungeon of 12 rooms whose four edges are all zone lines, so no mountain stands behind its hill. Its way in is a
cave mouth in a cliff on your **right** (east), and the Spawn is out on the east side, near the middle.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=12&edges=N:zoneline,E:zoneline,S:zoneline,W:zoneline&seed=1&generate=1)

- [ ] **[MUST]** Is there wide, open ground between the cave mouth and the east edge, about as wide as in test 86.2?
- [ ] **[MUST]** Can you walk from the Spawn to the cave mouth without jumping?
- [ ] **[SHOULD]** Does the hill sit in the middle of the zone, with open country all round it?

## Known, not this step

- **The biggest hosts still get one zone for every Size.** A giant or dragon dungeon of 8 rooms or more gets the same
  square zone whatever the Size ([P-7-58](../pillars/P-7-engaging/OPEN.md#p-7-58)).
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Request bodies and measurements</summary>

Test 86.1 is case a; test 86.2 is cases b and c; test 86.3 is case d.

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 5}, "seed": 16}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "size": "small"}, "seed": 1}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "size": "medium"}, "seed": 1}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 12, "edges": {"N": "zoneline", "E": "zoneline", "S": "zoneline", "W": "zoneline"}}, "seed": 1}` |

Planned through `outdoor_dungeon_spec` on branch `agent/s86` (seed pinned; not built through the gated pipeline, so a
generate that retries may draw another seed). "Before" is base `8ebf0046`.

| Case | Zone (u) | Way in | Spawn (x, y) |
|---|---|---|---|
| a | 3600 × 3600 | Mouth S at (−560, −500), 134 u wide | (220, −1540) |
| b | 1800 × 2400 | cliff opening E | (800, 180) |
| c | 2100 × 2400 | cliff opening E | (970, 180) |
| d | 2700 × 2700 (backed: 2100) | cliff opening E | (1310, 190) |

**The approach clear.** The World picks its Site points before the rooms attach, so it guesses where the Apron (the
dug ground in front of the way in) will lie: within a band either side of the line from the hill's centre straight
out toward the Spawn. Step 72 set the band at 208 u. Measured over seeds 1-39 at 5, 8, 12 and 30 rooms for every race
(1711 plans), the Apron's Kept_Clear reached up to 228 u on the default host (seeds 3 and 11) and much further on bigger
hosts (human 30 rooms: 378 u; giant 30 rooms: 1068 u), because the way in lies as far across the hill as the rooms
spread. The band is now 228 u plus what the hill's footprint grew across the approach over the default hill's
(`approach_clear` in [`generators/sites/points.py`](../../generators/sites/points.py)); every measured Apron fits it.
The Site points change on 465 of the 1711 plans (1 of 39 on the default host: seed 11); the rooms, the way in and
the Spawn never change. Case a's Apron reaches 728 u across, past the old 208 u band and inside its new one (1228 u);
its points happen to be the same as before.

**Sizes and the open approach.** Step 66 task 2 (`173e3124`, wired by `c47d7c8a`) gave each Size its own zone (human
5 rooms: short side small 1800, medium 2100, large 2400, huge 2700 u) and grew an unbacked approach's zone by 600 u so
the centred hill keeps the entrance gap.

</details>
