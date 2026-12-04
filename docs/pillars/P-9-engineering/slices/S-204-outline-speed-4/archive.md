# Archive — S-204 Outline speed 4

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `Outline.contains` finds its pairs by box columns and tests each Cell's fan in one go; `_local_reach` and the seam set-up cut: `outline_checks` 0.70 to 0.59 s over rough seeds 1-5, 40 of 40 verdicts identical | `9728c726` |

## Decisions

1. **Outline speed 4 is step 204** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The same verdicts, containment by box columns and the reach's set-up cut** (task 1). `Outline.contains` keeps
   every Cell's corners in one cycle as long as the most corners (a short Cell repeats its own fan triangles), finds
   its (Cell, point) pairs by x columns sorted by y rank (`_box_pairs`; one y strip under 1,500 points), and tests a
   run of up to 20,000 corner slots at once, a bigger one by corner count (`_in_cycles`; `_in_fans` removed).
   `_local_reach` skips the unique for a sorted floor and marks start components; `_components` counts roots;
   `_grid_pairs` packs its sort key; `_seam_edges` ranks by one argsort and an unstable sort. Rough 30 rooms
   (step 186's builds, rebuilt at master `176e082d`), under the lock: `outline_checks` seeds 1-5 alone 0.702 to
   0.592 s (best of 7); alone, `contains` 204 to 141 ms, `_local_reach` 101 to 75, `_open_seam` 69 to 58; profiled
   1.004 to 0.887 s. Seeds 1-40: OutlineResults 40 of 40 identical, every `_local_reach` (1490), `_open_seam`
   (1200) and `contains` (1490) call identical; walk-gate and outline tests 310 passed.
3. **Owns widened to `generators/outline.py`** (task 1): `Outline.contains` and `_in_fans`, the card's pair test,
   live there, not in `analyzer/traverse.py`. Every answer is the old one, so builds that call it are unchanged.
   The `generators.topology` import in the first `_bridge_slots` call stays: a build has already imported it (most
   of its ~0.18 s profiled was compiling, with bytecode writing off in the agent's shell).

## Follow-ups

- What is left of the rough gate's `outline_checks` after step 204 (seeds 1-5, 0.59 s alone): `contains` 0.14 s
  (half of it the small calls' fixed cost, ~0.4 ms each), `_local_reach` 0.075, `_open_seam` 0.058;
  `_faces_in_room` reads every standable face's centroid once per room (0.11 s profiled, its `contains` calls
  included), and `check_features`' `_clear_at` and `_label_free` ~0.05 s each profiled.
