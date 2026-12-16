# P-5 EverQuest look and feel — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

Checked against the code at master `c3d9b99` (2026-11-27, the commit that opened the project-docs spec). The lessons of the removed signed-distance-field
cave pipeline (voxel size 12, no decimation, floor clamping) are kept below, in
["Notes from the removed cave pipeline"](#notes-from-the-removed-cave-pipeline),
for anyone who rebuilds natural geometry that way.

## Measured from stock

| What | Where | Used for |
|---|---|---|
| Style profiles | [`styles/dungeon.json`](../../../styles/dungeon.json) (10 zones), [`cave.json`](../../../styles/cave.json) (8), [`outdoor.json`](../../../styles/outdoor.json) (8), [`city.json`](../../../styles/city.json) (6) | geometry ranges, `fidelity.edge_median` (about 12–14 u), lighting, regions, `textures` (texel density per surface, and bands of measured texture statistics) |
| Biomes | [`styles/biomes.json`](../../../styles/biomes.json) (plains only) | wilderness ground layers by slope, height, moisture; their lines ([step 248](slices/S-248-jittered-ground/tasks.md)) and the regions' edges ([step 254](slices/S-254-region-edges/tasks.md)), a scarp's back and ends too ([step 262](slices/S-262-scarp-edges/tasks.md)), its back ramped into the hill ([step 266](slices/S-266-scarp-notches/tasks.md)) and its ends down to the flank ([step 269](slices/S-269-scarp-ends/tasks.md)), wander by seeded noise, drawn by place so a local edit changes only the ground, trees ([step 258](slices/S-258-local-redraw/tasks.md)) and Sites ([step 261](slices/S-261-sites-by-place/tasks.md)), and the World's points they stand on ([step 267](slices/S-267-points-by-place/tasks.md)), beside it |
| Vegetation | [`styles/vegetation.json`](../../../styles/vegetation.json) (plains grassland: broadleaf, conifer, sapling) | tree kit |
| Surveys | `scripts/*_survey.py`, [`analyzer/style_builder.py`](../../../analyzer/style_builder.py) | room sizes per race (body height H), walls, tunnels, decor bands, Sites |
| Race homes | [step 394](slices/S-394-race-homes/design.md)'s survey of stock race homes, Classic to PoP (scripts in the scratch folder, not the repo) | the race build profile: per race, room height in H, size mix, shape shares, finish, door width and placement, rooms opening into rooms, ceiling profile, floor relief; mirroring dropped as a race field (symmetry follows from the shape template, finish and axis placement). Each race's values come from a named baseline by fixed rules ([step 395](slices/S-394-race-homes/design.md#profile-values-step-395)): dwarf Thurgadin, dark elf Najena, giant Kael (Permafrost and Sol B read beside it), kobold the four warren zones, troll Oggok in H, orc between goblin and Thurgadin |

A survey that reads a generated zone builds its walk surface with the zone's spec and refuses one without it
([step 76](slices/S-76-decor-readers/tasks.md)).

[`analyzer/inspect.py`](../../../analyzer/inspect.py) prints a zone's metrics against its profile. Light density reads 0 in
profiles because most stock dungeons are lit by light models placed in the zone, not ZON lights: accurate,
not a bug.

## Textures ([`generators/textures/`](../../../generators/textures))

- Material names are `<Texture_Set>_<Surface>` (`gnoll_temple_wall`, `wild_plains`,
  `liquid_water`); shader `Opaque_MaxCB1.fx`.
- Provider per surface (`factory.get_provider`): a room surface with a recipe
  ([`styles/texture_recipes.json`](../../../styles/texture_recipes.json)) gets the **recipe painter** (dressed stone, brick, flagstone,
  cobble, cave rock, planks, plaster, ice, sky); otherwise the **placeholder painter** (base colour,
  a pattern per surface class, the name in a 5×7 font). `EQ_S3D_TEXTURE_PROVIDER` = `procedural`
  or [`ai`](../../../ai) overrides. Trees and Structures have their own painters. The **library** mode draws Kenney's CC0
  Retro Textures Fantasy (`generators/textures/library.py`) ([step 219](slices/S-219-library-textures/tasks.md)), the default for
  every zone type: a surface draws its pick, else its recipe, else a Placeholder ([step 241](slices/S-241-library-default/tasks.md)).
  Dry grass recolours the grass picture to straw ([step 257](slices/S-257-grass-pictures/tasks.md)).
  Ground textures fade over one quad where two ground layers meet, wilderness and outdoor dungeon hosts alike
  ([step 268](slices/S-268-ground-blend/tasks.md), [step 271](slices/S-271-host-blend/tasks.md)), cut hard at a wall
  steeper than 75 degrees and listed by their first texture's mode ([step 272](slices/S-272-blend-edges/tasks.md)); the
  ground beside the zone line's road fades into it ([step 274](slices/S-274-path-blends/tasks.md)), and an outdoor dungeon's
  merged TER keeps no unused vertex ([step 275](slices/S-275-notch-copies/tasks.md));
  every surface is built or natural and a blend joins only natural to natural, so a built floor meets natural ground
  with a hard seam ([step 278](slices/S-278-material-kinds/tasks.md); its [design](slices/S-278-material-kinds/design.md)); covered
  tiles lie only where a cause stands: a dug breach's two-row band, a ruin's band, an abandoned floor, a collapse's
  patch ([step 281](slices/S-281-covered-floors/tasks.md), [step 284](slices/S-284-cover-causes/tasks.md)), drawn from the floor's
  picture or recipe with the ground over it ([step 285](slices/S-285-covered-modes/tasks.md)), a band about stock's 29 u
  deep in one or two whole-tile rows ([step 288](slices/S-288-band-depth/tasks.md)), dirt as packed earth in recipe mode
  ([step 289](slices/S-289-earth-recipe/tasks.md)), on a built room's own tile grid from its wall corner
  ([step 292](slices/S-292-room-floor-grid/tasks.md)), a built corridor's running on from its room's at one door
  ([step 296](slices/S-296-corridor-floor-grid/tasks.md)) and an 8 u sill on the door line where it can't
  ([step 301](slices/S-301-door-sill/tasks.md)), every build's floor seams counted by class in the sweeps
  ([step 294](slices/S-294-sweep-floor-seams/tasks.md)), outdoor dungeons' with the Mouth as a doorway
  ([step 297](slices/S-297-outdoor-seams/tasks.md)), on the TER the build wrote ([step 298](slices/S-298-seam-report-cost/tasks.md)); other texture changes are still hard seams, as surveyed in [step 247](slices/S-247-texture-transitions/design.md); a seam corridor's texture changes at the finer room's door
  ([step 249](slices/S-249-door-line-seams/tasks.md)).
- Painters are tileable and pure; output is graded toward the theme's classic median and into
  the band between its 10th and 90th percentiles (`conformance.grade`). UVs repeat at the profile's texel density
  (`MaterialSpec.texel_density`), in EQ's Direct3D UV convention.
- Diffuse only: [`core/ter.py`](../../../core/ter.py) can write `e_TextureNormal0`, but nothing calls `add_normal`.
- The GLB preview carries each material's DDS and the TER's UVs; lava glows (emissive, [step 251](slices/S-251-glowing-lava/tasks.md)).
  Water is see-through with a sheen in the GLB (alpha blend, two-sided), and the viewer swaps in a drifting procedural
  ripple and normal map (`web/src/water.ts`); the `.eqg` is unchanged ([step 51](slices/S-51-preview-water/tasks.md)).

A wall's texture runs on across its pieces ([step 435](slices/S-435-wall-strip/tasks.md)): a passage's wall pieces
carry the run from one to the next and straight halls start world-aligned; curved walls (a spiral stair's newel and
well, a pit ramp's wall and ledge) take `u` from the distance along them; an Outline wall loop closes its run at its
sharpest corner; a rough leg's side counts from both ends toward its sharpest bend; a pillar restarts world-aligned at
a turn over 10 degrees; and a broken opening's rim strip is unfolded triangle by triangle. `tests/test_wall_texel.py`
holds every wall face to its material's texel scale and every shared edge to a whole repeat.

A built (laid-tile) room is sized in whole tiles across, so covered bands on both opposite walls end in whole tiles
([step 311](slices/S-311-whole-tile-rooms/tasks.md)). Library floors vary per tile (wear, stain, size and colour jitter),
so their repeat is hard to spot ([step 317](slices/S-317-floor-variety/tasks.md)); the variety is seeded by the pack picture, so two materials drawing
one picture meet with no seam ([step 337](slices/S-337-floor-seam/tasks.md)).
A breach passage takes its intruder's floor and walls from the host's door, its opening in the host's wall broken
(jagged jambs, a ragged head) ([step 314](slices/S-314-breach-entry/tasks.md)); an abandoned District's covered floor
carries into its laid corridors and stairs ([step 316](slices/S-316-covered-halls/tasks.md)); a ruin's debris is
heaviest at its door and thins to a ragged edge ([step 319](slices/S-319-ruin-debris-fade/tasks.md)). Texture scale by
builder race is designed in [step 315](slices/S-315-race-texture-scale/design.md) (`max(1, (H/6)^0.75)`, larger-motif
textures from 1.4x a human's height) and built in [step 327](slices/S-327-race-scale-build/tasks.md): a District's
materials carry its race word where its scale differs from the zone race's, `builder.material_density` multiplies the
theme's density by that race's scale (a giant x2.65), the library swaps in the big-motif pictures from 1.4x, a built
room is whole tiles of the scaled floor, and a corridor between two races takes the smaller race's scale.

A breach breaks its host's wall rather than cutting it ([step 336](slices/S-336-breach-break/tasks.md),
`geometry.add_breach_break`, after every corridor): the wall over the hole is clipped away and the brick re-laid on a
ragged outline within the cut's ends, up to 6 u over its head, the intruder's rock behind it, a rubble spill in the
passage only, and no face round the hole looks up as a ledge; a floor of tiles wider than a band takes no breach band.

Where ground layers meet, a shared vertex shows two textures only where the quads round it hold or show three
layers. A quad that gives way to the ground round it and whose own layer shows at no corner fades between its
corners' two, laid as the one it fades from (`settle_blend`, [step 352](../P-9-engineering/slices/S-352-test-bars/tasks.md)).
A quad whose corners would show three layers has one or two corners moved to a layer a quad round them holds, where
that lowers the three-layer quads; one still showing three fades between the two that leave the third to its own
family (grasses; dirt, mud, path; rocks) (`_two_layers`, [step 358](slices/S-358-dry-dirt-edge/tasks.md)). One
two-texture fade per triangle can't take a point where three grounds meet, so three are kept from meeting
(`ground_fringe` on the quads, `_ground_fringe` on the corners, by `FRINGES`): where a patch's border holds dirt and
mud or the road, the grass touching the mud or road is laid as dirt (a river bank runs water, mud, dirt, grass); where
a patch of another family is bordered by both grasses, the grass touching it is laid as dry grass. Only the road's
mouth, where road, dirt and mud meet, keeps a hard edge ([step 367](slices/S-367-green-dirt-corner/tasks.md)).

An abandoned floor's dirt is heaviest at its sources, its doors to natural ground (a covered room's door onto a
natural corridor, a covered hall's end in a natural room), and falls off with the distance walked through the doors
(`covered.source_share`, `source_doors`, a stair's drop counted twice) at `SOURCE_FALL`, ragged by the floor's noise;
the drifts fill the rest at `SOURCE_LOW`, a floor no source reaches wears only those, and a hall reads each point's
height, so a stair tower's lower flights lie as far as their walk down ([step 356](slices/S-356-dirt-sources/tasks.md)).
Inside an abandoned floor a crack (a `fissure`), a basin dug as a rough pit, a collapsed gallery's debris and a door
onto a `ruined` District's built floor are sources too (`covered.floor_sources`); a basin laid in a built room is
none, a source of water, not dirt (the user at 360.2). A breach onto tiles too big for a band (a giant's) spills a
fade from its hole at `SOURCE_FALL` (`covered._breach_fade`); smaller tiles keep their two-row band
([step 360](slices/S-360-breach-dirt/tasks.md)).

## Walls ([`generators/wall_styles.py`](../../../generators/wall_styles.py), [`rules/walls/`](../../../rules/walls))

A Graph room keeps its Box and draws an **Outline** inside it from Cells: Voronoi for `rough`,
uneven-cornered facets for `hewn`, a grid for `built`. Walls are plumb; floors and ceilings move
but stay flat at each Throat. Corridors and textures follow their room's style. The style comes
from the room's Finish Scale (see P-7's design, "What a room holds"), which in a districted zone follows its District.
Classic-layout rooms stay rectangles.

A shaped room keeps its notches by its doors. A grid room's corner Cell whose outer triangle the Core, a Throat or a
door's collar reaches into has its slant moved toward the Box's corner until it stands `FACET_CLEAR` (1 u) off them
all (`_corner_reach`, shared with the facet room's corner cuts), the Cell whole where a leg falls under `LINK_MIN`
([step 383](slices/S-383-grid-notches/tasks.md)); over step 355's sweep the shaped rooms drawn as a plain Box went 32
to 2 (both voronoi), with no strip at a door and no new lip. A voronoi room's corner Cell that a door's floor reaches
is cut at 45 degrees on the shorter of its legs along the Box's sides, held off that floor the same way, the cut's
three corners pinned against the wall's wander (`_voronoi_corners`, [step 385](slices/S-385-blob-notches/tasks.md)):
no shaped room draws as a plain Box, and lips by a door went 188 to 116.

A rough wall holds still by a door only to the door's collar (`DOOR_RUN` 6 u), takes a knee there and a free step
`DOOR_STEP` 3 u on, and goes back on the wall's plane only where it would leave a lip (`_door_steps`); a Core side
under `SLIVER` off a door's jamb moves onto it (`_snap_core`), so no hairline Cell is left
([step 388](slices/S-388-door-wander/tasks.md)): over step 355's sweep the rough door sides on the plane went 0.534
to 0.450, with lips held at 13. A plain rough passage's mouth is dug out of its wall (`room_mouths`): each end
splays `MOUTH_SPLAY` 2.5 to 4 u along the wall each side and `MOUTH_HEAD` 1.5 to 3 u over the top, back to the
passage's own section over `MOUTH_DEPTH` 2.5 to 4 u, and the room's wall opening widens to match. A side stays square
where it would cross another door, the wall's end, a collar or raised relief, or where the room is too low; a framed,
breached, stepped or shared door keeps a square mouth. A breach passage's ceiling ends at the rim's face
(`_trim_breach_head`), so no gap shows under the broken wall ([step 392](slices/S-392-dug-mouths/tasks.md)).

A doorway frame stands only where the rules mean a door: a frame the transition weights draw is kept only where an
end room's table in [`rules/rooms/transitions.toml`](../../../rules/rooms/transitions.toml) says `door = true` (today
a vault's Door_Spot, in the tomb, mine delve and lava forge); any other is a plain opening, and a Gate frames nothing,
so a lock never changes the TER. A frame takes a doorway material, not the wall's: `[doorways]` in
[`rules/doors/themes.toml`](../../../rules/doors/themes.toml) lists each theme's pack pictures, best first, and the
frame takes the first that neither room's wall nor its corridor's draws (`doorway_<stem>_wall`, tinted to its own
picture's mean colour): timber in caves, mines, warrens, fortresses and war cities, dressed stone trim elsewhere
([step 428](slices/S-428-doorway-frames/tasks.md)).

Every room Outline is held to one **shape contract** ([`generators/outline_contract.py`](../../../generators/outline_contract.py),
[step 396](slices/S-396-shape-contract/tasks.md)): the walk gate's verdict (`gate`), every door reaching the main floor
(`doors`), no lip beside a door (`lip`), no sliver a body can't enter (`sliver`), the narrowest floor at least the
corridor's width plus 1 H (`narrow`, 3 H + `CLEAR_H`), the floor at least `FILL_FLOOR` of the Box (`fill`), and for a
pit, well or shaft's slot: on the floor, 1 H clear of walls, the floor round it joined, not in the narrowest part, and
a pair lined up in plan. Each rule calls a check the generator or gate already makes. A Hypothesis test
(`tests/test_outline_contract.py`) draws shape, complex, Box size, race height and doors through `WallStyle.draw`;
known breaches are strict xfails by rule and complex, so a fix turns its pin green. A new shape is done when it passes.

A room's shape is data, a **template** in [`rules/shapes/templates.toml`](../../../rules/shapes/templates.toml), read by
[`generators/shape_templates.py`](../../../generators/shape_templates.py) ([step 398](slices/S-398-shape-templates/tasks.md)):
a union of axis-aligned parts (`ellipse`, `diamond`, `capsule`, `rect`) in the Box's unit coordinates, each with a
`min_width_h` of at least 4 H, plus `turn`, `mirror` and the hewn room's `facet` shares. The template's distance field
(the least of its parts') orders the Cells a voronoi or grid room joins to its floor; a `Placement` (a flip, then
quarter turns) lays it on the Box, today from the room's random flip and the Box's long side. `outline.SHAPES` is the
templates' names, read on first use, and an unknown name raises. Today's five (blob, long, cut, ell, cross) draw
exactly as their old per-shape formulas did.

A hewn room is cut from its template's parts unless the template's `facet.outline` says `box`
([step 400](slices/S-400-template-parts/tasks.md), `outline._facet_parts`): each part's polygon (round parts as
octagons) is cut to the Box, and a square corner no other part covers is cut by the `facet` shares of the wall no
other part covers, with the Box path's door rules. The Box is split into convex pieces along the parts, the Core,
Throats and collars and each door's clear way (`_door_clear`), so a door on a side the template leaves empty takes
only its own way; a part's wall leaving the Box's side under 45 degrees near a door is held to 45 (`_steep_by_doors`),
pieces off the floor split side by side join again (`_join_convex`), and a notch under `PASS_MIN` along a side is
floor. Today's five say `box` and keep their shares. The topology rules' shapes are `auto`, `rect` and the template
names (`topology.graph.SHAPES`), read from the rule files, so a template added only as data is a shape everywhere.

A dog bone, a T and a clover say what they must measure as built (`reads` in the template, read by
`shape_templates.reading` on the floor's grid): a bone's waist at most 0.5 of its narrower end; a T's stem at most
0.5 of its bar's length and its bar at most 0.6 of the Box deep; a clover's three leaves pinched to at most 0.55 of
the nearer leaf's reach, each leaf at least half outside the circle through its wider pinch. Such a shape is drawn
only where it reads (`outline.shape_fits`, from `wall_styles.pick_shape`): its Box at least the template's
`min_side_h`, and a way to lay it (flips, a clover's quarter turn) with the doors' Throats, clear ways and slot links
on its parts, still reading with a margin; a room where none fits draws another shape by the style's weights. Its
floor is its parts in every finish: the Core shrinks onto them and a rough or built room's Cells are cut along them
([step 433](slices/S-433-shapes-that-read/tasks.md)). Over seeds 1-160, 176 such rooms drew and all read; they are
rarer than before ([P-5-382](OPEN.md#p-5-382)).

A dais reads its head room over its own box grown by a player's reach (`BODY_RADIUS`), taking the most floor lift
and ceiling drop the mesh draws there (`room_layouts._over`), not a 16 u square that takes in the wall's own ceiling
fall; so a low room keeps a wall dais wherever 1.5 H stands over it (seeds 1-20: low rough rooms keep one .35 to .65,
hewn .77 to .88) ([step 410](slices/S-410-low-room-daises/tasks.md)). Low rough rooms still lose more
([P-5-317](OPEN.md#p-5-317)).

## Winding and clumps

- A corridor with `rough > 0` winds along one centreline door to door (`CorridorSpec.path`)
  where its strip clears everything by a player's half-width, else per leg. Numbers from 113 stock
  tunnels: segments 20–72 u, turns up to 60°, wander 0.2.
- `ZonePlan.winding` (0–2) scales the wander; 0 is straight with square bends.
- Cave Graph rooms leave the lattice at any bearing; about a third of their level edges become
  **throats**: rooms 8 u wall to wall, doors in line.

## The great hall, clashes and roofs

A raced zone's great hall is its hub. The topology draws a stage's `first = true` rules (both classic_eq `deep_hub`
rules and warren's) before the rest, and `embed.crown_hall` gives the huge room with the most links the biggest drawn
footprint, squared to its longer side, every other room held to `HALL_LEAD` 0.64 of its floor; the hall can't grow
past its race's band top ([step 415](slices/S-415-hub-links/tasks.md)). Corridor clashes are moved, not dropped, in
every zone: `_resolve_conflicts` tries one link's doors along its walls, both links together and a stair round the
links in its way ([step 414](slices/S-414-pair-moves/tasks.md)), and only then U-routes; a straight link shifts its doors only in line, a cave takes no U-route and
its door slides only within its throat ([step 416](slices/S-416-unraced-clashes/tasks.md)). A varied race's roof
is step 406's fall in an Outline room and flat in a Box room: step 409's stepped panels read as thin walls and
block artifacts and were removed; no new roof variety may be blocks ([step 418](slices/S-418-no-block-roofs/tasks.md)).

Froglok and sarnak roofs (`semantics.SHAPED_FALL`) lean to one side and fall to the room's ends as stock Guk's and
Chardok's do, a plane and a bowl rather than a dome (`outline.shaped_fall`), held at full height only at each door's
collar and over each Bridge slot (`outline.ceiling_keeps`): over seeds 1-160 froglok's ceiling spread is .51 (stock
.51), sarnak's .45 against Chardok's .59-.86, with far fewer thin roof strips
([step 429](slices/S-429-roof-variety/tasks.md)).

Two links that cross square on one floor, within `JUNCTION_STEP` (2 u) at the crossing's middle, build a junction
instead of a conflict drop, on stacked builds (`routing.junction`, `MeshBuilder.add_junction`): the square sits at
the level passage's height (else halfway), each arm is regraded to it so there is no riser and runs at least
`JUNCTION_ARM` (4 u) past it, and one roof covers it at the taller passage's height with a lintel over a lower one's
arms. The layout, the mesh and the walk gate's `corridor_conflicts` read the one rule, so the gate lets the pair
meet ([step 430](slices/S-430-junctions/tasks.md)). Few crossings qualify (2 over seeds 1-160); a merge, a T or a
route over or under is still dropped ([P-5-368](OPEN.md#p-5-368)).

## The `cave` Purpose

One of the 12 archetypes ([`generators/semantics.py`](../../../generators/semantics.py)). Room types `cave_mouth` (entrance),
`cavern` (hub), `grotto`, `flooded_gallery`, `sump`, `crystal_grotto` (climax), with `passage`,
`collapsed_gallery`, `warren`. Cold and crystal light; damp-rock palette; never lit warm, no
torches, chests or urns; rough walls on most Graph rooms; footprints from [`styles/cave.json`](../../../styles/cave.json) (a
size shift, ceilings kept). Prompt words for caves choose the Purpose, not the zone type.

## Water

A flooded room gets a flat, non-collidable `liquid_water` surface over its whole floor at
0.6 H, and its `AWT` region fills the room up to that line. The gate and decor skip non-solid
faces. A lava room's lava is a pool or channel sunk 1.5 to 3 H under its floor, a vent cone its source, its regions
strips of the lava alone, with a bank round it that the room's grid and Features keep clear
([step 246](slices/S-246-lava-pools/tasks.md)); [step 328](../P-7-engaging/slices/S-328-floor-features-build/tasks.md)
adds the other pool kinds (P-7's design, "What a room holds").

A water column's pour is one sheet: a closed tube from its lip's line to the column's whole top ring, no cap, each
ring point joined to the lip point beside it (`generators/shafts.py` `_pour`, [step 354](slices/S-354-pour-join/tasks.md)).
Every pour curls from level in `COLUMN_POUR_ROWS` (3) rows: a stream's over `COLUMN_POUR` 0.5, a seep's from its
source's crest (no round drawn there) out and down over `COLUMN_POUR_SEEP` 1.0; no swim surface is drawn in the
water. The column is low poly, `COLUMN_SIDES` 8 and a row every `COLUMN_ROW` 12 u, near stock falls' faces per unit
of height ([step 368](slices/S-368-seep-arc/tasks.md)).

## Decor ([`generators/decor/`](../../../generators/decor), [`rules/decor/`](../../../rules/decor))

- **Catalogue**: every model in the install's 293 `_obj*.s3d` archives (4,651 models), in [`rules/decor/catalogue.json`](../../../rules/decor/catalogue.json),
  tagged by Category, kind, Mount, Set, era, collision, suits, condition; the user corrects tags in
  [`rules/decor/tags.toml`](../../../rules/decor/tags.toml). Vertex-animated models frozen; skeletal ones out.
- **Recipes** by tag: [`rules/decor/rooms.toml`](../../../rules/decor/rooms.toml) (by room type, kind, zone type, Site kind),
  [`rules/decor/sets.toml`](../../../rules/decor/sets.toml); layers in [`rules/decor/layers/`](../../../rules/decor/layers) ([`cave.toml`](../../../rules/decor/layers/cave.toml), [`tomb.toml`](../../../rules/decor/layers/tomb.toml)) merged base
  → theme → race → request ([`rules/decor/themes.toml`](../../../rules/decor/themes.toml)); a clash is refused unless the entry says `mode = "add"` or `"replace"`.
- **Placement** ([`generators/decor/placement.py`](../../../generators/decor/placement.py)) reads each room through a RoomContext ([`generators/room_context.py`](../../../generators/room_context.py);
  rooms, corridors except stairs and Bridges, Sites), the same way the gate does, inside stock
  bands of Props per room and Category shares (read with step 110's survey since [step 119](slices/S-119-stock-bands/tasks.md)).
  Its own `decor_seed`, and per-room seeds. A room's frame follows its dominant wall direction, and a POI
  whose near ring is all walkway is dressed off it ([step 145](slices/S-145-odd-room-decor/tasks.md)). A POI's way in is the door
  toward the entrance, nearest breaking ties ([step 148](slices/S-148-poi-way-in/tasks.md),
  [step 151](slices/S-151-entrance-door/tasks.md)); a far end is away from the shallowest doors
  ([step 156](slices/S-156-far-end/tasks.md)).
- **Pack**: used models are copied unchanged into the `.eqg` with one ZON object each and a ZON
  light at each light Prop's flame. Needs `EQ_PATH`; without it Decor falls back to none with a
  warning.
- **Room view** ([`generators/decor/room_view.py`](../../../generators/decor/room_view.py), `/api/room_decor`, [`web/src/roomview.ts`](../../../web/src/roomview.ts)): re-decorates one
  saved room with the rule files read fresh, same seed derivation as the build. A reroll runs the build's
  floor-cut check on the room's new Props against the floor the build kept, about half a second
  ([steps 59](slices/S-59-room-view/tasks.md) and [65](slices/S-65-reroll-speed/tasks.md)). Opening the view draws the room, then warms that
  floor in the background, so a later reroll finds it ready ([steps 69](slices/S-69-first-reroll/tasks.md) and [87](slices/S-87-spec-readers-warm/tasks.md)).
  The server loads the view's models and warms the newest build's floor at start, so a first open takes about 0.14 s
  ([step 92](slices/S-92-room-view-speed/tasks.md)). A Prop that cuts floor moves before it drops, a stacked Prop with its base and
  a Group whole; a reroll judges a moving Prop on the room's own floor where that check proves it
  ([step 121](slices/S-121-cut-moves/tasks.md)); a lone Prop's move also tries the off-walkway spots and the rest of the
  floor ([step 167](slices/S-167-lone-cuts/tasks.md)).

Props draw at stock's median scale, with no 0.5-2 clamp ([step 106](slices/S-106-decor-data/tasks.md)); a big one
that can't fit is refused at the fit checks, never shrunk, and BLOCK models are tagged by what they are in `tags.toml`
([step 110](slices/S-110-decor-scale/tasks.md)). The decor surveys read sky only from the faces stock doesn't draw,
never a built zone's top ceiling (steps 106 and 110). A chamber lays fewer tables and crates (`rooms.toml`
`[weights.kinds.chamber]`). A ceiling model stock hangs upside down hangs turned over (roll pi), its base flush with
the ceiling, and a floor-to-ceiling column takes the scale that reaches 1 u into the ceiling, 0.5 to 2 times stock's,
else its spot is refused ([step 348](slices/S-348-hanging-props/tasks.md)).

A build the page shows warms its room view too (`/api/room_warm`, [step 100](slices/S-100-shown-warm/tasks.md)), and
a warm gives way to a room being drawn; a Prop that cuts floor was first moved, not dropped, in
[step 109](slices/S-109-props-kept/tasks.md). A reroll judges its room's floor alone first and falls back to the whole
floor only when that can't show it cuts nothing, and a wall Prop that cuts floor moves along the wall
([step 112](slices/S-112-reroll-walls/tasks.md)).

A column buries both its ends as deep as stock sinks its foot (`_column_sink`), and a column or a ceiling Prop keeps
its plan `HANG_WALL_GAP` (1 u) off every wall face at the size it takes (`Room.wall_gap`,
[step 357](slices/S-357-wall-spindle/tasks.md)).

The light sits where stock puts it ([step 377](slices/S-377-light-balance/tasks.md)): the room kinds (chamber,
entrance, lair, hall, deep, passage) take a light Weight of 0.37 in `rooms.toml` and webs, a rock or bones and more
furniture in its place; hubs, the boss's flanking braziers (0.6) and `bare` are unchanged. A dungeon's corridors have
a recipe of their own (`[corridors.dungeon]`, `recipe_for(source="corridor")`), drawn once for each 1000 u² of reached
floor at about 4 times stock's survey rates (15 dungeon-style zones: 0.252 lights and 0.683 Props per 1000 u²), since
our corridor contexts hold about a quarter of the floor stock's survey counts as corridor; a cave's layer replaces it.
Floor Props stand within `CORRIDOR_SIDE` (4 u) of a corridor's edge, its middle clear and their plans out of its wall
faces; lights spread evenly no nearer than `LIGHT_SPACING` (38 u), of a model that hangs under the walls' tops. A zone
type with no corridor recipe keeps a light every `LIGHT_SPACING` along its walls. The band test sweeps dungeon seeds 0-80.
A themed dungeon's typed rooms take the light cut through their kind and their own theme's Props in its place, in
their type's recipe ([step 380](slices/S-380-typed-room-swap/tasks.md)): a barracks gear, sacks and stools, a forge a
tool rack and an ore heap, a laboratory a table, a chair and jars, a shrine pews and a rug (no webs), an inner sanctum
a rug and urns, a throne room trophies; types already at their kind's level are unchanged.

Every floor Prop keeps to `HANG_SHARE` (0.75) of the room's height where it stands ([step 382](slices/S-382-low-roof-decor/tasks.md)):
one that would reach past it shrinks, never under stock's `observed.scale` p10, else it stands elsewhere or not at
all. A Dressing model too tall even at p10 gives way to a lower one of its kind (`_Chooser.lower`, tallest first),
so a boss under a low roof takes a lower stalagmite at its back before a smaller-in-plan fallback.

## Wilderness and trees

[`generators/wilderness/`](../../../generators/wilderness): a Design_Matrix of cells (plains, river, cliff, mountain rim, lava,
zoneline gap, water) grown by graph replacement, then noise subordinate to it, hydraulic and
thermal erosion, a sharp-edge upsample, and the **bowl**: mountain slope seal, invisible wall on
the river, zoneline gaps, interior lava. The interior lava patch is drawn only when the plan's
element is lava or its Purpose is `lava_forge` (`matrix.wants_lava`). A zone's extent comes from
the plan's Size at stock's aspect (see P-7's design, "Landscapes"). Trees ([`generators/vegetation/`](../../../generators/vegetation)): procedural `.mod` per species (solid trunk, passable
canopy), placed in groves on ground no steeper than 30°, clear of water, rim, Spawn and exits.

A mountain rim's rock is laid in the plane each triangle faces (UV stretch 10 to 1.01), with a dirt strip where grass
met the wall's foot ([step 321](slices/S-321-mountain-blend/tasks.md)).

A scenic cliff's and the mountain rim's regions are rock layers in the ground blend (`ROCK_REGIONS`, ranked after the
path and before the ground's layers), so ground beside them fades into their rock unless either quad is a wall; water,
river bed and lava keep their hard line. The soft-to-rock line wanders up to `EDGE_WANDER` quads off the grid, never
across a wall (`rock_edge`), and stands on dirt, so grass fades into dirt and dirt into rock
([step 334](slices/S-334-rock-edge-fade/tasks.md)).

The dirt band at a wall's foot wanders: past `FOOT_REACH[0]` a quad reads its wall distance from a quad up to
`EDGE_WANDER` away, so the band's outer line leaves the grid (`generators/wilderness/build.py`,
[step 358](slices/S-358-dry-dirt-edge/tasks.md)).

An outdoor dungeon's Mouth with a flare (a hill mouth or a cliff opening) is an irregular cave arch, not a square cut
(`outdoor_dungeon._rim`): leaning sides, a dropped roof with lips, a rock brow and jambs folded into the notch, each
drawn in its `RIM_*` range and seeded per Entrance. The flare's inner half stays square (`RIM_SQUARE` 0.5), which
keeps it low poly; a one-cell Mouth or one with no flare keeps the square cut
([step 374](slices/S-374-natural-mouth/tasks.md)).

## Notes from the removed cave pipeline

The cave pipeline was removed in [M0](../P-9-engineering/slices/S-M0-hygiene/tasks.md); caves came back as a dungeon Purpose
([step 21](slices/S-21-cave/tasks.md)). The notes below describe that removed field pipeline, not current
code. They are kept VERBATIM, moved from the always-on lessons in project-docs task 4, as hard-won
guidance for whoever rebuilds the natural geometry style (umbrella M5,
[ZG-Req-7](../../umbrella/requirements.md#requirement-7-natural-geometry-style-for-dungeons)) with signed distance fields. The general lesson of the first one,
"structural tests can pass while the 3D view is broken", stays in [`docs/LESSONS.md`](../../LESSONS.md#geometry--fields).

From "Geometry / fields":

- **Automated structural tests can pass while the 3D viewer shows it's broken.**
  The cave backend's `TestCaveConnectivity` reports a single watertight component,
  yet caves still render as disconnected blobs in the viewer. The analysis and
  the render disagree — so for major geometry changes, a passing test suite is
  NECESSARY but NOT SUFFICIENT; confirm in 3D per `docs/ACCEPTANCE.md`. Caves are
  shelved pending a rebuild ("cavify the dungeon layout"); use `dungeon` meanwhile.
- **voxel=12 matches Classic/Kunark/PoP** (~12–14 u median triangle edge, measured
  across real zones). Smaller = too modern/smooth, larger = too coarse.
- **Don't decimate cave meshes.** Quadric decimation collapses the flat walkable
  floor. Control poly count with `voxel` size instead.
- **Walkable floors need deliberate shaping:** chambers are flat-bottomed domes
  (sphere ∩ half-space), wall noise is tapered to near-zero near the floor AND
  clamped one-sided so it can raise bumps but never dig pits below `floor_z`.
  After any lobe/noise blend, re-intersect the chamber with the floor plane.
- **Multi-lobe chambers + smooth-min can bow below the floor** at lobe junctions —
  always re-clamp to the floor half-space afterward (this exact regression was
  caught by the walkability tests).

From "Performance":

- **Localized feature SDFs** (`add_cone_local` / `add_capsule_local`) compute only
  within a feature's bounding box: 97 s → 8 s for large caves. Use these, not
  whole-grid SDFs, when placing many small features.
- **Voxel budget** is capped (~2.5M); `_make_grid` auto-coarsens voxel size for
  sprawling footprints. Account for tunnel wander & chamber lobes when sizing the
  grid or features clip the bounds.
