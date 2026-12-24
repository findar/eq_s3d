# Archive — S-384 Set tidy

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Tidy the sets: Set tidy: moved seats off lights, one-of sets, defining set counted, far-end fallback | `062ad3ee` |
| 2 | Acceptance section: Acceptance section (mine forge, fortress guard stools) | `f50a50bb` |
| 3 | The look: dropped 2026-12-21: replaced by open item P-5-265 | — |

## Decisions

1. **Set tidy is step 384**. Opened from open items whose files no step in flight owns.
2. **The room tools' move is `placement.move_spots` and `group_moves`** (task 1): the build's floor-cut check
   (`builder.moved_props`) is their only caller; nothing in `server/`, `scripts/` or `web/` moves a Prop by hand. A
   mover now reads the room's other Props as placed (`_Mover.standing`), so `_by_a_light` keeps a moved seat
   `SEAT_LIGHT_GAP` off every standing light and a moved light (floor or wall) off every standing seat, a Group's
   seat members too. No widening of Owns.
3. **A one-of set is a Group whose anchor's kinds are all held once** (`DecorRules.one_of`, task 1): only the
   forge set (its forge). A room draws it at most once, as a defining set or a plain line; `expected` counts it so.
4. **The defining set lives in the rules** (`DecorRules.defining`, task 1); `placement.defining_set` reads it.
   `expected` counts it as placement draws it: at least one while its factor is above 0, its factor without the
   kind's Weights, outside the bare share. `draw-decor`'s rows read `expected`, so they need no change of their own.
5. **A far-end set none of whose models stands at its far end tries `REST_TRIES` (48) more of the free floor**,
   farthest from the way in first, each model again (task 1). Mine delve seed 39 room_3's forge stood at the 12th
   such spot, by its treasure. It runs only where the set would drop, so no other room changes.
6. **Acceptance 384.2 checks fortress seed 2 room_0's stools, not a hand move** (task 2): no move can be made by
   hand, and the build moves a Prop only when it cuts floor, so the test asks that the stools still stand clear of
   the torch, as in 365.1. The move itself is proven by `test_a_moved_seat_keeps_off_the_lights`.

## Follow-ups

- **`expected` now reads a typed room above what it holds**: it counts every bed a barracks' bunks ask for, but the
  rows stand with fewer where they run out (bunks 2.27 beds a set placed against 3 asked, fortress seeds 1-40), and
  the mine's rock cap trims its debris. Sets drawn match sets stood (fortress barracks 1.99 against 1.97, mine forge
  1.00 against 1.00, laboratory 1.32 against 1.30).

## Notes

- Not seen in 3D by the worker when it landed: every count was from placement on the build's contexts. What the look found
  is open item P-5-265, so nothing more is filed (2026-12-23).
