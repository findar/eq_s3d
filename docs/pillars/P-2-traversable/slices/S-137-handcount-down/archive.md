# Archive — S-137 Hand-count down

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A hand-count stair walked down is the stair walked up from its foot, and the gate asks every stair the corridor's full height: least headroom walked down 10.2 to 15.0 over 64 fixtures | `b2bd4ca4`, `f8296fde`, `66d4bfcf` |

## Decisions

1. **Hand-count down is step 137** (the user, 2026-12-02: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A hand-count stair walked down is the stair walked up from its foot** (task 1, P-2-57,
   `MeshBuilder._add_stepped_corridor`, as step 131's `_stair_flight`): a riser at each tread's start, the first at the
   leg's upper end, the last tread flush with the floor below, the ceiling on the same pitch line; its risers face the
   lower tread. The oracle's landing check puts the end riser at the stair's upper end (it was the high-coordinate end):
   an Owns note, as `_stair_failures_spec` is `classify_corridor`'s.
3. **The gate asks every stair for the corridor's height** (task 1): `check_connector` asks a hand-count stair over its
   treads, the carry leg's built span less 1e-3 at each end (its end risers stand at the leg's ends, where a room's or
   a bend's floor begins); a planned stair keeps step 131's span.
4. **Measured** (task 1): step 118's 240 builds pass the gate before and after (240 of 240) and hold no hand-count
   stair, so no golden changed. On 64 two-room hand-count stairs (rise ±10 and ±24, 5 and 12 steps, X and Y, both walk
   directions, straight and on a Z jog, corridor height 15) the least headroom over a tread walked down is 10.2 u
   before, 15.0 u after; walked up 15.0 u both. The new gate on step 131's builder fails all 32 walked down; on this
   builder 24 of 32 pass each way, as before (the rest riser too tall). One test asked the old asymmetry:
   `test_stepped_lbend_meets_both_room_floors` (its carry leg descends along +X) now asks the top riser at the upper
   opening (`66d4bfcf`).

## Follow-ups

- **No generated zone builds a hand-count stair**: step 118's 240 builds and a spec scan of 640 plans (dungeon, temple,
  fortress and cave themes, classic and graph, seeds 1-40, both verticalities) hold 0 (no cramped planned stair,
  no `steps > 0`). The fix is measured on two-room fixtures; it reaches a zone only through a hand-written or LLM plan
  with `steps > 0`, or a cramped leg.
