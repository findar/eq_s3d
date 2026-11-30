# Archive — S-40 Three Levels and the cross move

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Dramatic outdoor dungeons reach three Levels: the engine knows the Levels the Verticality asks for (`descend_levels`), `_descending` prefers a graph that reaches them, and `_deepen` moves a part hanging off one corridor down a Level so that corridor becomes a stair (5/8/12 rooms: 0-2 of 30 seeds to 30 of 30) | `45403af` |
| 2 | A scarp host whose plan still ends with a Mouth tries up to 3 moves across the approach (`_cliff_across`, `_toward_far`) and keeps the first cliff opening within the bar; every scarp plan at Moderate opens in the face | `0716d58` |
| 3 | Gate 750/750, bands 0% fail on the six outdoor keys; Moderate and Flat byte-identical | `99309e7` |
| 4 | [Acceptance section](../../../../acceptance/S-40-levels.md), rewritten 2026-11-29 in the shared format | `8d5a973`, `c96e3ec` |
| 5 | The user's look: "step 40 looks good" (2026-11-29) | — |

## Decisions

1. **Run in a parallel session** (the lead, 2026-11-29, on the user's "can we run multiple sessions at once to tackle these issues in parallel?  i want to maximize as much as possible"): this slice's Owns are disjoint from steps
   38 and the other parallel slices'; heavy runs queue on `scripts/heavy.py`; the lead merges and integrates.
2. **Dramatic asks for three Levels and the engine makes them** (task 1, `GraphEngine.descend_levels`, set by
   `stages.attach_rooms` from `EXTRA_LEVELS`; `_descending`, `_deepen`). The rules grow three Levels one way from the
   entrance almost never under 12 rooms, so a part of the graph hung off one same-Level corridor (the deep room's
   first, the smallest) goes down a Level whole: that corridor becomes a stair, none spans two Levels. Moderate and
   Flat keep their bytes; Dramatic reaches three on 360 of 360 measured plans (stock 2-4).
3. **A scarp host's Mouth tries the layout moved across the approach** (task 2, `plan_at`, `_cliff_across`,
   `_toward_far`): when the Tunnel's line misses the face, up to 3 moves across put it on the face (nearest column,
   whole wall, the stretch's middle), each as far toward the way in as the footprint holds, then backed off as step
   37's; a cliff opening within the bar stands, else the Mouth. Only scarp plans that had a Mouth change.

## Follow-ups

- [P-7-47](../../OPEN.md#p-7-47): Dramatic human 12 seed 1 (and the controls' default plan at that seed) takes a Mouth where master took a 308 u
  cliff opening (task 2): its line meets the face, but its three-Level layout moves only 152 u toward the flank (the
  other facings plan no Tunnel), leaving the wall 547 u from the face, past the bar. The layout's reach on a small
  hill, not the cross move.
