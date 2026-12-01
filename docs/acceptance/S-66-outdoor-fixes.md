# Step 66: Outdoor dungeon fixes

[Step 66](../pillars/P-7-engaging/slices/S-66-outdoor-fixes/tasks.md) is part of [P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md).

## What changed

Two things changed for outdoor dungeons (a dungeon built into a hill in open country).

- **Big dragon dungeons no longer crash.** Some dragon dungeons of 30 rooms stopped with an error while the generator
  was fitting the dungeon into its hill ([P-7-53](../pillars/P-7-engaging/OPEN.md#p-7-53)). They build now.
- **Each Size has its own zone again.** Since [step 42](S-42-entrance-gap.md) made room in front of the way in, a
  small and a medium dungeon got the same size of zone ([P-7-50](../pillars/P-7-engaging/OPEN.md#p-7-50)). Now
  each Size is a step bigger than the one before it: small, then medium, then large, then huge. The open ground in
  front of the way in is kept in all of them.
- **A hill with no mountain behind its way in keeps its open ground too.** When every side of the zone is a zone line
  or a river, the zone now grows instead of the hill sliding toward an edge
  ([P-7-49](../pillars/P-7-engaging/OPEN.md#p-7-49)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

The viewer does not mark the Spawn. Each test says where it is. Fly there first, then walk to the way in.

## 66.1 A big dragon dungeon that used to crash

A dragon dungeon of 30 rooms, with normal height. Before this step this zone did not build at all. Its way in is a tall
cave mouth in a cliff on your **left** (west). This build takes about a minute.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=dragon&room_count=30&verticality=moderate&seed=15&generate=1)

- [ ] **[MUST]** Does the zone build, with no error?
- [ ] **[MUST]** From the Spawn (west side, near the middle), can you walk to the cave mouth without jumping?
- [ ] **[MUST]** Inside, can you walk from the entrance room to the rooms below it, down the stairs or ramps?
- [ ] **[SHOULD]** Does the dungeon feel like a dragon's: big rooms, wide halls, a tall way in?

## 66.2 A small and a medium dungeon side by side

The same human dungeon of 5 rooms, once at **small** and once at **medium**. Open both, one after the other. In both,
the way in is a small cave mouth in a cliff on your **right** (east), and the Spawn is out on the east side, near the
middle. The medium zone is wider east to west than the small one.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&size=small&seed=1&generate=1)
- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&size=medium&seed=1&generate=1)

- [ ] **[MUST]** Is the medium zone clearly bigger than the small one?
- [ ] **[MUST]** In both, can you walk from the Spawn to the cave mouth without jumping?
- [ ] **[MUST]** In both, is there wide, open ground between the cave mouth and the east edge?
- [ ] **[SHOULD]** Does the small one still feel small: the hill fills most of it, with a short walk up?

## 66.3 A small dungeon with zone lines on every side

The small human dungeon of 5 rooms from 66.2, but every edge of the zone is a zone line, so no mountain stands behind
the hill. The way in is a small cave mouth in a cliff on your **right** (east), and the Spawn is out on the east side,
near the middle. Before this step this zone was 1800 × 2400 and the cave mouth was close to the east edge.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&size=small&edges=N:zoneline,E:zoneline,S:zoneline,W:zoneline&seed=1&generate=1)

- [ ] **[MUST]** Can you walk from the Spawn to the cave mouth without jumping?
- [ ] **[MUST]** Is there wide, open ground between the cave mouth and the east edge, as wide as in 66.2?

## Known, not this step

- **Past the huge Size, every Size is the same.** A big human dungeon (30 rooms), and every giant and dragon one, gets
  one square zone whatever the Size, as before. See
  [step 66's archive](../pillars/P-7-engaging/slices/S-66-outdoor-fixes/archive.md#follow-ups).
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Request bodies and measurements</summary>

Test 66.1 is case a; test 66.2 is cases b and c; test 66.3 is case f. Cases d and e (large and huge) complete the ladder.

Every build ran through the pipeline's gated generate with the seed pinned (`generate_validated`), one at a time:
rule planner, no API key, `EQ_PATH` = `F:\everquest_rof2`, branch `agent/s66`. Each case is a Controls request with
only the fields shown; every other control is at its default.

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 30, "verticality": "moderate"}, "seed": 15}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "size": "small"}, "seed": 1}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "size": "medium"}, "seed": 1}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "size": "large"}, "seed": 1}` |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "size": "huge"}, "seed": 1}` |
| f | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "size": "small", "edges": {"N": "zoneline", "E": "zoneline", "S": "zoneline", "W": "zoneline"}}, "seed": 1}` |

Each passed the gate and the Format_Checker on its first build, with no warnings. The **gap** is the open ground from
the portal straight out to where the ground first rises steeper than 40°, along the portal's row (stock's 352 u, as
in [step 42](S-42-entrance-gap.md)). "Before" is base `a2b7130`.

| Case | Time | Rooms | Way in | Zone (u), before → now | Spawn (x, y, z) | Gap (u) |
|---|---|---|---|---|---|---|
| a | 50.7 s | 30 | cliff opening W | crashed → 7500 | (−3490, 350, 3) | 480 |
| b | 6.3 s | 5 | cliff opening E | 1800 × 2400 → 1800 × 2400 | (800, 180, −1) | 800 |
| c | 7.2 s | 5 | cliff opening E | 1800 × 2400 → **2100 × 2400** | (970, 180, 21) | 640 |
| d | 8.0 s | 5 | cliff opening E | 1800 × 2400 → **2400 × 2700** | (1140, 190, 12) | 800 |
| e | 9.2 s | 5 | cliff opening E | 1800 × 2400 → **2700 × 3000** | (1150, 200, 12) | 960 |
| f | 5.2 s | 5 | cliff opening E | 1800 × 2400 → **2400 × 2400** | (1140, 180, 8) | 480 → 800 |

Over seeds 1–40 the dragon 30-room moderate dungeon builds and passes the gate on its first try every time; 38 of them
are byte-identical to the base, and seeds 15 and 17 crashed there. A human 5- or 12-room host's four Sizes give four
different zones on every one of 200 seeds.

With every edge a zone line or a river, every host's zone grows by 600 u and only those zones change: over 6 sets of
edges × 4 hosts × seeds 1–4, the 48 plans with a mountain behind the way in are identical to before, and on the 48
without one the gap went from 320–920 u to 560–1200 u, and the ground left before the edge's ring from at least 160 u
to at least 400 u.

</details>
