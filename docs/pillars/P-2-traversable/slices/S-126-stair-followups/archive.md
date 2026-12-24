# Archive — S-126 Stair follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Spirals and mid-size climbs: Spirals turn more than once and short towers stagger; Spirals and short towers measured; A water column comes before a spiral; Find the outdoor dungeon's water column by its property | `89e133b5`, `9224d44a`, `18cd0be0`, `f74de581` |
| 2 | Headroom both ways: A stair walked down has a corridor's headroom over every tread; Headroom both ways measured | `b08c396f`, `a53c7362` |
| 3 | Acceptance section: Step 126 stair follow-ups | `bcc2a7ef` |
| 4 | The look: passed 2026-12-23 | — |

## Decisions

1. **Stair follow-ups is step 126**. Opened from open items whose files no step in flight owns.
2. **A stair walked down has the corridor's height over every tread** (task 2, P-2-43): the lid over a planned flight
   runs the corridor's height over the upper floor at every riser, up or down; walked down it is level over the first
   tread and a lintel closes the step down to the next floor's ceiling (`_stair_flight`). A tower's need is unchanged
   (height, a riser and the slab), now for either way.
3. **A short tower staggers its storeys a tread** (task 1, P-2-42, `tower_clears(stagger=True)`, `tower_starts`): where
   two flights in a row clear the corridor's height and the slab but not a riser more, each lane's later flights (in
   walk order) start a tread sooner, so a flight over another has always climbed a riser more. The stairwell is a tread
   deeper a storey past the first. Towers that clear unstaggered are built exactly as in step 118. A human's 32-36 u and
   48-54 u climbs (and 96-98 u climbs whose 4-riser flight leaves one pair 0.04 u short) stack; 24-32 u can't.
4. **A spiral turns as many times as keeps its square smallest** (task 1, P-2-39, `_spiral_radius`, `spiral_clears`):
   every turn must clear the one under it by the corridor's height, a riser and the slab (as a tower's pair); more than
   one turn makes it a tower (`lay.tower`), so the gate's own-tube height and the map's bands read its storeys as a
   tower's; its `near`/`far` carry twice the farthest a floor point lies from the walk line (the reach
   `traverse._route_floor_z_at` reads), so no Owns widening. A human's 102 u climb: 4 turns in a 42 u square.
5. **A spiral may stand inset on its leg** (task 1, `_spiral_axis`, placements `start_in`/`end_in`): its square is
   wider than a tower's two lanes, so at a leg's end it reached into the room the leg leaves; inset, it keeps within
   the leg. The flush placements are tried first, as before.
6. **Spirals at stock's share** (task 1, `SPIRAL_SHARE` from the survey, 7 %; `spiral_pick`): besides where the tower
   overlaps, a stair whose route draws under the share is a spiral where its square overlaps nothing. The draw is a CRC
   of the route's waypoints, so the layout, builder and gate agree and it changes with the seed (as the layout's water
   column share, which uses the layout's rng, a draw geometry has no rng for). Sweep: 57 of 519 dry stairs (11 %).
7. **Spiral fixtures move to 100 u runs, jog 60** (task 1): the kobold's 44 u climb now stacks as a short tower beside
   step 118's jog 90 runs, so the fixtures put a room where its tower would stand; a test now reads a spiral's down-facing
   faces of any slope (its lid is steep by a tight newel).
8. **A water column comes before a spiral** (task 1, the batch 125-129 full run): a water column's stair
   (`cor.shaft`) is never a spiral, so its column keeps a Switchback's stairwell; where the layout planned a spiral,
   `_choose_shafts` keeps the shaft only if that stairwell clears the rooms (Slab over or under), the corridors and its
   own other legs (`_stairwell_clear`), an Owns widening into `generators/layout.py`. The share's draw reads the route
   from its first point, so an outdoor dungeon's layout (laid out, then moved into place) plans the stair it builds.
   Oddragon seed 15's shaft draw falls on a climb whose tower would cut 165 u² into room_3 at its height: a spiral.

## Follow-ups

- **A human's 24-32 u climbs still run flights in a line**: four flights climbing under 16 u a pair can't stack even
  staggered; a quarter-turn stair (stock's "turning", 31 % of big climbs) would turn them at every landing.
- **Stock builds 30 % of big climbs straight and 31 % turning**; ours fold nearly every one (the sweep: 89 % towers,
  11 % spirals, no straight or turning).
- **Spirals come out at 11 %, over stock's 7 %**: the share's draw adds to spirals chosen where the tower overlaps;
  the draw could take the overlap spirals into account.
- **Tight spirals lengthen their landings**: at the least newel the walk line is longer than the flights need, so
  landings run 15-23 u where stock's are 13 u (a human's 44 u climb); a wider newel or fewer turns would even them.
- **The gate still allows a riser less headroom** over a stair (`traverse.classify_corridor`'s "no headroom"); every
  planned stair now has the full height, so the gate could ask it.
