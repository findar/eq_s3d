# Archive — S-125 Water feeds

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Water feeds: A stream feeds a water column from the level run at its top | `35593345` |
| 2 | Acceptance section: Acceptance for water feeds | `620dc842` |
| 3 | The look: dropped 2026-12-21: replaced by step 368 (the seep passed there) | — |

## Decisions

1. **Water feeds is step 125**. Opened from open items whose files no step in flight owns.

2. **The feed rule** (task 1, `generators/shafts.py` `feed_of`). A water column whose leg runs on level past its
   upper square (its stairwell at the leg's lower end) is fed by a stream down that run: a channel along the
   stairwell side from the pillar's whole side (its mouth) to a spring half a channel width short of the leg's end,
   as wide as the corridor leaves past 1.5 player heights (9 u) of walk, at least 1 H and at most stock's median
   44 u, its floor 2.5 u under the walk (1.5 u of water, waded), its surface the pillar's water line; the pillar
   then falls from that line. Elsewhere a seep from the ceiling, as before. Stock (45 zones): feeds into a drop are
   23/44/58 u across, 6/13/38 u deep; deeper is held back by the gate (follow-up).
3. **Owns widened** (task 1): `generators/shafts.py` (the water column's own module, where geometry.py's
   `_add_planned_stair` builds it) and one line of `generators/edits.py` (a removed room's corridors take their
   `feed_<id>` regions with their `shaft_<id>` ones).

## Follow-ups

- **A swum stream.** Stock's streams into a drop are 6 u deep and more; ours is 1.5 u, waded. The walk gate reads
  each water region as its own pool (`analyzer.traverse.find_swims`), so a channel deeper than the step-up beside
  the walk leaves the pillar's top with no lip a player reaches (tried: corr_22 of dungeon 30 rooms seed 12 failed
  "shaft: no swim joins its floors"). Joining touching water volumes in the gate would allow it.
- **Most columns stay seeps** (63 of 81 in the sweep): 52 have the stairwell at the leg's upper end, so nothing
  level meets the top in its own leg. A stream from the room at the top, or round the route's bend, is not built.
- **The channel is a box cut**, square-edged even in a cave, and its spring head has nothing drawn at it.
- Cave, dramatic, 30 rooms, seed 17 fails the gate on master too (room_10: open seam), unrelated to water.
