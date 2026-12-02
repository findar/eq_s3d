# Step 114: Raced drops

[Step 114](../pillars/P-7-engaging/slices/S-114-raced-drops/tasks.md) is part of [P-7, Engaging](../pillars/P-7-engaging/PLAN.md).
It covers [P-7-43](../pillars/P-7-engaging/OPEN.md#p-7-43) and [P-7-44](../pillars/P-7-engaging/OPEN.md#p-7-44).

## What changed

When goblins break into a giant fortress, some of the ways between the two parts of the zone are drops: you jump down
into the next part and can't climb back up. A part you can only drop into needs a way back out on its far side, so you
have to cross it to leave. That way back is called a return. Since [step 32](S-32-races-followups.md) almost no zone
with races showed one. Now a part with several ways in, all drops but one normal hall on its far side, counts that
hall as its return, and the map marks it.

Zones with no races now also get breaches that climb between floors on a stair, as raced zones already did. A deep
dungeon of that kind now has more ways between its two parts.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 114.1 A drop in and a way back out

A giant fortress the goblins broke into, with a third part (a tomb). You get into the tomb by dropping from a goblin
room (room_4) into room_7. The way back out is a normal hall from room_6, on the other side of the tomb, to the goblin
room room_0.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&verticality=moderate&room_count=16&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2018&generate=1)

- [ ] **[MUST]** Click **Map**. Is the hall from room_6 to room_0 marked as a return, and does the legend list
      "return (way back)"?
- [ ] **[MUST]** Walk from room_4 into the hall to room_7. Do you drop down into room_7, with a wall below the opening
      that you can't climb back up?
- [ ] **[MUST]** From room_7, can you walk through the tomb to room_6 and out by the return into room_0?
- [ ] **[SHOULD]** Does the return feel like a real way back: you have to cross the tomb to reach it?

## 114.2 A stair between floors, with no races

A deep fortress the warrens broke into, with no races set. Two of the halls between the fortress and the warren leave
room_7 and go down a stair: one to room_6, one much deeper to room_8. Before this step neither was there.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress,warren&seed=2000&generate=1)

- [ ] **[MUST]** Click **Map**. Do two breaches leave room_7, one to room_6 and one to room_8?
- [ ] **[MUST]** Walk each one from room_7. Is it a stair you can walk down and back up, with no gap or wall in the
      way?
- [ ] **[SHOULD]** Does each stair look like it was cut through by the warren, rough like the other breaches?

## Known, not this step

- A return can be a Threshold, the zone's main hall between two parts. The map then shows it as a Threshold, not as a
  return: 7 of the 13 raced returns measured are Thresholds.
- Long stairs have one landing, so a big climb is one long flight ([P-7-38](../pillars/P-7-engaging/OPEN.md#p-7-38)).

<details>
<summary>Reference</summary>

Measured with `plan_to_spec` (no build), the fortress/giant + warren/goblin intrusion plan, classic and graph, flat,
moderate and dramatic, 12, 16 and 24 rooms, seeds 2000-2034 (630 zones):

| | before | after |
|---|---|---|
| zones with a return | 2 | 13 (7 of the returns are Thresholds) |
| drops, breaches, stair breaches | 216, 1762, 262 | the same |

Race-less fortress + warren intrusion, graph, dramatic, 12, 16 and 24 rooms, seeds 2000-2069 (210 zones):

| | before | after |
|---|---|---|
| zones with a stair breach | 43 | 185 |
| stair breaches | 58 | 427 |
| breaches | 275 | 581 |
| returns | 0 | 2 (both Thresholds) |

Every zone whose spec changed (188: 176 race-less zones with new geometry, 12 raced zones whose only change is the
return flag) passed the gate, one build each at its pinned seed.

114.1: classic 16, Moderate, seed 2018. Districts 0 fortress/giant, 1 warren/goblin, 2 tomb (no race). `corr_15`
(Threshold, room_4 to room_7) drops 11.25 u; `corr_0` (room_6 to room_0) is the return, flush.

114.2: graph 12, Dramatic, seed 2000. `corr_11` room_7 (floor 88) to room_6 (floor 0) and `corr_12` room_7 to room_8
(floor -116), both stairs.

Not looked at in the browser's map dialog or the 3D viewer.

</details>
