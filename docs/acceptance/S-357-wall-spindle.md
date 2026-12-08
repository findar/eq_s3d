# Step 357: Wall spindle

[Step 357](../pillars/P-5-look-and-feel/slices/S-357-wall-spindle/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-357-Req-1](../pillars/P-5-look-and-feel/slices/S-357-wall-spindle/requirements.md#s-357-req-1). It comes from your
look at [348.2](S-348-hanging-props.md#3482-your-cave-from-1102): "the columns seem to reach the ceiling but i'm not
sure if i'm supposed to be looking at the thing on the wall which looks weird". Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-357-wall-spindle/cards/03-look.md)).

## What changed

**What the thing on the wall was.** It was a rock column, not a wall decoration. The model is a long thin stone
spindle, pointed at both ends. The real zone that uses it buries both points, in the floor and in the rock above, so
only its thick middle shows. We stood it on its bottom point, so it looked like a dark needle that ended in the air.
We also picked its spot by the wall at its normal size, then made it taller to reach the ceiling, and that made it
wide enough to sink into the wall.

**Now.** A column buries both its ends as deep as the real zones bury its foot, so you see its body, not its points.
A column, and anything hanging from the ceiling, keeps a small gap from every wall at the size it ends up. Where a
column can't fit, the room uses something else, so you will see these columns in fewer rooms.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test).

## 357.1 The wall above the pool

Your cave from [348.2](S-348-hanging-props.md#3482-your-cave-from-1102). Go to the crystal grotto, **room_4**, and look
at the back wall between the two big columns, above the small pool. The spindle stood there. Now a small pile of rock
sits behind the boss spot instead, and nothing hangs on the wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=17&generate=1&focus=room_4)

- [ ] **[MUST]** Is the back wall above the pool clear of the dark spindle?
- [ ] **[MUST]** Do the two big columns still go from the floor into the ceiling?
- [ ] **[SHOULD]** Does nothing else in the room stand flat against a wall from floor to ceiling?

## 357.2 A spindle column standing free

A cave whose crystal grotto, **room_4**, still has the spindle column, now behind its boss spot, a little off the
wall. Go to room_4 and find the tall thin stone column near the boss.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=7&generate=1&focus=room_4)

- [ ] **[MUST]** Does the column go into the floor and into the ceiling, with no point showing at either end?
- [ ] **[MUST]** Is there a gap between the column and the wall behind it?
- [ ] **[SHOULD]** Does it look like a natural stone column, not a needle?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer yet.** The checks above are what the measurements say.
- **Other stalagmites still stand on their bottom.** The real zones sink many floor stalagmites a few units into the
  floor; only columns do that here now. It's a follow-up in the step's
  [archive](../pillars/P-5-look-and-feel/slices/S-357-wall-spindle/archive.md#follow-ups).

## Reference

<details>
<summary>Measurements</summary>

Cave and fortress, seeds 1-40, Decor normal (built with `main.py generate`, as the page builds). Each column
(catalogue `column`) and ceiling Prop's plan against its room's wall faces (each face a 4 u stretch of wall),
read from the sidecar, the plan's middle put back from the model's origin.

| | before (master `e6b0b2de`) | after |
|---|---|---|
| columns placed (all in caves) | 82 (SLCSTALAG404 76) | 43 (SLCSTALAG404 38) |
| columns within 1 u of a wall | 43, down to 3.9 u into one | 0 (least 1.01 u) |
| ceiling Props placed (cave / fortress) | 173 / 9 | 151 / 9 |
| ceiling Props within 1 u of a wall | 27, down to 3.9 u into one | 0 (least 0.98 u, the sidecar's rounding) |
| a column's foot under the floor | 0.05 over to 0.33 under | 0.07 to 13.85 under |
| SLCSTALAG404's scale | 0.50 to 1.26 | 0.51 to 1.83 |

Cave seed 17 room_4, before: SLCSTALAG404 at (239.9, 174.8), scale 1.26, along the E wall, its plan 0.3 u into it,
its foot's point on the floor; a second one behind the boss, 1 u off the wall. After: neither; the boss takes
HAVRUBBLE301 behind it. Cave seed 7 room_4, after: SLCSTALAG404 behind the boss at (20.0, -94.2), scale 1.66,
3.7 u off the wall, its foot 12.5 u under the floor and its top 14.7 u into the ceiling.

</details>
