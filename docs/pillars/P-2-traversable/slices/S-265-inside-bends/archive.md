# Archive — S-265 Inside bends

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A corridor line's rise is spread by each run's span across the strip (`routing.run_spans`, `line_run`, `path_zs` with `hw`), so every run climbs at one grade, inner edge included; `_set_entries` and `route_clear` cap by that run: corridors over 0.5 16 (to 1.62) to 1 (0.5012, a relax residual), steepest line face 0.282 | `08e5dc30`, `04548eb0` |

## Decisions

1. **Inside bends is step 265** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A line's rise is spread by span, not by centre-line length** (task 1): `routing.run_spans` (each run's least distance across it, section to section, the inner edge of a bend) and `routing.line_run` (their sum between the run-outs); `path_zs(line, from_z, to_z, hw)` spreads the rise by spans, so every run of a line climbs at rise / `line_run`. A cap alone could not hold it: a held line's short run after a sharp turn (0.31 u inner edge) climbed at 1.62 with the line at 0.095. Caps on a line read `line_run`: `_set_entries` and `transitions.route_clear`. Owns widened: `generators/routing.py`, `generators/geometry.py` (`_add_winding_leg`'s flat ends, the seam cut), `generators/transitions.py` (`path_pieces`, `route_clear`, the held cuts), `generators/edit_tint.py` and `analyzer/traverse.py` (`path_zs`'s `hw`), `tests/test_walls_mixed.py` (rough recaptured). Winding legs unchanged (none over 0.5).

## Follow-ups

- **A Z jog a hair past a width carries the relax residual** (dungeon graph 20 moderate seed 7 corr_19): its jog 0.007 u past the width carries 0.0037 u, a floor face at 0.5012, within the cap's 0.01 tolerance (`_relax_elevation`); not a bend's inner edge.
