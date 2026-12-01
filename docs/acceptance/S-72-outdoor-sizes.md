# Step 72: Outdoor sizes

[Step 72](../pillars/P-7-engaging/slices/S-72-outdoor-sizes/tasks.md) is part of [P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md).

## What changed

Two things changed for outdoor dungeons (a dungeon built into a hill in open country).

- **A bigger dungeon never gets a smaller zone.** At the huge Size, a human dungeon of 12 rooms got a bigger zone than
  one of 30 rooms ([P-7-55](../pillars/P-7-engaging/OPEN.md#p-7-55)). Now the 30-room one is at least as big, at every
  Size.
- **A farm keeps its place by the dungeon.** On some outdoor dungeons the only flat spot big enough for a farm was right
  in front of the way in, and the dungeon's path took it ([P-7-54](../pillars/P-7-engaging/OPEN.md#p-7-54)). Now such
  a zone also gets a farm spot off that path.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

The viewer does not mark the Spawn. Each test says where it is. Fly there first, then walk to the way in.

## 72.1 A 12-room and a 30-room dungeon at the huge Size

The same human dungeon at the **huge** Size, once with 12 rooms and once with 30. Open both, one after the other. In
both, the way in is a cave mouth in a cliff on your **right** (east), and the Spawn is out on the east side, near the
middle. Before this step the 30-room zone was the smaller of the two.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=12&size=huge&seed=1&generate=1)
- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=30&size=huge&seed=1&generate=1)

- [ ] **[MUST]** Is the 30-room zone at least as big as the 12-room one, both ways?
- [ ] **[MUST]** In both, can you walk from the Spawn to the cave mouth without jumping?
- [ ] **[MUST]** In both, is there wide, open ground between the cave mouth and the east edge?
- [ ] **[SHOULD]** Does the 30-room zone feel huge: plenty of open country round the hill, not just the hill?

## 72.2 A farm beside a small outdoor dungeon

A small human dungeon of 5 rooms. Its way in is a cave mouth on your **left** (west), and the Spawn is out on the west
side, a little north of the middle. Before this step this zone had no farm, only a hut, because its one farm spot was
on the path to the way in. Now a farm stands in the north, near the middle.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&size=small&seed=29&generate=1)

- [ ] **[MUST]** Is there a farm with a house, a big barn and a fenced pen on flat ground?
- [ ] **[MUST]** Does the farm keep clear of the path to the way in, so you can walk from the Spawn to the cave mouth?
- [ ] **[MUST]** Can you walk into the farmhouse?
- [ ] **[SHOULD]** Does the farm look like it belongs there, not squeezed onto the hill's slope?

## Known, not this step

- **The biggest dungeons still get one zone for every Size.** A giant or dragon dungeon of 8 rooms or more, whose hill
  is bigger than any Size's zone, gets the same square zone whatever the Size, as before. See
  [step 72's archive](../pillars/P-7-engaging/slices/S-72-outdoor-sizes/archive.md#follow-ups).
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Request bodies and measurements</summary>

Test 72.1 is cases a and b; test 72.2 is case c.

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 12, "size": "huge"}, "seed": 1}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 30, "size": "huge"}, "seed": 1}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "size": "small"}, "seed": 29}` |

Each built through `main.py generate` (the gated pipeline, seed pinned) on branch `agent/s72`, one at a time: rule
planner, no API key, `EQ_PATH` = `F:\everquest_rof2`. Each passed the walk gate on its first try. "Before" is base
`83aa8d8`.

| Case | Time | Rooms | Way in | Zone (u), before → now | Spawn (x, y, z) | Sites at Normal |
|---|---|---|---|---|---|---|
| a | 9 s | 12 | cliff opening E | 3000 × 3300 → 3000 × 3300 | (1480, 210, 21) | shrine, hut, farmstead |
| b | 18 s | 30 | cliff opening E | 2700 × 2700 → **3900 × 3900** | (1830, 230, 9) | shrine, two huts, two farmsteads |
| c | 7 s | 5 | Mouth W | 1800 × 1800 → 1800 × 1800 | (−640, 160, 3) | hut (458, 763) → **farmstead (−18, 733)** |

**Zone sizes.** A host bigger than the huge Size's side (2500 u) keeps a square zone, but never smaller than the
longest side a smaller host's zone can reach at that Size: small 2700, medium 3300, large 3600, huge 3900 u
(`_in_range_ceiling` in [`generators/wilderness/matrix.py`](../../generators/wilderness/matrix.py)). Over every race's
host at 1 to 30 rooms, every Size and seeds 0-99, neither side of the zone ever shrinks as the host grows. Hosts
within stock's range, every host at the small Size and every host of 3900 u or more are unchanged.

**Farm spots.** Over outdoor-dungeon seeds 1-39 (the host's own 1800 u zone), a usable point fits a farmstead on 39
(before 38: seed 29 missed). When the first farmstead spot lies on the line from the hill straight out toward the
Spawn (within 208 u plus the farm's own 100 u), the next Group starts on a farmstead spot off that line
([`generators/sites/points.py`](../../generators/sites/points.py)). The points change on seeds 1, 4, 6, 15, 17, 27,
28, 29, 30 and 35 (the first point stays put on every one); wildernesses never change.

</details>
