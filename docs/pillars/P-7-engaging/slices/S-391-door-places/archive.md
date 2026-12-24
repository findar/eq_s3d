# Archive — S-391 Door places

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Keep doors off corners: A door keeps a share of its wall off the room's corners; A pool reads a sliver Throat a cell across; goldens and rooms recaptured | `0676e67a`, `396c0b04` |
| 2 | Acceptance section: Acceptance section for door places | `1db11057` |
| 3 | The look: dropped 2026-12-21: replaced by step 393, plus a test | — |

## Decisions

1. **Door places is step 391**. Opened from open items whose files no step in flight owns.
2. **A door keeps 6 % of its wall off the wall's ends** (task 1, `layout.corner_margin`,
   `DOOR_CORNER_SHARE`): stock's p25 on walls 60 u or longer (16 Classic-PoP dungeons and Kael,
   404 doors; p10/p25/p50 0.013/0.062/0.163 of the wall, 1.7/6.0/14.8 u). Stock gives no floor in
   H (Kael's giant doors sit 1-6 u off a corner as often as others'), so the rule is a share of
   the wall. U-route stair doors (`_u_cor`, mirrored in `embed._stair_rects_drawn`) and straight
   doors across a shared span (`_straight_across`) keep it; a straight pair that can't takes the
   wall's middle. Owns widened to `generators/topology/embed.py` (the mirror, two lines).
3. **A water column's stair is built with no dividing wall** (task 1, `geometry.py`, one argument):
   the build's `_layout_stair` call left `divider` on, so a shaft whose leg was long enough built
   different lanes from `stair_layout`'s (seed 13's corr_6 after its door moved 4 u). Owns widened
   to `generators/geometry.py` for that line.
4. **A pool reads a Throat at least a grid cell across** (task 1, `semantics._throat_cells`), as
   the outline gate reads one at least `THROAT_READ` across: a sliver Throat (0.25 u, cave graph
   dramatic 21 seed 0's room_7 once its door moved) held no cell, so a pool over it passed and
   the gate failed. Owns widened to `generators/semantics.py` for the helper and its two calls.

## Follow-ups

- A resize's door slide (`generators/resize.py`, `_DOOR_MARGIN` 1 u) can still slide a door to
  1 u off its wall's end; it doesn't keep `corner_margin` (task 1).
- Raced graph moderate 16 seed 2006: the warren now sits a giant storey from the giants' room_6
  and its three breaches are stairs of 284-551 u on a 332-338 u climb (before: 225-629 u on an
  83 u climb); seed 2019's second pair is built with two links, not three. The seat follows the
  stairs that now fit; whether it should prefer the nearer floors is the seat's (task 1).
- Resize coverage lost: no outdoor dungeon of 5 or 8 rooms over seeds 1-30 has a U stair slid
  whole whose far door runs out of wall ("stair would no longer fit"); seed 8 1's two cases were
  dropped from `test_a_narrow_slides_a_u_hall_whole` (task 1).
- An Outline can leave a sliver Throat (0.25 u) between a door's Throat and its Core (cave
  graph dramatic 21 seed 0's room_7); the pool check now reads it, but the sliver itself is the
  Outline's (`generators/outline.py`, step 388 in flight) (task 1).

## Notes

- Not seen in 3D by the worker when it landed: seed 2009 dramatic room_1's holes were measured only. Its look was replaced
  by step 393's and a test, so nothing is filed (2026-12-23).
