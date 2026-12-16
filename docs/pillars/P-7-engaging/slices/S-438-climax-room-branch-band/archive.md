# Archive — S-438 Climax room and branch band

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Climax room and branch band is step 438** Opened from P-7-184 and P-7-188, the two layout gaps step 432 left: the graph layer, worked first.
2. **Classic `branching` judges its dead-end share on the zone as built** (task 2). The fork counted on the room graph before Job B, whose passes can leave a dead end or two more (a loop the conflict pass drops leaves a room in line with one corridor), so a zone forked to 0.39 built up to 0.5. Now when the built zone is over `BRANCHING_DEAD`, the same draw is laid out again with one fork fewer, the rng reset, until it is at or under or no fork is left (`LayoutGenerator._branched`). A zone at or under on its first pass is laid out once, as before, and no other topology changes. The graph layout's fork is left alone: its zones build well inside their wider bands (0.55 and 0.45). A zone already past 0.39 as drawn, with no fork made, stays as drawn (classic fortress 16 seed 37, temple 16 seeds 30 and 37, plain 22 seed 35: in band).

## Follow-ups

- ~~Master 98203c65 fails six golden checks~~: done on master in a8872b64. Texture commit 6e11a356 moved them (each passes at its parent and fails at it); the goldens were re-pinned there, with the tomb build's bytes.
