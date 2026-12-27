# 10 — Water on a bridge, bare mouths and points of rock

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
[S-502-Req-3](../requirements.md#s-502-req-3). Strangers looked at twelve fresh dungeons on 2026-12-27 and noticed these at once; each was proved in the built zone. After this task none of them is in a build.

## Done when
- [x] **Water on a bridge.** A flooded room's water runs out over the deck of a bridge that slopes down into it, so the bridge has a sheet of water for a floor and the sheet hangs over the drop (mine delve, `corr_6` and `corr_9`: the deck lies from z 0 down to -4.6, the water at -1, the pit's floor at -89). No water lies on a bridge or in the air beside one. The room's own water ends where its floor ends, at the room's doorway, with a shore, a sill or the deck's end that holds it: say in the commit which, and why it reads. A passage that is no bridge floods as today. Cause: `_add_corridor_flood` in `generators/mesh/liquids.py`, line from `corridor_water_line` in `generators/geometry.py`. A test builds a bridge into a flooded room and fails on master.
- [x] **A bare square mouth.** A laid passage opens out of a raw rock room as a square hole with no frame and no cut corner (tomb, `room_7` to `corr_14`: 18 by 15 u). First count them over the twelve fresh dungeons. Then such a mouth wears a surround of the passage's own cut stone (`dressed_of`), as a doorway in a laid room does, standing in the rock wall. It is a look, not a Door_Spot: no door, marker or gate changes. A test over the themes finds no laid passage that opens bare into a rock wall.
- [x] **A point of rock at a mouth.** Where a rough room's roof comes down below the head of a cut-corner passage, the corner's wall piece and the roof leave a thin twisted spike (warren, faces near (-127.5, -0.5, 15); `cut_corners` in `generators/mesh/passage/corners.py` takes no account of the room's roof). No corner piece stands past the room's roof: the cut follows the roof where it is lower, or the corner is left as it was before the cut, whichever shows no point. A test on that seed, and a count over 36 dungeons before and after.
- [x] **Streaks on a passage's sloping roof.** A steep piece of a rock passage's roof is laid from straight above, so its picture is drawn out up to 1.6 times and more ([P-5-422](../../../OPEN.md#p-5-422); corrupted sanctum, a roof piece with n = (-0.77, 0, -0.63)). It is laid by the rule rooms have since [step 493](../../S-493-roofs-match-walls/tasks.md), with no new cut in the picture where two pieces meet.
- [x] **A strip of cut stone across a rock roof** behind a framed doorway (same place: `_wrap_reveals` turns a roof piece to stone only where it is flatter than 45 degrees, so the steeper one beside it stays rock and the stone reads as a stray strip). The lining is whole across the doorway, or left out on that side.
- [x] Each place is drawn before and after, from the judged point and one more, and looked at.
- [x] The walk over 36 dungeons (twelve themes, seeds 1 to 3): every room reached, no gap, no see-out, no crack more than before; triangles counted.
- [x] One recording, in the last `Behaviour:` commit, after merging master. No wilderness case moves. The quick tier passes whole on the final code.

## Pitfalls
- The room's own flood and the pit under a bridge are not the same water: a bridge may cross a flooded pit, and that pit keeps its water.
- `check_passage` lists what `add_corridor` may call.
- A frame that stands across the passage, a breach and a hidden panel's ends stay as they are ([card 5](05-shape.md)).

## Result

✔ e99f78b6 7c83b3a8 88729a67 eeccf8a5 6d87768c 2be03790 5c5ef696 8ea87ec4 · quick 7141 passed; gate and full: lead batch
