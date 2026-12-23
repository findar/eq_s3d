# Archive — S-349 Prop facing

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Face and clear: Measure which side of each floor model is its front; Props face by their model's front; Features read exactly | `9451355e`, `e7fbbcd7` |
| 2 | Acceptance section: Acceptance section for prop facing | `c2143b95` |
| 3 | The look: dropped 2026-12-21: by the owner's decision D-6 (docs/REARCHITECTURE.md): 349.2, the one test left, judged stock chests' fronts, learned from stock zones, which builds no longer use since step 465 | — |

## Decisions

1. **Prop facing is step 349**. Opened from open items whose files no step in flight owns.
2. **A model's front is measured, not assumed** (task 1): catalogue `front` (`scripts/prop_catalogue.py front`). A
   seat (throne, chair, couch) takes the side away from its tall back (its mesh); other facing kinds take the side away
   from the wall stock puts them by (3+ placements agreeing at 0.6+). Chairs' walls disagree with their backs (stock
   sets chairs at wall tables, front to the wall), so a seat's mesh wins. A spot gives the way to face; the yaw is that
   less the model's front (`Size.front`).
3. **A throne faces the way in; a backed kind backs onto a wall** (task 1): a seat `behind` a POI faces the door it is
   entered by from wherever it stands; a `BACKED_KINDS` model (chest, crate, box, shelf, bookcase, rack, dresser) in
   Dressing faces the way in, and anywhere off a wall spot turns its back to a wall within `BACK_REACH` (3 u). Desks
   are left out (a desk may face its wall).
4. **A Feature is read exactly, except a dais** (task 1): a floor Prop's whole w x d plan keeps `FEATURE_GAP` (0.5 u)
   off every plinth, pillar and boulder (the cells read only their middles, 2 u apart). A dais is floor a Prop stands on
   or by, still read by the cells: exact, a candelabra at a dais's foot had no spot left in two test rooms.
5. **Widened Owns** (task 1): `scripts/prop_catalogue.py` (the `front` subcommand; it writes the catalogue) and
   `generators/decor/catalogue.py` (`Model.front` and its loader), plus the tests that pin the floor-cut build
   (`tests/fixtures/decor_cut_floor_spec.json`, `tests/test_decor_cut_drop.py`, `tests/test_room_tools.py`).
6. **The floor-cut fixture pins room_4's decor seed (19)** (task 1): facing the way in moved its SLTHRONE101 off the
   neck it cut, so the build cut nothing. At seed 19 a CDTHRONE101 cuts the same neck (120 u^2); no zone decor seed
   1-12 cut anything. A reroll "with the build's seed" in those tests is now the room's own seed.

## Follow-ups

- Two models' fronts are by one stock placement only (SLTHRONE101, VSTHRONE301, by their mesh); a crate's front is
  arbitrary where it is symmetric. Worth a look on the prop review sheet.
- Fortress seed 2's room_4 throne now stands in front of the dais (no room behind the boss once kept off the plinth).
  A throne that finds no spot behind could try a smaller seat before standing in front.
