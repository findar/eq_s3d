# P-7 Engaging every time — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

How layouts, rooms, Districts and outdoor areas work now. Checked against the code at master
`c282884` (2026-12-21, after phase 4 of the re-architecture). If you write rule sets, the authoring guide is
[`docs/TOPOLOGY_RULES.md`](../../TOPOLOGY_RULES.md).

## Two layout engines

`LayoutGenerator` ([`generators/layout.py`](../../../generators/layout.py)) runs one engine behind the `LayoutEngine` seam
([`generators/layout_engine.py`](../../../generators/layout_engine.py)), then the shared steps: routing, elevation, pacing, gating,
Districts and semantics. Graph is the default for `dungeon` and `outdoor_dungeon`. A `city`, and any plan
saved before [step 6](slices/S-6-graph-layout/tasks.md), uses Classic.

| | Classic (`ClassicEngine`) | Graph (`GraphEngine`) |
|---|---|---|
| Rooms | scattered, pushed apart, then joined by a Delaunay triangulation cut to a minimum spanning tree plus some loops (TinyKeep) | grown by graph rewriting: the rule set's recipe of stages applies pattern-to-replacement rules until no placeholder is left |
| Rules | in code | TOML under [`rules/topology/`](../../../rules/topology), checked strictly on load. Base sets [`classic_eq.toml`](../../../rules/topology/classic_eq.toml), [`warren.toml`](../../../rules/topology/warren.toml) and [`linear.toml`](../../../rules/topology/linear.toml) (step 75), plus one per motif since [step 455](slices/S-455-theme-grammars/tasks.md): [`tomb.toml`](../../../rules/topology/tomb.toml), [`delve.toml`](../../../rules/topology/delve.toml) and [`fortress.toml`](../../../rules/topology/fortress.toml). Layers such as [`temple.toml`](../../../rules/topology/layers/temple.toml) live in `layers/`. `themes.toml` gives each theme its base set, layers, `hall` and `adjoin` |
| Placement | the scatter's spread times the hall length | a spring layout, each neighbour on its own wall. Caves sit at any bearing with angled entries; outdoor rooms jitter inside the Envelope; built and hewn rooms keep the row-and-column lattice (the user's choice). A theme's `hall` scales the run and its `adjoin` share opens some rooms straight into each other ([step 459](slices/S-459-hall-variety/tasks.md)) |
| Levels | one | whole-number Levels from `above`, `below` and `level` relations. `may_overlap_in_plan` stacks rooms. Verticality scales the vertical rules: flat is one Level, moderate takes them as written, dramatic doubles them |
| Climax | pacing's deepest room | the rules' `deep` room, moved to the deepest room (`deep_to_far_end`, [step 432](slices/S-432-deep-climax/tasks.md)) |

[Step 390's review](slices/S-390-layout-review/design.md) measured the Graph layouts against stock Classic to PoP dungeons.
At 16 to 30 rooms, loops, dead ends, hubs and depth fell inside stock's spread. But the zones were smaller, the climax
often sat near the entrance, the way in rarely changed height, twelve themes drew only three graph shapes, and
Districts flattened the graph. All eight of its proposals were taken (its archive's Decisions 2 and 3), and all
eight have landed:

- 1, 3 and 8 (the climax at the deep end, the way goes down, `branching` that branches): [step 432](slices/S-432-deep-climax/tasks.md) and
  [step 438](slices/S-438-climax-room-branch-band/tasks.md). See "The climax and branching" below.
- 2, a grammar per theme: [step 455](slices/S-455-theme-grammars/tasks.md).
- 4, Districts that keep their loops: [step 456](slices/S-456-district-shapes/tasks.md).
- 6, drops outside Districts: [step 457](slices/S-457-drops/tasks.md).
- 5, stock-sized dungeons (the room cap is now 60): [step 458](slices/S-458-stock-size/tasks.md).
- 7, halls that vary: [step 459](slices/S-459-hall-variety/tasks.md).

Step 455's look passed on 2026-12-23; step 459 still waits on its look.

## Scale

A zone takes 1 to 60 rooms (`MAX_ROOMS` in [`ai/schema.py`](../../../ai/schema.py)) by every way in: the controls, the
CLI's `--rooms` and the page ([step 458](slices/S-458-stock-size/tasks.md)). Stock dungeons run 20 to 30 rooms and up
to 77; every zone type builds and passes the walk gate at 60, the slowest in under two minutes. The page's room
input starts at 16, a stock-sized first build.

Rooms and corridors are sized from the resident race's body height H. Rooms are 2.5 to 10 H tall and 8 to 20 H
across. Their sides spread as stock's do: the 5th to 95th percentile runs 0.66 to 2.1 times the median, 26 H at most.
Corridors are 3 H wide and 2.5 H tall.

`hall_length` (0.5 to 3) scales the Graph run, the Classic scatter and the outdoor gap. Below 1, rooms still keep a
corridor width apart. On the Graph run, a theme's `hall` in `themes.toml` multiplies it too: 0.35 for a warren or a
wizard's lair, 1.5 for a mine delve ([step 459](slices/S-459-hall-variety/tasks.md)). Under about 0.35 the run's
separation floor holds a hall near 5.5 H anyway. A theme's `adjoin` share (up to 0.3) lets plain links on one Level
open straight into each other, a doorway apart with the doors in line (`embed.adjoin_pairs`). A short-hall build
places its way in as a room of its own first (`embed.way_in_room`), so the entryway still has room.

`size` shifts rooms within the race's bands, and the `cave` Purpose shifts footprints from
[`styles/cave.json`](../../../styles/cave.json).

## Pacing and gating

Pacing reads roles from the graph: `entrance` (nearest the way in), `hub`, `deadend` and `climax`, with
`graph_depth`. Locks are advisory `GateSpec`s, placed so every key is reachable before its lock (the solvability
invariant; threshold Gates first in a districted zone). Neither roles nor locks become geometry; an Export turns a
Gate into an EQEmu door.

Gating runs after the water columns and hidden walls are chosen, so those never see the gates. `layout.gate_bars`
keeps a lock off a water column, off a hidden wall's corridor and off the corridor of a room reached only by a swim.
It also keeps a key out of such rooms. So a lock never changes the TER ([step 425](slices/S-425-lock-geometry/tasks.md)).

### The climax and branching

Pacing picks the deepest room as the climax (per District, counted from the District's entrance). Job B's passes
after it can shorten the way there: a link through a third room makes that room a waypoint, and the conflict pass
drops loops. So the crossing pass (`_split_shortens`) and the conflict pass steer by how short they would leave the
climax (`_climax_short`). Where the climax still moves once the corridors are built, the pass is laid out again
from the same rng state with that room forced as the climax (`_climax_force`, up to `CLIMAX_RELAYS` = 2 times).
That way the room is sized (`CLIMAX_FOOTPRINT` 1.6, ceiling 1.5), typed and floored as the climax from the start
([step 438](slices/S-438-climax-room-branch-band/tasks.md)).

If it still moves, the climax goes to the farthest room as built (`_climax_to_far_end`,
[step 432](slices/S-432-deep-climax/tasks.md)). That room takes the role, the boss, the boss room's type, its hints,
encounter and light, and since step 459 the type's ceiling too (`semantics.retype_ceiling`). It is never a water or
lava room.

Since [step 440](slices/S-440-climax-size-small-wings/tasks.md), a graph climax that a room of its District
outgrows by more than `CLIMAX_FOOTPRINT` squared grows in place to `HALL_LEAD` (0.64) of the biggest room's floor,
keeping its own shape (`layout_engine.climax_groups`, `GraphEngine._grow_in_place`). After it, 13 of 1262 graph
climaxes were still off that bias ([P-7-189](OPEN.md#p-7-189)). The zones whose climax still moves after the relays
are mostly intrusion zones ([P-7-190](OPEN.md#p-7-190)).

classic_eq's main path stage (0.12 of the rooms) is led by `descent`, so the way to the deep end goes down a Level
about twice at 30 rooms. Dramatic doubles only the vertical rules that open a Level (`scale_vertical`) (step 432).
The classic layout has one Level, so its route changes none ([P-7-183](OPEN.md#p-7-183)).

`branching` forks side ways into dead ends until 0.39 of the rooms are dead ends (stock's Sebilis,
`BRANCHING_DEAD`), moving only links that no loop runs through. The graph engine forks the grown graph
(`fork_branches`); the classic layout forks its placed graph (`_branch_out`). "Fewer loops" lands on it (step 432).
A classic zone that is over the band as built is laid out again with one fork fewer (`LayoutGenerator._branched`,
step 438). A loopy zone forks little ([P-7-185](OPEN.md#p-7-185)). A draw whose floors span under 8 u after the relax
gets its height on its longest climbable bridge (`_top_up_flat`).

A wing layer (a `[wing]` table: tag, rooms, near, chance, finish) lays out no rooms of its own. The base set grows
the zone to exactly its room count. Then, after `deep_to_far_end`, each wing claims one grown side branch of 2 to 4
rooms whose every link out goes to one gate room (never the entrance or the deep room), and tags it
(`generators/topology/wings.py`, [step 439](slices/S-439-wing-budget-boss-types/tasks.md)). An always-on wing in a
small zone with no free branch takes a smaller claim instead, so a wing may be one room (`wings.fallbacks`,
step 440). A zone whose forks made no hub re-hangs one side way onto a three-link neighbour (`fork_branches`). A
boss type stands only on the deep room: the loader refuses a `[[purpose]]` entry that names one for any other kind
(step 439).

## Districts ([`generators/districts.py`](../../../generators/districts.py))

Districts are off by default. Turn them on in the Controls box or with `--districts`. A dungeon of 8 or more rooms is
cut into 2 Districts (3 from 14 rooms) by a tree cut of the room graph, before pacing, so each District gets its
own climax.

Since [step 456](slices/S-456-district-shapes/tasks.md) the cut keeps loops: it drops as few links as any whole cut
can before it balances the sizes. The relationship shapes the cut (`districts.cut_shape`): sequential and
abandoned_vs_active Districts form a chain, factional ones hang as wings off District 0, and intrusion takes any
cut. Where no cut that meets the size floor takes the shape, the cut is free and the build notes
`district_shape_relaxed`. The graph engine lays the relationship into the grown graph before placement
(`layout_engine.shape_districts`): it drops every link between two Districts and lays one Threshold each, and Job B
keeps that cut. An abandoned District then loses half its loop-closing links, recorded in `DistrictSpec.collapsed`,
and every room stays reachable.

Each District has a Purpose (by relationship: `sequential`, `factional`, `abandoned_vs_active`, `intrusion`, or
pinned), a palette, a light mood, a race and a Threshold corridor. Each District has its own light, and the two ends of a
Threshold never light alike; each District's boss room is its climax, so a second cave District gets its crystal grotto
boss too ([step 62](slices/S-62-district-looks/tasks.md)). Since [step 22](slices/S-22-district-looks/tasks.md) a room's wall style and
decor follow its District. Since [step 31](slices/S-31-district-races/tasks.md):

- **Race per District**: the race sizes its District's rooms, corridors and decor. A giant District's halls run at
  the base length, as every race's do (`semantics.RACE_HALL_LENGTH` holds no race, so each runs at 1). The giant's
  old 3 times ran its halls at a p50 of 20-22 H against a giant zone's own 6.8-8.5 H; now they run at 7.4-7.5 H
  ([step 393](slices/S-393-hall-lengths/tasks.md)). A link between Districts is sized in the smaller race (capped
  at 164 H).
- **A link between two races of different sizes is the smaller race's, end to end**
  ([step 389](slices/S-389-intruder-links/tasks.md)). A door keeps a share of its wall off the room's corners
  (`layout.corner_margin`, [step 391](slices/S-391-door-places/tasks.md)). In an intrusion zone a Threshold between them is a breach too,
  and a breach's host is the larger race's room (the lower District id only when the sizes match). So the smaller
  race is always the digger, whichever District the plan named the intruder. Elsewhere the link takes the smaller
  room's style, ground, rock and roof, with a frame at the larger room's door and no seam on it.
- **Intrusion**: a younger District breaks into its host by up to 3 breaches, best effort, and its decor spills
  into the host rooms.
  - Seats and breaches: seating and breaches read one bound from the Districts' own halls, seats are counted on the
    rooms' final sizes, and a clash keeps an intrusion's last breach ([step 120](slices/S-120-breach-marks/tasks.md)).
    A race-less intruder is seated the same way ([step 133](slices/S-133-raceless-seats/tasks.md)). One left with no
    breach in reach is seated again once floors are set ([step 142](slices/S-142-seat-heights/tasks.md)). The breach
    pass reads the bound the seat counted ([step 146](slices/S-146-breach-bound/tasks.md)).
  - Where breaches go: a breach is laid only where the crossing and conflict passes, run on a copy, keep it, every
    pair's first before any second ([step 149](slices/S-149-breach-leftovers/tasks.md)). A pair still without one,
    or short of a later link, tries a U-shaped detour out of other walls ([step 150](slices/S-150-breach-walls/tasks.md),
    [step 295](slices/S-295-seat-count-judge/tasks.md)). Step 295's seat count asks the same judge, and counts a
    stair past the bound the pass would lay ([step 299](slices/S-299-seat-count-low/tasks.md)). After that, a hub at
    the degree cap moves a hall away, or its own link's door moves wall ([step 169](slices/S-169-threshold-door/tasks.md)).
    An intruder with no seat tries again counting stair pairs and the giant-goblin gap window, and a hall in a first
    breach's way hangs from another room ([step 187](slices/S-187-breach-leftovers-4/tasks.md)). A stair's routes
    are planned only as far as its pick ([step 190](slices/S-190-wide-seat-cost/tasks.md)), and so are a reroute's
    ([step 196](slices/S-196-reroute-cost/tasks.md)).
  - Breach stairs: a breach stair is laid within its bound as built first, and a longer one only where nothing else
    gives its pair a link ([step 203](slices/S-203-breach-stair-bound/tasks.md)). A link past the hall cap counts as
    none ([step 208](slices/S-208-judge-hall-cap/tasks.md)), and such a link's stair takes a clear route within the
    cap first ([step 214](slices/S-214-unstacked-cap/tasks.md)). A stair breach gives way to the pair's breach on
    one Level where one stands ([step 245](slices/S-245-giant-third-link/tasks.md)). A longer stair breach runs no
    longer than its bound plus its climb's flights and landings, on the first clear route within that cap
    ([step 279](slices/S-279-stair-tier-cap/tasks.md)). That cap holds on the finished zone through every reroute,
    and a seat counts its own Threshold in its host room ([step 282](slices/S-282-cap-as-built/tasks.md)).
  - Levels: an intruder's Levels sit near its host's ([step 217](slices/S-217-near-districts/tasks.md)). Those that no
    flat link holds climb its own storeys, and a breach between near floors is tried first
    ([step 226](slices/S-226-shared-levels/tasks.md)). An intruder whose breaches only long stairs reach is seated by
    near floors ([step 227](slices/S-227-near-seats/tasks.md)). A floor move that stands keeps the stair reroutes its
    conflict pass made ([step 231](../P-2-traversable/slices/S-231-pit-gap/tasks.md)). A seat may stand by or under
    another Level's rooms that clear the Slab ([step 232](slices/S-232-seat-under-levels/tasks.md)); its count
    spends the rooms that earlier pairs' breaches use under the cap ([step 236](slices/S-236-seat-cap/tasks.md)).
- **Drops**: 1 in 10 links between Districts is a one-way drop (6 to 80 u). Since
  [step 457](slices/S-457-drops/tasks.md) a graph zone drops other links too: a rule's edge may carry a `drop`
  chance, and the build picks the high end once the floors are known. A drop parts its floors and never climbs to
  its lip: where the floors stand closer than the drop, the lower room sinks or the upper one rises (`_floor_room`).
  The walk gate no longer needs strong connectivity. Every room must be reached from the entrance, and a climax must
  be reachable from every room (`layout.one_way_reach`, shared by the gate and the layout). A drop that keeps a way
  back is still preferred, and the sidecar's `oneway` lists the drops that don't. An intruder is entered one way as
  a whole only when every drop of its pair lands in it. An `abandoned_vs_active` Threshold that drops is never
  locked. Only `linear` builds stock's share of about 1 link in 10 as drops; the other base sets build 1 to 2 %
  ([P-7-199](OPEN.md#p-7-199)).

A pair whose every link but one drops into its intruder marks that flush link as its drop return (`drop_returns`,
labels only), and a stair breach across Levels is laid in a zone with no District race too
([step 114](slices/S-114-raced-drops/tasks.md)).

The Map's label searches (`mapview._region_inside`, `mapview._grid_spot`) test a region a row at a time, measure
distance only off it, and try room labels nearest first in chunks. So a label lands where it did at a fraction of
the cost (raced seeds 2001-2010 went from 33.1 to 0.7 s, [step 353](slices/S-353-label-speed/tasks.md)).

## What a room holds ([`room_layouts.py`](../../../generators/room_layouts.py), [`room_scales.py`](../../../generators/room_scales.py), [`transitions.py`](../../../generators/transitions.py), [`rules/rooms/`](../../../rules/rooms))

- **Scales**: Finish (its wall style), Structure and Clutter, each a Weights array over 0 to 10. Layers write them:
  the default, race, theme, overlay, room kind and type, wing, and `[[when]]` conditions. Their product blends as a
  geometric mean. A room leans toward its neighbours by a Coherence, stopping at a District or wing edge.
- **Features**: solid structure (pillar, boulder, dais and kin, [`generators/room_features.py`](../../../generators/room_features.py))
  placed by recipes ([`layouts.toml`](../../../rules/rooms/layouts.toml)) off the Spine, the paths joining a room's
  doors. The gate judges them.
- **POIs**: advisory spots in the sidecar. A throne's boss and a shrine plinth's altar stand on the dais top
  ([steps 103](../P-2-traversable/slices/S-103-cut-faces/tasks.md) and [111](slices/S-111-altars-refusal/tasks.md)).
- **Transitions**: where two rooms' styles meet, a corridor carries a Seam, Frame or Breach
  ([`transitions.toml`](../../../rules/rooms/transitions.toml)).

Who picks what is set by [step 372's design](slices/S-372-rule-features/design.md), as its archive Decision 5 amends
it. The graph rewrite decides how rooms join and gives each node its kind and its tags
([`rules/tags/tags.toml`](../../../rules/tags/tags.toml)). [`rules/rooms/purposes.toml`](../../../rules/rooms/purposes.toml)
turns kind, theme, race and tags into the room type, so a rule that wants a particular room tags its node. The
type's recipe decides what is built inside, and decor and materials come last. The recipe half is not built yet:
cracks, basins, seeps and lava channels are still chosen in code ([P-7-162](OPEN.md#p-7-162)).

The graph half's movement features come from the rules ([step 454](slices/S-454-graph-tags/tasks.md)). A rule's
replacement edge may carry `chance = { swim = p }` (a stair built as a water column), `{ hidden = p }` (a corridor
behind a hidden wall) or, since step 457, `{ drop = p }` (a one-way fall). Each is drawn from its own stream off the
grow's, so a chance never moves the rooms. `hidden` is settled once the graph is grown (`rewrite.settle_hidden`).
`rewrite.tag_violation` keeps the entrance reaching every `deep` room without `swim` or `hidden` edges, and every
room but a secret dead end without `hidden` ones. The Hidden walls control scales the `hidden` chances
(`layout.HIDDEN_SCALE`: none 0, few 1, many 4.5). The entrance node's `way_in` weights pick the entryway's shape;
every base set asks for stock's Z 8, L 11, straight 9, U 1, winding 5. The layout builds each tag where it fits and
lists the rest under the sidecar's `swim.plain` and `hidden.plain`. An engine with no rule graph (a city, a
classic-layout dungeon) keeps its old draws (`SHAFT_SHARE`, `HIDDEN_SHARES`, `ENTRY_WEIGHTS`). `breach` waits for
the graph to grow its Districts.

Floor features beyond step 246's lava pool are designed in [step 320](slices/S-320-floor-features/design.md): pools
of every liquid, sunken floors and pits (always with a ramp out), and a ranked lava set (steam, lavafalls, a channel
under a Bridge, islands). They were built in [step 328](slices/S-328-floor-features-build/tasks.md):

- `semantics.pool_form` reads a pool's kind from its stem (`lava_`, `fissure_`, `pool_`, `basin_`, `slime_`), and
  every pool reader takes them all.
- `sunken` and `pit` Features cut the floor with steps or a ramp out.
- A forge can take a lavafall, an island with a footbridge, or a channel under a Bridge (no steam emitters yet).

Hidden walls (drawn, passable panels, as in Mistmoore and Lower Guk) are designed in
[step 325](slices/S-325-hidden-walls/design.md): on District links, ways to a climax or treasure room, and loop
shortcuts, one-way where a drop backs them ([P-7-5](OPEN.md#p-7-5)). They were built in
[step 329](slices/S-329-hidden-walls-build/tasks.md) and are off by default (`hidden_walls` none, few, many).
A `CorridorSpec.hidden` panel is a 2 u slab of passable `hidden_` faces in the room's wall texture. Panels are
placed secret room first, then loop shortcut, climax back way and District link. A one-way panel is the slab with a
solid far face: the plane facing the way in is passable, the one facing out has `flags` 0
([step 340](slices/S-340-hidden-wall-ends/tasks.md)). A shortcut or climax panel hides both its doorways
(`geometry.hidden_ends`). The walk gate reads a `hidden_` face as open, and the Map draws one-way. A panel can stand
over a drop, and `gate_oneway` and `solvable` read it. Only a secret room hides behind a panel alone.

An edit adds or takes out each pool kind (basin, slime, fissure) as the build seats a room's feature pool, one per
room; a basin or slime pool is refused in a room with water. An added lock keeps its key out of rooms reached only
through a secret room's hidden wall ([step 332](slices/S-332-edit-pools-locks/tasks.md)).
Edits know the entryway: `add_room`'s gap, `_join_halls` and `_relink` read the room links without it, and a resize
of the entrance room carries the passage's zone lines ([step 361](slices/S-361-entryway-edits/tasks.md)).

A room's sunken floor or pit is carved before its solids, after the recipe's leading altar dais or plinth, from its
own stream. It tries its arrangement's spots, then the 8 clear-floor cell centres nearest the first
(`_clear_spots`), and keeps a body's radius off a placed POI ([step 333](slices/S-333-cut-fit/tasks.md)). A crack is
overlapping convex pieces of one stem seated as one (`_seat_crack`); a giant's forge gets one straight cut. A
feature pool's outline follows its room's wall style: built gives a rectangle, rough a dug pit, hewn as before, and
lava keeps its shape. A channel under a Bridge shows past both sides of its deck, and a room's own pool is seated
before its feature pools ([step 339](slices/S-339-cracks-and-basins/tasks.md)). A built basin sits square in its room,
lined up with its dais or altar ([step 371](slices/S-371-basin-symmetry/tasks.md)).

## Light and the way in

A dungeon starts in an entryway, as 24 of 28 surveyed Classic to Velious zones do: a level passage out of a free wall
of the entrance room to a dead end with an end wall, with the zone-in near that end
([step 346](slices/S-346-entryways/tasks.md), survey in its [design](slices/S-346-entryways/design.md#what-stock-does)).
It is a `CorridorSpec` with no `to_room` and an `entryway` shape. It is built last from its own salted rng, and is
never a room or a pacing edge. It is 20 to 45 H long (`ENTRY_LENGTH_H`) at the race's corridor width and height,
with the entrance room's materials and the zone's ceiling.

Step 346 drew a Z or an L. The shape is now drawn at stock's spread, Z, L, straight, U or winding, from the entrance
node's `way_in` weights (`layout_engine.way_in_shape`; `ENTRY_WEIGHTS` where no rule graph ran). The fit pads half
the passage's width from rooms, corridors and stairwells on its storey, and keeps the walk gate's `CONFLICT_CELL`
rule. It tries the drawn shape, then the others, on every wall with no door (facing away from the rooms first),
both turns, and the doorway at the wall's middle, then slid. Then it tries 0.75 and 0.5 of the length and the band's
floor, before the build goes without one.

The legs and corners are drawn too ([step 369](slices/S-369-entry-turns/tasks.md)): a Z's two stubs differ, and a U's
and a winding passage's legs are drawn from the same rng. Each corner draws a bend at stock's spread; under 85
degrees the corner is cut across, turning by the drawn angle at one end of the cut and easing round the rest at the
other. The spec keeps each corner in `CorridorSpec.turns`, and the mesh and the maps follow `routing.entryway_line`;
every reader of legs still sees square legs. A cave's entryway keeps the bends its wound walls give it
([P-7-165](OPEN.md#p-7-165)). After every drawn try the fit tries the plain shape, so no fewer builds get an entryway.

The safe point sits on the centreline, max(15% of the length, 3 H) from the dead end, 5 u over the floor
(`ENTRY_LAND`, `ENTRY_LAND_MIN_H`). The first zone line, a `zoneline` region 2 H deep, stands against the end wall.
The sidecar's `layout.entryway` names the corridor, shape, legs, length, width, room and wall. Cities (their gate is
the way in) and outdoor dungeons (entered from the ground) get none (`ENTRY_ZONE_TYPES`).

The entryway's landing has a ZON light, `entry_light`, built from the spec (`builder.entry_light`). It sits on the
centreline 20 u on toward the first room, 1.6 H over the floor, and reaches 70 u in that room's colour, as stock
lights its zone-ins (27 of 35 Classic to PoP landings are in a light's reach). A room's Props that no light reaches
share `decor_fill_<n>` lights, which come and go with the decor ([step 363](slices/S-363-entry-light/tasks.md)).

Both maps mark the zone-in at the spec's safe point (`eqmap.zone_in_mark`). The in-game map gets a black size-3
`Zone_in` label. The Map gets a green ring and dot on the Way in layer, a `zone in` legend row and a label placed
last ([step 364](slices/S-364-zone-in-marker/tasks.md)). The 3D view lights a zone by its own ZON lights: the 8
nearest the camera, in a fixed pool of `PointLight`s refilled every 12 u of travel, with a dungeon's sun and fill
dimmed. The GLB's materialless decor, Site and tree meshes load as non-metal (`scene.ts` `dielectricDefaults`,
[step 370](slices/S-370-view-lights/tasks.md)).

## Landscapes

The area is made first, and what attaches to it is fitted after ([step 35](slices/S-35-outdoor-area/tasks.md)). The
area's plan may read the dungeon's room count and race to size itself, but the dungeon never reshapes the area.
Defaults come from stock ([`scripts/stock_outdoor_area.py`](../../../scripts/stock_outdoor_area.py), 62 open Classic to PoP outdoor zones).

- **Extent** ([`generators/wilderness/matrix.py`](../../../generators/wilderness/matrix.py)): a wilderness's longer
  side is drawn in its Size's band (`WILDERNESS_SIZE_BANDS`: small 4000-4800, medium 4800-7100, large 7100-10500,
  huge 10500-13900 u; unset picks the band 15/25/25/15). The shorter side is that over an aspect drawn from stock's
  (`WILDERNESS_ASPECT_QUANTILES`, p50 1.21, at most 2.6), either way round (`draw_zone_extent`, called from
  [`ai/expand.py`](../../../ai/expand.py)). An outdoor dungeon's zone is its Size's side (800/1200/1700/2500 u;
  unset picks one) at the 5 stock outdoor dungeons' aspect, and never smaller than what holds its host
  (`draw_outdoor_zone_extent`, `host_zone_size`). Both count cells at the side a cell builds at (`built_cell_size`,
  160 u), so the band holds the built terrain. Within stock's range (a host up to the huge Size's side), each Size
  above small stands two matrix cells over the one below, its aspect stretching it two cells past that, so the Sizes
  differ at every host. A host past that range keeps a square zone, never under the longest side an in-range host's
  zone reaches at that Size (small 2700, medium 3300, large 3600, huge 3900 u), so a bigger host never gets a smaller
  zone ([step 66](slices/S-66-outdoor-fixes/tasks.md), [step 72](slices/S-72-outdoor-sizes/tasks.md)). On Rim edges
  that leave the approach unbacked (no mountain behind the hill), the hill stays centred and
  `host_zone_size(edges=...)` grows the zone until the half zone in front of it keeps the entrance gap
  ([step 66](slices/S-66-outdoor-fixes/tasks.md)).
- **The entrance gap and the Spawn** ([step 42](slices/S-42-entrance-gap/tasks.md)): the way in keeps at least
  `ENTRANCE_GAP` of level ground before the Rim's foot on its approach side. That is 352 u, stock's outdoor dungeons'
  p50 from a way in straight out to the walkable edge. A backed approach moves the hill back by whole built cells,
  as far as the back mountain allows, until the gap holds (`gap_cells`), and those rows stay clear of cliff bands
  and lava. The Spawn stands on the approach about `SPAWN_WALK` (708 u, stock's p50 walk from a safe point to a way
  in) out from the way in's foot, never on the Rim's ring.
- **Lava by theme**: the interior lava patch is drawn only when the plan's element is lava or its
  Purpose is `lava_forge` (`wants_lava`).
- **The area read once** ([`outdoor_dungeon.py`](../../../generators/outdoor_dungeon.py) `area_world`): the World
  that `outdoor_dungeon_spec` builds rides beside the spec, and every later step (the plan, `tunnel_doors`,
  `sidecar_block`) reads it. A spec read from JSON makes its World once from its payload.
- **The host hill** is sized before the dungeon is laid in (`host_for`). The footprint the dungeon needs is
  `interior_side`: 2.5 times the square root of the room count, in medium room sides of the race. The hill region is that plus 48 u each side, and at
  least 1.8 times it (`matrix.host_hill`), never under the default hill. The zone grows by what the hill's reach grew
  (`host_zone_size`).
- **The dungeon** is laid out inside an Envelope ([`envelope.py`](../../../generators/envelope.py): the hill's
  footprint, a floor limit, and the surface less a Rock_Cover). Rooms go only down from the Tunnel's Level.
  `plan_dungeon` lays each layout out again moved toward the way in (`toward_approach`, `toward_envelope`), as far as
  the Rock_Cover over every room holds. Rooms and corridor legs bound the move, and the re-lay fits its own
  stairwells ([step 68](../P-9-engineering/slices/S-68-speed-flakes/tasks.md)). It keeps the farthest move with as
  many rooms. Entrance candidates take the shortest Tunnel, then the least digging. A stacked tall race's floor limit
  is deep enough for its stack under the footprint's approach edge (`stack_depth`). The hill never moves.
- **The way in**: on about 1 seed in 3 (`SCARP_SHARE` = 46/131) the host hill carries a scarp, a frozen face of about
  110 u over a level foot on the approach side, and the dungeon cuts a **cliff opening** into it (`KIND_CLIFF`:
  height over width 0.48-4.43, p50 1.65; the Apron digs at most 1 u). Otherwise the way in is a **Mouth**
  (`KIND_MOUTH`): the Tunnel at the race's corridor width, flaring at most 45 degrees to a drawn width (48 u by default,
  32-96 u) and rising to a drawn height over width (0.25-1.97, p50 0.61). A Mouth that doesn't fit is tried 0.8
  narrower, then one cell wide. The map's "Way in" layer marks it.
- **The scarp at the hill's reach** ([step 36](slices/S-36-area-followups/tasks.md)): the face builds no farther out
  than the hill's reach on any approach (`SCARP_REACH`), and the flank in front of it is cut to the level ground. A
  face stands as tall as its race's cliff opening needs (`scarp_face`: giant 209 u, dragon 201 u, the default about
  110 u). The hill behind rises to its top as a cuesta's back within `SCARP_BACK_GRADE` (`_scarp_back`), and no
  cliff opening is planned under 0.48 of its width.
  - The Tunnel bar: a Tunnel that runs past the bar (the flank plus two cells, 380 u) tries the plan's next layout,
    then its nearer Entrance and the fallbacks, and never stands past it. On a scarp host a long plan is first laid
    out again moved across the approach (`_wide_moves`, [step 107](slices/S-107-deep-scarps/tasks.md)), and a plan
    with none within the bar is refused ([step 101](slices/S-101-tunnel-bar/tasks.md)). The retry plans the tries
    whose entrance wall reaches nearer the way in first (`_reach_gap`, `_facing_gaps`; a try whose layout raised reads
    gap -inf and is planned first, [step 66](slices/S-66-outdoor-fixes/tasks.md)), and keeps the first under the
    bar. A layout draw whose rooms miss the Envelope is rejected before its corridors
    ([step 37](slices/S-37-entrance-followups/tasks.md)).
  - Cliff openings: a scarp host whose plan would take a Mouth is laid out short of its move toward the way in, up
    to 3 times (`_cliff_shortfall`), so its Tunnel climbs to the face's foot and the way in is a cliff opening. One
    whose Tunnel's line still misses the face tries up to 3 moves across the approach (`_cliff_across`) and keeps the
    first cliff opening within the bar ([step 40](slices/S-40-levels/tasks.md)).
  - An unpinned generate whose area strands playable ground draws a fresh seed.
- **Levels at Dramatic** ([step 40](slices/S-40-levels/tasks.md)): the engine knows how many Levels the Verticality
  asks for below the entrance (`descend_levels`, Dramatic 3, set in `stages.attach_rooms`). `_descending` prefers a
  one-way graph that reaches them. Where none does, `_deepen` moves a part of the graph hanging off one corridor down
  a Level, so that corridor becomes a stair and no corridor spans two Levels.
- **Sites** ([`generators/sites/`](../../../generators/sites), [`rules/sites/`](../../../rules/sites)): the World posts
  point `site` Sockets on good ground in Groups (a per-biome `groups` block; for plains, a Clark–Evans clustering
  ratio of 0.50-0.95, where 1 is random and lower is more clustered). The Sites stage draws a kind by biome and
  Inhabitant weights (human, orc, gnoll, centaur) and takes Groups whole, the next drawn uniformly from those left
  (`placement.py`); a Group starts only on ground that is still clear. There are 11 Structure kinds and camp, hut,
  farmstead, watchtower, shrine and ruin recipes. A recipe's lines of one rank go biggest Structure first, and a
  cluster line takes the fitting spot nearest a Structure already standing, so a farmstead keeps its barn and
  stands round its corral. A line may name stand-ins (`instead = { structure = chance }`): a shrine's monument is
  an altar stone 15% of the time ([step 53](slices/S-53-sites/tasks.md)). Site kinds come out in stock's shares, the Group
  drawn after the kind, and each World offers every recipe's ground, the biggest first, so a big recipe fits an outdoor
  dungeon too ([step 60](slices/S-60-site-weights/tasks.md)). Dense places at least as many POIs of
  each purpose as Normal. A Site point on the approach band moves off it
  ([steps 86](slices/S-86-outdoor-followups/tasks.md) and [94](slices/S-94-approach-tunnel/tasks.md)). The band
  (`approach_band`) runs across anywhere a Tunnel can leave a room on the footprint, and along to the footprint's
  edge plus the Tunnel bar plus the Apron. A start that took the biggest need there (seed 29's only farmstead point)
  is followed by one more off it ([step 72](slices/S-72-outdoor-sizes/tasks.md)). The Tunnel keeps off Switchback
  stairwells ([step 94](slices/S-94-approach-tunnel/tasks.md)).
- **No ground cut off**: the area's cliff band is laid whole, or a cell at a time when laying it whole would
  strand playable ground from the Spawn (see P-2's design, "Landscapes").

## Quality ([`generators/quality.py`](../../../generators/quality.py))

`measure(spec)` reads the room graph only: `cyclomatic`, `max_degree`, `dead_end_ratio`,
`critical_path_ratio`, `branching_factor`, `elevation_range`, `elevation_levels`, `role_diversity`,
`room_type_diversity`, `size_cv` (the spread of room sizes), `district_balance` and `climax_depth` (step 432). The
bands (`BAND_TABLE`) are keyed by zone type, layout, room count, verticality and District count. They are one-sided,
on each metric's dull side, and set so at most 1% of ordinary Draws fail (0.5% for an outdoor dungeon). Zones under
4 rooms are unbounded, a graph of 6 has no bound on `role_diversity` (a mine lays only three kinds of room at that
size, so every one was refused), and the rows run to 60 rooms, the cap since [step 458](slices/S-458-stock-size/tasks.md).

A random-seed generate redraws a failing plan before building, up to 32 Draws (about 1.03 per generate on
average). A pinned seed, a rebuild or an edit is built anyway and marked degraded (`quality_outside_bands_pinned`,
`quality_degraded`, `edit_outside_bands`). The page shows a banner with no close button and lists the metrics that
are out of band.
