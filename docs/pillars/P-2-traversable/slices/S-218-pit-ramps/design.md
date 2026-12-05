# Design — S-218 Pit ramps (roadmap step 218)

Written at master `42900e41`. Requirements: [S-218-Req-1](requirements.md#s-218-req-1) (a digging race
climbs by a dug pit), [S-218-Req-2](requirements.md#s-218-req-2) (it walks and is safe). Gotchas:
[LESSONS](../../../../LESSONS.md), "Geometry / fields".

## Which races dig

A race digs when its home theme is a warren: the `[races]` table of
[`rules/topology/themes.toml`](../../../../../rules/topology/themes.toml), the race data the planner
already reads for a race's home (step 48). That is **goblin, kobold, gnoll, troll and ogre**. The others
build: giant and sarnak (fortress), lizardman (temple), froglok (sunken ruin), and dragon (cave: a
dragon finds its cave, it doesn't dig it). `geometry.digs(race)` reads the table, so a race added to it
with a warren home digs with no code change.

## Where a pit replaces a built stair

A climb is dug when **either of its two rooms' race digs** (`LayoutGenerator._race_of`, a District's own
race or the zone's): a digging District's own climbs, its breaches and its Threshold into another
District (seed 2033's goblin breach into the giants' fortress is the goblins' hole), and every climb of a
dungeon whose race digs. The layout marks it (`CorridorSpec.pit`); the builder lays the pit where one
fits, else the turning stair it would have built. Only a climb that folds is a pit: a climb short enough
for one straight flight on its leg stays a flight (a dug straight ramp is a follow-up). A water column
never takes a pit's climb.

The layout prefers a route that holds the pit: of a dug climb's candidate routes (`_stair_candidates`),
the first that is clear and holds a pit, else the first clear one as before. The pit is laid where its
square overlaps the rooms and the route's other legs no more than the Switchback's stairwell would, so
no route a layout keeps today is lost to a pit.

## The pit's shape

The pit is a square stairwell beside the carry leg, framed as a spiral's (`_spiral_frame`): the walk
turns out of the leg's low square onto the pit's floor, climbs a ramp cut round the pit's wall, and turns
back into the leg's high square, a dividing wall between the two doorways. The doorways are a corridor
wide where the leg holds two, else half the leg, no narrower than a Switchback's narrowest lane
(`least_lane`, 10/6 H). Inside the square:

- **The shaft**, an open core from the pit's floor to the roof, its least radius drawn in 0.9-1.6 H.
- **The ledge**, the ramp, 1.8-2.3 H wide lip included (a corridor is 3 H), cut into the wall. Its laps
  stack: each lap's floor is over the lap under it.
- **The grade** of the walk line (the ledge's middle) drawn in 0.24-0.34 (13-19°; a corridor's ramp is
  at most 0.5). The lap count is the one nearest that grade whose laps clear and whose floor stays under
  the slope cap below; a pit that can't widens its shaft by a quarter, up to six times, then the climb is
  a built stair.

Each is drawn per route (`_route_draw`, as a well's kind), so it changes with the seed and the layout,
builder and gate read one pit. **It reads as dug**: round every lap the wall's radius wanders ±0.3 H,
the ledge's width ±0.2 H and the grade ±25 %, each a sum of whole-lap waves (2, 3, 5 a lap for the wall),
so no lap is a circle and every lap climbs the same. By the doorways the wall eases out to the square
over 0.3 rad. The lip heaps up and down by 30 %.

The sizes, at master `42900e41`'s corridor sizes (`semantics.corridor_size`), on the tests' rooms:

| Race | H | Corridor | Lap rise at least | Lip | 5 H climb | 12 H climb | 30 H climb |
|---|---|---|---|---|---|---|---|
| kobold | 5 | 15 × 12.5 | 13.3 | 3.5 | 42-43 u square, 1 lap | 40-42 u, 3 laps | 40-43 u, 6 laps |
| goblin, gnoll | 6 | 18 × 15 | 16.0 | 4.25 | 47-49 u, 1 lap | 48 u, 3 laps | 45-47 u, 6-7 laps |
| troll | 8 | 24 × 20 | 21.3 | 5.7 | 68-72 u, 1 lap | 67-70 u, 3 laps | 61-69 u, 6-7 laps |
| ogre | 9 | 27 × 22.5 | 24.0 | 6.4 | 77-81 u, 1 lap | 69-79 u, 3 laps | 63-76 u, 6-10 laps |

A stock spiral is a 46 u square at p50 and 55 u at p90 (step 38's survey): a goblin's pit is a spiral's
size. Seed 2033's 240-266 u goblin climbs take 8-11 laps.

## Headroom between laps

The laps stack, so each lap's floor must stand a corridor's height (2.5 H, the race's) and a slab (the
stair tower's, `TOWER_SLAB_H`, H/6) over the floor a lap under it: a lap climbs 2.67 H at least (16 u for
a goblin). `pit_clears` asks it at every section, the low doorway (under the first lap's end) and the
high one (over the last lap) included; the gate asks the corridor's height over every walked point
(`check_connector`, as for any stair since step 131). Because every wave is whole-lap, a lap climbs the
same from any section.

## The ramp's surface

The ramp is cut in sections about 3 u long on the walk line (at most 0.25 rad), each climbing under
`MAX_SEG_RISE` (2.5 u) so the walk agent's 3 u step-up joins them (LESSONS, "A ramp must be
SUBDIVIDED"). Every floor triangle stays under `PIT_SLOPE` (tan 0.75, 37°; the agent's cap is 40°),
the inner edge (the steepest, its run shortest) included, either diagonal. The ramp meets the pit's
floor and the high doorway flush, so the gate's walk sees no riser at all.

## A fall off the inner edge

A fall to the pit's floor would hurt past step 193's `SAFE_FALL` (9.5 u; the laps over it fall the whole
climb). So a **rubble lip** runs along the shaft's edge wherever the drop past it is over a riser (2 u):
a heap `RAIL_H` tall (4.25 u for a human, 0.71 H, over the walk agent's 3 u step-up for every race, the
kobold's 3.5 u included), up to 30 % higher in places, leaning in over the ledge at 57° or steeper so
no one stands on it. The high doorway's edge over the lap under it (the dividing line) has the same lip.
Where there is no lip (the first lap's foot) the drop is under 4.5 u. A shallower pit or more pits would
lose the stacked look the user asked for; the lip keeps it.

## What changes

Task 2 (the pit ramp):

- `generators/geometry.py`: `StairLayout`'s pit fields; `digs`; `_pit_shape` (the draw, the laps and
  sections), `_layout_pit` (the placement, path and profile), `pit_point`, `pit_clears`, `pit_drop`;
  `MeshBuilder._add_pit_ramp`; the `pit` flag through `stair_layout`, `_layout_stair`, `_emit_route` and
  `add_corridor`.
- `generators/zone_spec.py`: `CorridorSpec.pit` (the JSON carries it only when set).
- `tests/test_pit_ramps.py`.

Task 3 (pick by race), the module that chooses a climb's kind is `generators/layout.py`:

- `LayoutGenerator._facing_cor` and `_u_cor` mark a dug climb (`_dug`); `_shape` takes the first route
  that holds the pit; `_choose_shafts` leaves a pit dry; `_make_shape`'s memo key reads the flag.
  Nothing else in the file: step 217 changes District heights there at the same time.
- `generators/builder.py`: `stair_shape` names it `pit` (the Sidecar's connector record).
- `generators/eqmap.py`, `generators/mapview.py`: the map labels (`Pit_ramp`, "pit ramp").
- Tests where a digging race's zone changed.
