# P-5 EverQuest look and feel — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

This page says how a zone's look is made today: its textures, materials, walls, doorways, Decor
and lights. It was checked against the code at master `c282884` (2026-12-21, after
re-architecture phase 4 removed the prompt layer). Two changes are under way, both in the
[re-architecture plan](../../REARCHITECTURE.md): Props move from your EverQuest install to
asset packs ([step 465](../P-9-engineering/slices/S-465-packs/tasks.md)), and texture art is to
come as texture sheets in packs ([phase 4c](../../REARCHITECTURE.md#phase-4c-texture-sheets-from-packs)).
The project wants no AI-made textures and no art copied from an EverQuest install
([`GOALS.md`](../../../GOALS.md#not-wanted), "Not wanted").

The lessons of the removed signed-distance-field cave pipeline (voxel size 12, no decimation,
floor clamping) are kept at the end, in
["Notes from the removed cave pipeline"](#notes-from-the-removed-cave-pipeline), for anyone
who rebuilds natural geometry that way.

## Measured from stock

| What | Where | Used for |
|---|---|---|
| Style profiles | [`styles/dungeon.json`](../../../styles/dungeon.json) (10 zones), [`cave.json`](../../../styles/cave.json) (8), [`outdoor.json`](../../../styles/outdoor.json) (8), [`city.json`](../../../styles/city.json) (6) | geometry ranges, `fidelity.edge_median` (about 12 to 14 u), lighting, regions, `textures` (texel density per surface, and bands of measured texture statistics) |
| Biomes | [`styles/biomes.json`](../../../styles/biomes.json) (plains only) | wilderness ground layers by slope, height and moisture. Their lines ([step 248](slices/S-248-jittered-ground/tasks.md)) and the regions' edges ([step 254](slices/S-254-region-edges/tasks.md)) wander by seeded noise, and so do a scarp's back and ends ([step 262](slices/S-262-scarp-edges/tasks.md)); the back ramps into the hill ([step 266](slices/S-266-scarp-notches/tasks.md)) and the ends run down to the flank ([step 269](slices/S-269-scarp-ends/tasks.md)). The noise is drawn by place, so a local edit changes only what is beside it: the ground, trees ([step 258](slices/S-258-local-redraw/tasks.md)), Sites ([step 261](slices/S-261-sites-by-place/tasks.md)) and the World's points they stand on ([step 267](slices/S-267-points-by-place/tasks.md)) |
| Vegetation | [`styles/vegetation.json`](../../../styles/vegetation.json): six kits. The plains biome uses `plains_grassland` (broadleaf, conifer, sapling); burnt woods, deep forest, jungle, swamp marsh and winter taiga are shown in the material test zone | tree kits |
| Surveys | `scripts/*_survey.py`, [`analyzer/style_builder.py`](../../../analyzer/style_builder.py) | room sizes per race (body height H), walls, tunnels, decor bands, Sites |
| Race homes | [step 394](slices/S-394-race-homes/design.md)'s survey of stock race homes, Classic to PoP (its scripts are in the scratch folder, not the repo) | the race build profile. Per race: room height in H, size mix, shape shares, finish, door width and placement, rooms opening into rooms, ceiling profile and floor relief. Mirroring was dropped as a race field, because symmetry follows from the shape template, the finish and the axis placement. Each race's values come from a named baseline by fixed rules ([step 395](slices/S-394-race-homes/design.md#profile-values-step-395)): dwarf Thurgadin, dark elf Najena, giant Kael (with Permafrost and Sol B read beside it), kobold the four warren zones, troll Oggok in H, and orc between goblin and Thurgadin |

A survey that reads a generated zone builds its walk surface with the zone's spec, and refuses
a zone that has none ([step 76](slices/S-76-decor-readers/tasks.md)).

[`analyzer/inspect.py`](../../../analyzer/inspect.py) prints a zone's metrics against its
profile. Light density reads 0 in the profiles because most stock dungeons are lit by light
models placed in the zone, not by ZON lights. That is accurate, not a bug.

## Textures ([`generators/textures/`](../../../generators/textures))

- Material names are `<Texture_Set>_<Surface>` (`gnoll_temple_wall`, `wild_plains`,
  `liquid_water`). The shader is `Opaque_MaxCB1.fx`; a ground blend uses
  `Opaque_MPLBlendNoBump.fx`.
- Which picture a surface draws is decided in `factory.get_provider`. The first of these that
  has one for the material's name gives it
  ([step 501](slices/S-501-painted-default/archive.md)):
  1. the pack a build is asked for by name;
  2. the packs in the folders `EQ_S3D_PACKS` names;
  3. with no setting, the accepted painted pictures, `packs/painted_all`;
  4. for a liquid, our own animated loop ([step 419](slices/S-419-painted-lava/tasks.md),
     [step 421](slices/S-421-painted-liquids/requirements.md));
  5. for a dungeon's room surface, its recipe from
     [`styles/texture_recipes.json`](../../../styles/texture_recipes.json), drawn by the
     **recipe painter**, or the fallback recipe where it has none of its own;
  6. for a city's surface, wilderness ground and a water we have no loop for, Kenney's CC0 Retro
     Textures Fantasy pack (`generators/textures/library.py`,
     [step 219](slices/S-219-library-textures/tasks.md)), then the recipe;
  7. a **Placeholder**: its base colour, a pattern per surface class, and its name in a 5 by 7
     bitmap font.
- The recipe file has 18 families, among them dressed stone, brick, flagstone, cobble,
  cave rock, planks, plaster, ice and sky. A
  `vault` laid as a running bond takes its brick's size from the recipe's `block` (64 by 32
  where the row gives none), and the brief's structure file reads the same size
  ([step 482](slices/S-482-tomb-roof-slabs/archive.md)). A tomb's ceiling is that bond at
  `block = [256, 128]`: long roof slabs, not a herringbone, in (72, 70, 68), a step darker
  than its walls' (100, 96, 92). Both numbers are in the theme's file,
  [`rules/themes/tomb.toml`](../../../rules/themes/tomb.toml); no new slot of the texture
  sheet was needed.
- You can override the choice with `EQ_S3D_TEXTURE_PROVIDER` (`placeholder`, `procedural` or
  `library`). `procedural` draws our own recipes and no pack; `library` leaves out the painted
  pictures a build draws with no setting, so a dungeon draws Kenney's as it did before step 501.
  A build can also pick a mode for itself (`texture_mode`, the page's Textures
  field, [step 223](../P-1-web-app/slices/S-223-texture-control/tasks.md)); the environment
  variable wins when both are set. Trees and Structures have their own painters. Dry grass
  recolours the grass picture to straw ([step 257](slices/S-257-grass-pictures/tasks.md)).
- A `library` picture is pixel art, so the preview keeps it crisp up close: the preview GLB gives every material in
  library mode a nearest-magnification sampler (`NEAREST_SAMPLER` in
  [`exporters/gltf/preview.py`](../../../exporters/gltf/preview.py); far away it still blends between mip levels), and
  no other texture gets one. A library entry of the sidecar's Texture_Manifest names its pack PNG as `library_png`
  ([step 224](slices/S-224-sharp-pixels/tasks.md)).
- Ground textures fade over one quad where two ground layers meet, in the wilderness and on
  outdoor dungeon hosts alike ([step 268](slices/S-268-ground-blend/tasks.md),
  [step 271](slices/S-271-host-blend/tasks.md)). The fade stops hard at a wall steeper than 75
  degrees, and a blend is listed by its first texture's mode
  ([step 272](slices/S-272-blend-edges/tasks.md)). The ground beside the zone line's road fades
  into it ([step 274](slices/S-274-path-blends/tasks.md)), and an outdoor dungeon's merged TER
  keeps no unused vertex ([step 275](slices/S-275-notch-copies/tasks.md)).
- Every surface is built or natural, and a blend joins only natural to natural, so a built
  floor meets natural ground with a hard seam ([step 278](slices/S-278-material-kinds/tasks.md);
  its [design](slices/S-278-material-kinds/design.md)). Covered tiles lie only where a cause
  stands: a dug breach's two-row band, a ruin's band or an abandoned floor
  ([step 281](slices/S-281-covered-floors/tasks.md),
  [step 284](slices/S-284-cover-causes/tasks.md)). A collapsed gallery's rocks lie on clean paving
  ([step 500](slices/S-500-misfits/tasks.md)). They are drawn from the floor's picture or
  recipe with the ground over it ([step 285](slices/S-285-covered-modes/tasks.md)). A band is
  about stock's 29 u deep, in one or two whole-tile rows
  ([step 288](slices/S-288-band-depth/tasks.md)), and its dirt is packed earth in recipe mode
  ([step 289](slices/S-289-earth-recipe/tasks.md)).
- A built room's floor, with any covered band on it, is laid on the room's own tile grid,
  counted from its wall corner ([step 292](slices/S-292-room-floor-grid/tasks.md)). A built corridor's grid runs on from its
  room's at one door ([step 296](slices/S-296-corridor-floor-grid/tasks.md)). Where it can't,
  the floor of the doorway is still the passage's own, and its tiles change on the bare door
  line, as they mostly do in stock ([step 494](slices/S-494-stone-edges/tasks.md)): no strip of
  another stone is laid across a doorway. The sweeps
  count every build's floor seams by class ([step 294](slices/S-294-sweep-floor-seams/tasks.md)),
  outdoor dungeons' too, with the Mouth as a doorway
  ([step 297](slices/S-297-outdoor-seams/tasks.md)), on the TER the build wrote
  ([step 298](slices/S-298-seam-report-cost/tasks.md)). Other texture changes are still hard
  seams, as surveyed in [step 247](slices/S-247-texture-transitions/design.md). A seam
  corridor's texture changes at the finer room's door
  ([step 249](slices/S-249-door-line-seams/tasks.md)).
- A room walled in rock, earth or ice has a roof of that stone. Laid floors and roofs lie flat; rock and earth keep
  their humps. A roof less than 1 u (`semantics.ROOF_STEP_LEAST`) over its passage is brought down to it
  ([step 493](slices/S-493-roofs-match-walls/archive.md#decisions)).
- A room's laid roof is set out from its walls (`covered.roof_grids`,
  [step 493](slices/S-493-roofs-match-walls/design.md#a-laid-roof-is-set-out-from-its-walls)):
  whole panels start at the walls where they fit, to a tenth of a panel; where they don't, both
  sides are cut the same, never to less than half a panel. How many panels a roof's picture holds
  is in the texture sheet (`vault`, `panels`). A passage's roof keeps the world's grid.
- A rock room's roof keeps its picture's size where it slopes ([step 493](slices/S-493-roofs-match-walls/tasks.md)).
  Each joined piece of rock, earth or ice roof has its picture laid from above and then eased, corner by
  corner, until every triangle shows it as near its true size as the piece allows (`shapes/relax.py`). The
  underside of a spiral stair is laid the same way, in the wall's stone, and so is a rock passage's roof
  ([step 502](slices/S-502-doorways-and-halls/tasks.md), `mesh/passage/corners.py`).
- A room of raw rock, earth or ice reads as a cave ([step 505](slices/S-505-rock-rooms/tasks.md)): it takes the
  hewn shape, floor and roof whatever finish it drew (`wall_styles.geometry_style`). Its tunnels open to the
  room's roof with one side flared and the room's rock and light 6 to 8 u in (`mesh/passage/mouth.py`). The
  mouth's roof stays level 2.5 u in before it slopes down, a gap under a tall roof has one level head, and what
  stands upright over a mouth wears the wall's picture ([step 506](slices/S-506-third-look/tasks.md)). No mouth stands more than
  8 u over its passage ([step 507](slices/S-507-fourth-look/tasks.md)). Where that has
  no room, the doorway keeps its cut corners, and a mouth with no room to flare has both its top corners cut too. A platform there is a swell of the floor
  (`shapes/mound.py`), or nothing where none can stand, and no boulder is set down. Pits, pools and cracks
  stay straight-sided, so that a player can get out. A hewn roof comes down over part of every room in one
  large slope (`wall_styles.HEWN_ROOF_LEVELS`).
- The sides of pits, pools, sunken floors and islands wear the room's own stone, its picture run on round the rim
  without a break; round a pillar or a platform in raw rock the picture runs on the same way
  ([step 494](slices/S-494-stone-edges/archive.md)).
- A picture of raw rock spans 48 u in the mine and the cave (`raw_rock` in the texture sheet), twice what other themes' rock does.
  A rock pillar wears it whole, with no cut down an edge, drawn smaller where the pillar is thin.
- A tunnel in raw rock is no square box: both its roof corners are cut along the whole passage ([step 508](slices/S-508-fifth-look/tasks.md),
  `mesh/passage/corners.py`). The slopes stand in front of the square corners and wear the wall's picture, each corner's size drawn
  for itself and grown with the passage's height. A corner stays smaller, or square, where the cut would take the headroom
  or meets a short steep fold of the roof. A frame across the passage keeps a square slot, a cave mouth keeps its shape, and what
  hangs on the wall hangs below the cut.
- A collapsed gallery of raw rock shows its collapse ([step 506](slices/S-506-third-look/tasks.md)): one to three heaps
  of the floor lean on its walls (a mound with a rough crown, `steps_side` "heap") and a large one keeps a pillar or
  two of its rock (`room_layouts._fall_in`). The room stands as tall as a player on the highest heap needs.
- A raw rock room keeps no cut block but a throne's; what stood on one stands on the floor. One over 6,000 u²
  (4,000 in the mine's and the cave's own rock, where one that holds nothing also gets columns or a swell of its floor, off
  the way through: [step 508](slices/S-508-fifth-look/tasks.md)) is held up by
  its own rock ([step 507](slices/S-507-fourth-look/tasks.md)): heaps at its walls where its kind allows, then columns of
  several widths until no bare circle is over ten body heights across (60 u for a human), the way through counted as
  bare (`room_layouts._hold_up`). A room raised for its columns stops under any pool or pit sunk above it
  (`semantics._above_limit`).
- An upright face never wears a floor picture with things lying on it (`lying.floors` in the texture sheet: a warren's
  straw); a step there has the bare ground of its set's roof. Two door linings that would leave under 3 u of wall
  between them meet halfway (`mesh/passage/reveal.py`).
- Painters are tileable and pure. Their output is graded toward the theme's classic median and
  into the band between its 10th and 90th percentiles (`conformance.grade`). A colour the owner
  picked is held through that: a recipe that names a `mean` comes out with exactly that mean
  colour ([step 500](slices/S-500-misfits/tasks.md)). UVs repeat at the profile's texel
  density (`MaterialSpec.texel_density`), in EQ's Direct3D UV convention.
- Textures are diffuse only. [`core/ter.py`](../../../core/ter.py) can write
  `e_TextureNormal0`, but nothing calls `add_normal`.
- The browser preview ([`exporters/gltf/preview.py`](../../../exporters/gltf/preview.py))
  carries each material's picture as a PNG, with the TER's UVs. Lava glows (emissive,
  [step 251](slices/S-251-glowing-lava/tasks.md)), and a painted liquid plays its loop. Water is
  see-through with a sheen (alpha blend, two-sided), and the viewer swaps in a drifting
  procedural ripple and normal map (`web/src/water.ts`). The `.eqg` is unchanged
  ([step 51](slices/S-51-preview-water/tasks.md)). The glTF export for game engines
  ([`exporters/gltf/`](../../../exporters/gltf)) also draws water see-through and lava glowing.

The **texture sheet**, [`styles/texture_sheet.json`](../../../styles/texture_sheet.json), lists
every kind of texture a build draws (a slot), how its 256-pixel tile is laid out and what it
must match. The generator reads its layout numbers from the sheet: a doorway frame's stone
scale and strips, and a matched tile's carving sizes. [`scripts/texture_brief.py`](../../../scripts/texture_brief.py)
writes an artist's brief and a template picture per slot from the same numbers
(`generators/textures/sheet.py`, `brief.py`), so the brief can't drift from the build. The
sheet's `style` part is the style guide for commissioned art. `tests/test_texture_sheet.py`
fails on any material that no slot matches. So when you add a new kind of texture part to the
generator (a stair's trim, a decoration's sheet), add it to the sheet too.

A masonry wall `<set>_wall` takes two **matched tiles**, cut from its own picture
(`generators/textures/matched.py`): `<set>_frieze_wall`, the wall with a carved band in a
well-known running pattern (a Greek key, dentils), and `<set>_panel_wall`, the wall with one
carved panel. Both sit on the wall's own courses, and the geometry lays a band or panel piece
over exactly the carved rows. A piece shows the part of its tile the painter was told to carve
(`factory.carving_shown`, which the brief reads too), whatever wall it sits in. A panel sits in the
wall's bond: it moves along the wall by half a stone at most, to where neither side carries on an
upright joint of the wall ([step 494](slices/S-494-stone-edges/archive.md)).

**Material roles** ([`rules/materials/materials.toml`](../../../rules/materials/materials.toml),
read by [`generators/materials.py`](../../../generators/materials.py)) change a room's look only
where it asks for more than its District's and zone's materials. A room takes its graph node's
own `look`, else a role an `[[ask]]` on its tags gives it, else one an `[[ask]]` on its room
type, kind, race or the like gives it. A role (polished stone, frozen stone, a bone wall) names the
looks that fill it, chosen once per zone or once per District from the zone's seed. A look can
also lay a base, a trim course or a cap on the same wall, such as an ossuary's bones over a
brick footing.

Raw rock or ice doesn't stand on a theme's finest floor. Where the theme's file says `rock_ground = true` (the tomb,
the ice keep, the wizard's lair), a room with such a wall takes the set's rock floor
([step 500](slices/S-500-misfits/tasks.md)).

**An accepted art pack** ([step 483](slices/S-483-accepted-packs/archive.md)) is a committed pack
whose manifest says `may_commit = true` and holds `[textures]`, such as
[`packs/painted_all`](../../../packs/painted_all/SOURCE.md), which a build reads with no setting.
A build can be asked for one by name:
`builder.asked_pack(name)`, round the spec as well as the build, `--pack <name>` on the command
line, the request's `pack` field, and `pack=<name>` in a link. The asked pack goes before the
folders `EQ_S3D_PACKS` names.

- **When a picture goes stale.** The pack's `ledger.json` records what the themes asked of each
  picture on the day it was accepted. [`scripts/pack_ledger.py`](../../../scripts/pack_ledger.py)
  works the same thing out from today's code, over 16 plans a theme, and fails when a theme asks
  something else now. It is cleared by changing the pack, never the check: release it again with the
  picture accepted again, or take the picture out in the commit that changed the material.
- **How strong its pictures are.** A laid, carved or bone picture has a contrast of 7.4 hundredths, the
  middle of the real game's walls weighed by area, and a fine detail of at most 3.0; rock and ice are
  quieter ([step 500](slices/S-500-misfits/archive.md#decisions)). The numbers are in
  [`styles/texture_sheet.json`](../../../styles/texture_sheet.json) (`style.strength`), and a test holds
  every committed pack to them. Softening a wall keeps its joints: the mesh reads them to place a carving.
- **A roof has no down.** Folds or streaks that suit a wall look wrong over it, so the ice keep's roof has
  a picture of its own (`ice_ceiling`), and a test holds every rock or ice roof to edges that run every way.
- **How far a pack has got.** The page `baseline.html` counts, theme by theme, the surfaces of one
  pinned dungeon that the pack draws and names the ones it doesn't
  ([`generators/pack_baseline.py`](../../../generators/pack_baseline.py)).

**An ossuary's walls** ([step 487](slices/S-487-ossuary-walls/archive.md)) are bones over the tomb's
own brick, in one of the ways real charnel houses stack them, one way to a wing: bands of skulls
between bone ends, bone ends set in mortar with skulls seated in pillars of long bones, or shelves
of three boards on one upright. A solid wall of skulls was a fourth, taken out because every corner
of a room cuts a whole column of them ([step 497](slices/S-497-picked-shapes/archive.md#decisions)). Every skull is whole and sized to the player.

- **The sill** between brick and bones is long slabs, two bricks to a slab, each joint over the
  middle of a brick.
- **The cornice** is a stone course with a rope and carved skulls, on one level line round the room.
  Each unbroken stretch of wall holds whole skulls, so none folds round a corner. Where the ceiling
  curves, the bones and the cornice stop level where the curve starts, and the tomb's brick fills up
  to it. A doorway's lintel breaks the cornice.
- **Nothing cuts a skull.** The bones are eased in height, once a room, so they end between two rows
  (`matched.clear_stretch`). In a low room the shelf comes down, by whole courses, before the cornice does.

A wall's texture runs on across its pieces ([step 435](slices/S-435-wall-strip/tasks.md)).
A passage's wall pieces carry the run from one to the next, and straight halls start
world-aligned. Curved walls (a spiral stair's newel and well, a pit ramp's wall and ledge) take
`u` from the distance along them. An Outline wall loop closes its run at its sharpest corner. In
rock, earth and ice the picture is drawn a little wider or narrower, so that a whole number goes round and nothing
breaks there, and so it is round what stands in such a room ([step 494](slices/S-494-stone-edges/tasks.md)). A
rough leg's side counts from both ends toward its sharpest bend. A pillar of laid stone restarts world-aligned
at a turn over 10 degrees, and a broken opening's rim strip is unfolded triangle by triangle.
`tests/test_wall_texel.py` holds every wall face to its material's texel scale and every shared
edge to a whole repeat.

A built (laid-tile) room is sized in whole tiles across, so covered bands on both opposite walls
end in whole tiles ([step 311](slices/S-311-whole-tile-rooms/tasks.md)). It rounds toward its race's size mix
(`semantics.SIZE_MIX`, [step 401](slices/S-401-size-mix-doors/tasks.md)), only to a count inside its Size Class's band
([step 412](slices/S-412-tile-rounding/tasks.md)). Library floors vary per
tile (wear, stain, size and colour jitter), so their repeat is hard to spot
([step 317](slices/S-317-floor-variety/tasks.md)). The variety is seeded by the pack picture, so
two materials drawing one picture meet with no seam ([step 337](slices/S-337-floor-seam/tasks.md)).

A breach passage takes its intruder's floor and walls from the host's door, and its opening in
the host's wall is broken, with jagged jambs and a ragged head
([step 314](slices/S-314-breach-entry/tasks.md)). An abandoned District's covered floor carries
into its laid corridors and stairs ([step 316](slices/S-316-covered-halls/tasks.md)). A ruin's
debris is heaviest at its door and thins to a ragged edge
([step 319](slices/S-319-ruin-debris-fade/tasks.md)).

Texture scale by builder race is designed in
[step 315](slices/S-315-race-texture-scale/design.md) (`max(1, (H/6)^0.75)`, with larger-motif
textures from 1.4 times a human's height) and built in
[step 327](slices/S-327-race-scale-build/tasks.md). A District's materials carry its race word
where its scale differs from the zone race's. `builder.material_density` multiplies the theme's
density by that race's scale (a giant's by 2.65). The library swaps in the big-motif pictures
from 1.4 times, a built room is whole tiles of the scaled floor, and a corridor between two
races takes the smaller race's scale.

A breach breaks its host's wall instead of cutting it
([step 336](slices/S-336-breach-break/tasks.md), `geometry.add_breach_break`, run after every
corridor). The wall over the hole is clipped away and the brick is laid again on a ragged
outline within the cut's ends, up to 6 u over its head, with the intruder's rock behind it. A
rubble spill lies in the passage only, and no face round the hole looks up as a ledge. A floor
whose tiles are wider than a band takes no breach band. Any other band on such a floor (a giant's 74.5 u tiles) is laid
on the floor's own grid of half tiles (`covered.band_step`, [step 331](slices/S-331-giant-bands/tasks.md)).

Where ground layers meet, a shared vertex shows two textures only where the quads round it hold
or show three layers. A quad that gives way to the ground round it, and whose own layer shows at
no corner, fades between its corners' two layers and is laid as the one it fades from
(`settle_blend`, [step 352](../P-9-engineering/slices/S-352-test-bars/tasks.md)). A quad whose
corners would show three layers has one or two corners moved to a layer a quad round them
holds, where that lowers the number of three-layer quads. One that still shows three fades
between the two that leave the third to its own family (grasses; dirt, mud and path; rocks)
(`_two_layers`, [step 358](slices/S-358-dry-dirt-edge/tasks.md)).

One two-texture fade per triangle can't take a point where three grounds meet, so three are kept
from meeting (`ground_fringe` on the quads, `_ground_fringe` on the corners, by `FRINGES`). Where
a patch's border holds dirt and mud or the road, the grass touching the mud or road is laid as
dirt, so a river bank runs water, mud, dirt, grass. Where a patch of another family is bordered
by both grasses, the grass touching it is laid as dry grass. Only the road's mouth, where road,
dirt and mud meet, keeps a hard edge ([step 367](slices/S-367-green-dirt-corner/tasks.md)).

An abandoned floor's dirt is heaviest at its sources: its doors to natural ground, such as a
covered room's door onto a natural corridor or a covered hall's end in a natural room. It falls
off with the distance walked through the doors (`covered.source_share`, `source_doors`, a
stair's drop counted twice) at `SOURCE_FALL`, ragged by the floor's noise. The drifts fill the
rest at `SOURCE_LOW`, and a floor no source reaches wears only those. A hall reads each point's
height, so a stair tower's lower flights lie as far as their walk down
([step 356](slices/S-356-dirt-sources/tasks.md)).

Inside an abandoned floor, a crack (a `fissure`), a basin dug as a rough pit, a collapsed
gallery's debris and a door onto a `ruined` District's built floor are sources too
(`covered.floor_sources`). A basin laid in a built room is not a source: it holds water, not
dirt. A breach onto tiles too big for a band (a giant's) spills a fade from its hole at
`SOURCE_FALL` (`covered._breach_fade`); smaller tiles keep their two-row band
([step 360](slices/S-360-breach-dirt/tasks.md)).

The material test zone ([step 431](slices/S-431-material-test-zone/tasks.md)) is where textures are judged.
`python scripts/material_test_zone.py` builds one zone with a room for every wall, floor, ceiling and doorway
material the rule tables and the library name ([`generators/material_zone.py`](../../../generators/material_zone.py)
lists them and lays the rooms), through the normal pipeline, so each looks as it does in a generated zone. The
page's gallery (`/?gallery=material_test`) shows a face-on swatch per material at real scale, the in-game map
labels each room, and `INSTALL.txt` lists each room's `#goto`. Wilderness ground is not in it
([P-5-366](OPEN.md#p-5-366)).

## Walls ([`generators/wall_styles.py`](../../../generators/wall_styles.py), [`rules/walls/`](../../../rules/walls))

A Graph room keeps its Box and draws an **Outline** inside it from Cells: Voronoi Cells for
`rough`, facets with uneven corners for `hewn`, and a grid for `built`. Walls are plumb. Floors
and ceilings move, but stay flat at each Throat. Corridors and textures follow their room's
style. The style comes from the room's Finish Scale (see P-7's design, "What a room holds"),
which in a districted zone follows its District. Classic-layout rooms stay rectangles.

A rough corridor's walls and ceiling bend every 8 u (`geometry.ROUGH_SPACING`) and its outer wall cuts across each
bend; built halls keep 16 u pieces ([step 488](slices/S-488-rough-walls/archive.md#decisions)). The `[relief]` tables
in `hewn.toml` and `rough.toml` name the natural walls, but no pass leans them ([P-5-409](OPEN.md#p-5-409)).

A shaped room keeps its notches by its doors. Take a grid room's corner Cell whose outer
triangle the Core, a Throat or a door's collar reaches into: its slant moves toward the Box's
corner until it stands `FACET_CLEAR` (1 u) off them all (`_corner_reach`, shared with the facet
room's corner cuts). The Cell stays whole where a leg falls under `LINK_MIN`
([step 383](slices/S-383-grid-notches/tasks.md)). Over step 355's sweep, the shaped rooms drawn
as a plain Box went from 32 to 2 (both voronoi), with no strip at a door and no new lip. A
voronoi room's corner Cell that a door's floor reaches is cut at 45 degrees on the shorter of
its legs along the Box's sides. It is held off that floor the same way, and the cut's three
corners are pinned against the wall's wander (`_voronoi_corners`,
[step 385](slices/S-385-blob-notches/tasks.md)). Now no shaped room draws as a plain Box, and
lips by a door went from 188 to 116.

A rough wall holds still by a door only as far as the door's collar (`DOOR_RUN` 6 u). It takes a
knee there and a free step `DOOR_STEP` 3 u on, and goes back on the wall's plane only where it
would leave a lip (`_door_steps`). A Core side under `SLIVER` off a door's jamb moves onto it
(`_snap_core`), so no hairline Cell is left ([step 388](slices/S-388-door-wander/tasks.md)).
Over step 355's sweep, the share of rough door sides on the plane went from 0.534 to 0.450,
with lips held at 13.

A plain rough passage's mouth is dug out of its wall (`room_mouths`). Each end splays
`MOUTH_SPLAY` 2.5 to 4 u along the wall each side and `MOUTH_HEAD` 1.5 to 3 u over the top, back
to the passage's own section over `MOUTH_DEPTH` 2.5 to 4 u, and the room's wall opening widens
to match. A side stays square where it would cross another door, the wall's end, a collar or
raised relief, or where the room is too low. A framed, breached, stepped or shared door keeps a
square mouth, and so does one whose passage turns within `MOUTH_RUN` 1.5 u of the wall. A splay leaves at least
`MOUTH_POST` 6 u of wall beside a framed door, and under a door that opens over a drop the wall runs on between
the frame's posts ([step 494](slices/S-494-stone-edges/tasks.md)). A breach passage's ceiling ends at the rim's face (`_trim_breach_head`), so no gap
shows under the broken wall ([step 392](slices/S-392-dug-mouths/tasks.md)).

A long, straight, level stretch of a passage has its doorway's frame at even steps (stone about every 48 u, timber pit
props about every 24 u). Where they stand is worked out from the plan ([`shapes/passage_frames.py`](../../../generators/shapes/passage_frames.py)),
and props and lamps keep clear of them.

A doorway frame stands only where the rules mean a door. A frame the transition weights draw is
kept only where an end room's table in
[`rules/rooms/transitions.toml`](../../../rules/rooms/transitions.toml) says `door = true`.
Today that is a vault, a prison cell, an armory, an inner sanctum and a throne room, each with a
Door_Spot. Where one end's room wants the door and the other's doesn't, the frame stands at that
end, or, where that end can't take one, where it would have stood
([step 500](slices/S-500-misfits/tasks.md)). Any other doorway is a plain opening, and a Gate frames nothing, so a lock never
changes the TER. What a frame is made of is its theme's word in `[doorways]` in
[`rules/doors/themes.toml`](../../../rules/doors/themes.toml). Seven themes say `cut`: dressed
blocks cut from the wall the frame stands in (`doorway_<that wall>`). They take the light and
shade of one painted picture of blocks, in the mean colour of the wall's own picture, so a frame
is always its wall's stone and only its joints are darker. A frame between a rock passage and a
laid one takes the wall at its own end ([step 500](slices/S-500-misfits/tasks.md)). Caves, mines,
warrens, fortresses and war cities list pack pictures instead, best first, and take the first one
that neither room's wall nor the corridor's draws, which gives them timber
([step 428](slices/S-428-doorway-frames/tasks.md)).

Separately, a room whose wall is a finished texture frames every doorway in it
(`materials.apply_door_surrounds`, `MeshBuilder._surround_doors`, step 453). Laid brick and
dressed stone walls frame their doors in their own masonry (`<set>_doorframe_wall`, drawn from
the wall's own pack stone). The frames are asked for twice: when the rooms get their materials,
which settles the order those are added in, and again on the final names, right before a room's
look, so the plain dungeon brick has them too ([step 494](slices/S-494-stone-edges/tasks.md)). A
city, and a dungeon with the old `classic` layout, never come that far and have none. Plaster, timber, metal, gem and carved walls take the `craft_door_*`
frame their material calls for. Cave rock, ice and bone walls take none of their own,
and a hidden wall's doorway takes none, so that it stays hidden.

Every room Outline is held to one **shape contract**
([`generators/outline_contract.py`](../../../generators/outline_contract.py),
[step 396](slices/S-396-shape-contract/tasks.md)). Its rules:

- the walk gate's verdict (`gate`);
- every door reaches the main floor (`doors`);
- no lip beside a door (`lip`);
- no sliver a body can't enter (`sliver`);
- the narrowest floor is at least the corridor's width plus 1 H (`narrow`, 3 H + `CLEAR_H`);
- the floor is at least `FILL_FLOOR` of the Box (`fill`);
- a pit's, well's or shaft's slot is on the floor, 1 H clear of walls, with the floor round it
  joined, not in the narrowest part, and a pair is lined up in plan.

Each rule calls a check the generator or gate already makes. A Hypothesis test
(`tests/test_outline_contract.py`) draws shape, complex, Box size, race height and doors through
`WallStyle.draw`. Known breaches are strict xfails by rule and complex, so a fix turns its pin
green. A new shape is done when it passes.

A room's shape is data: a **template** in
[`rules/shapes/templates.toml`](../../../rules/shapes/templates.toml), read by
[`generators/shape_templates.py`](../../../generators/shape_templates.py)
([step 398](slices/S-398-shape-templates/tasks.md)). A template is a union of axis-aligned parts
(`ellipse`, `diamond`, `capsule`, `rect`) in the Box's unit coordinates, each with a
`min_width_h` of at least 4 H, plus `turn`, `mirror` and the hewn room's `facet` shares. The
template's distance field (the least of its parts') orders the Cells a voronoi or grid room
joins to its floor. A `Placement` (a flip, then quarter turns) lays it on the Box, today from the
room's random flip and the Box's long side. `outline.SHAPES` is the templates' names, read on
first use, and an unknown name raises an error. The first five (blob, long, cut, ell, cross)
draw exactly as their old per-shape formulas did.

A hewn room is cut from its template's parts unless the template's `facet.outline` says `box`
([step 400](slices/S-400-template-parts/tasks.md), `outline._facet_parts`). Each part's polygon
(round parts as octagons) is cut to the Box. A square corner that no other part covers is cut by
the `facet` shares of the wall no other part covers, with the Box path's door rules. The Box is
split into convex pieces along the parts, the Core, Throats and collars and each door's clear
way (`_door_clear`), so a door on a side the template leaves empty takes only its own way. A
part's wall that leaves the Box's side at under 45 degrees near a door is held to 45
(`_steep_by_doors`). Pieces off the floor that were split side by side join again
(`_join_convex`), and a notch under `PASS_MIN` along a side is floor. The first five templates
say `box` and keep their shares. The topology rules' shapes are `auto`, `rect` and the template
names (`topology.graph.SHAPES`), read from the rule files, so a template added only as data is a
shape everywhere.

A dog bone, a T and a clover say what they must measure as built (`reads` in the template, read
by `shape_templates.reading` on the floor's grid):

- a bone's waist is at most 0.5 of its narrower end;
- a T's stem is at most 0.5 of its bar's length, and its bar at most 0.6 of the Box deep;
- a clover's three leaves are pinched to at most 0.55 of the nearer leaf's reach, each leaf at
  least half outside the circle through its wider pinch.

Such a shape is drawn only where it reads (`outline.shape_fits`, from `wall_styles.pick_shape`).
Its Box must be at least the template's `min_side_h`, and there must be a way to lay it (flips, a
clover's quarter turn) with the doors' Throats, clear ways and slot links on its parts, still
reading with a margin. A room where none fits draws another shape by the style's weights. Its
floor is its parts in every finish: the Core shrinks onto them, and a rough or built room's
Cells are cut along them ([step 433](slices/S-433-shapes-that-read/tasks.md)). Over seeds 1-160,
176 such rooms drew and all of them read; they are rarer than before
([P-5-382](OPEN.md#p-5-382)).

A dais room is drawn before the room's size, and is large and tall (`layout_engine.GraphEngine._dais_rooms`,
`embed.dais_size`), with odds that follow the plan's Features. Its dais may be a stage, wall to wall across the end
furthest from the doors, or a sunken aisle, a walkway between two raised sides that reach the end walls
(`room_layouts._stage`, `_aisle`). A drawn dais room is typed to a kind that has a dais (`semantics._dais_typed`)
([step 426](slices/S-426-dais-halls/archive.md), [step 427](slices/S-427-sunken-aisle/archive.md)).

A dais reads its head room over its own box grown by a player's reach (`BODY_RADIUS`). It takes
the most floor lift and ceiling drop the mesh draws there (`room_layouts._over`), instead of a
16 u square that takes in the wall's own ceiling fall. So a low room keeps a wall dais wherever
1.5 H stands over it (seeds 1-20: low rough rooms keep one in .35 to .65 of cases, hewn .77 to
.88) ([step 410](slices/S-410-low-room-daises/tasks.md)). Low rough rooms still lose more
([P-5-317](OPEN.md#p-5-317)).

The mine, the warren, the war city and the corrupted sanctum have surfaces of their own in their theme files; the
plain `dungeon_*` set is for a build with no theme ([step 496](slices/S-496-theme-materials/tasks.md)).

A course of cut stone runs round every sunken floor, pit and pool of a laid floor (`shapes/courses.rim_course`).
A step's front is one course of whole stones over a laid floor, and the floor's picture in rock and ice
(`mesh/stairs.lay_step_front`) ([step 497](slices/S-497-picked-shapes/archive.md#decisions)).

**A block, a platform and a pillar** are cut from their room ([step 497](slices/S-497-picked-shapes/tasks.md), `stone_of` in `generators/stonework.py`). Over a laid floor a block and a platform have leaning sides of whole stones and a moulded cap, in the stone of the room's door frame; between iron walls they wear the floor's stone; on rock, earth or ice they are hewn from it. A pillar is its wall's brick between a stone foot and cap, plates between riveted casings in the iron city, and in rock or ice a natural column, wider at both ends.

**A doorway in rock** has its top corners cut off, and so has a long rock passage behind it. The passage wears its rock's own picture with 0.65 of its light (`inside.share` in the texture sheet), so an opening reads as an opening. A doorway beside a painted stone frame keeps square corners ([step 502](slices/S-502-doorways-and-halls/tasks.md)).

No large hall stands bare, and nothing stands before a door ([step 502](slices/S-502-doorways-and-halls/tasks.md)).
After a room's Features are placed, a floor that still has a wide bare circle takes pillars (`room_layouts._break_up`):
over 5 body heights in radius two or four in line in a built or hewn hall, over 4.5 a rock column in a rough one, or,
where such a room is a mess, a fallen rock. They are drawn last, on a random stream of their own; the sidecar counts
them (`bare_pillars`). No pillar, block or boulder stands within 4.2 body heights straight ahead of a doorway where it
would cover a quarter of its width. In raw rock, earth or ice every pillar is an uneven column. The three rules in
full are in [the topology rules](../../TOPOLOGY_RULES.md).

A room with a pillar stands taller ([step 436](slices/S-436-pillar-height-one-wall/tasks.md)). A room with a pillar
Feature, a plinth, or a boulder whose top reaches half the room's plain height (`semantics.pillared`,
`STUMP_SHARE`) stands one size-class step taller (`semantics.PILLAR_LIFT`, x1.41), kept in its race's band and a
Slab under any room or corridor over it. The lift is applied when the Features stand
(`room_layouts.apply_features`), and the layout record keeps `[plain, lifted]` as `pillar_lift`, so dressing the
room again starts from the plain height and changes nothing. An outdoor dungeon's rooms and a waterfall pillar's
stairwell take no lift ([P-5-384](OPEN.md#p-5-384), [P-5-385](OPEN.md#p-5-385)).

One dungeon wears one wall (step 436). A room's wall style still comes from the finish it drew, but its surfaces'
look (theme or rock) comes from `look_finish` on its layout record (`room_scales._set_look_finish`): the middle
drawn finish of its dungeon's rooms (one District, theme and wing), so a dungeon's walls match. A room whose own
type (a vault, a throne room, a dragon's lair) moves its peak finish into another style's band
(`room_scales.apart`) wears that peak's look instead. A record saved before step 436 keeps its drawn style's look.

A hewn room's floor rises as stock's does ([step 404](slices/S-404-hewn-raised-floor/tasks.md)). Stock's hewn
zones raise one broad part of the floor, mostly along a wall and climbing gently, in 0.15 to 0.65 of their rooms
and up to 4.9 u. Ours comes from the style's relief, not from a dais: hewn `floor_relief_h` in
[`rules/walls/hewn.toml`](../../../rules/walls/hewn.toml) runs to 0.8 H (4.8 u), and the floor stays flat at each
Throat. A dais is still smaller than stock's ([P-5-308](OPEN.md#p-5-308)).

No point of a floor or a roof stands alone ([step 500](slices/S-500-misfits/tasks.md)): the noise a relief is
drawn from can lift one corner far over its neighbours, which reads as a tent in the floor or a cone hung from the
roof. A point inside the room may pass the plane that fits its neighbours best by `FLOOR_PEAK` (1.5 u) in a floor
and `ROOF_PEAK` (3 u) in a roof; a roof's point on a wall may hang that far past its furthest neighbour. The pull
takes turns with the steepest slope (`MAX_GRADE`, `CEILING_GRADE`) until nothing moves (`outline.add_relief`). A
plain slope keeps its shape. The rule holds for race-shaped roofs too.

A Feature whose top stands in the room under its ceiling and isn't floor (a plinth, a short pillar) draws that top from
above (`shapes/tops._shows_top`, [step 43](slices/S-43-feature-tops/tasks.md)).

A boulder has no level top ([step 497](slices/S-497-picked-shapes/tasks.md)). It is two rocks grown together, a big one and a
small one with a cleft between them, on the outline and at the height the layout gives it. Each rises to a wide shoulder,
closes in to a low crown and ends in a blunt top. One function makes it (`shapes/boulder.room_rock`, seeded by the room and
the outline), for the mesh and for every reader of floor alike. None of its faces is floor; the walk gate keeps them as
walls. Its sides wear one picture, cut open once and spread flat, and it is always rock: in a room of laid stone it wears
the set's rock wall ([step 500](slices/S-500-misfits/tasks.md)).

A rail over a stairwell or along a bridge ([step 497](slices/S-497-picked-shapes/tasks.md)) is a low wall under a coping where
the floor is laid, and squared posts, a beam and a middle rail where the ground is natural (`mesh/bridges.py`). What it is cut
from is one rule for every shape a mason would make ([`generators/stonework.py`](../../../generators/stonework.py)): the stone of
the theme's door frames, or the timber of a passage's frames. The plan names the material, and its picture is laid along each
part, never by the world, by the numbers under `rail` in the texture sheet. Its sizes are a human's and grow with the race. A
bridge's rail stands outside its deck, so the deck keeps its width.

## Winding and clumps

- A corridor with `rough > 0` winds along one centreline from door to door
  (`CorridorSpec.path`) where its strip clears everything by a player's half-width, else per
  leg. The numbers come from 113 stock tunnels (`rules/walls/rough.toml` `[tunnel]`): segments
  20 to 72 u, turns up to 60 degrees, wander 0.2.
- `ZonePlan.winding` (0 to 2, in `ai/schema.py`) scales the wander; 0 is straight with square
  bends.
- Cave Graph rooms leave the lattice at any bearing. About a third of their level edges become
  **throats**: rooms 8 u wall to wall, with doors in line.

## The great hall, clashes and roofs

A raced zone's great hall is meant to be its hub. Since step 432 it often isn't: the boss
room takes the farthest room's place by swapping sizes with it, before the hall is chosen
([P-5-318](OPEN.md#p-5-318)). The topology draws a stage's `first = true` rules (the
`deep_hub` rules of classic_eq, delve and warren) before the rest. Then `embed.crown_hall` gives
the huge room with the most links the biggest drawn footprint, squared to its longer side, and
holds every other room to `HALL_LEAD` 0.64 of its floor. The hall can't grow past its race's
band top ([step 415](slices/S-415-hub-links/tasks.md)).

Corridor clashes are moved, not dropped, in every zone. `_resolve_conflicts` tries one link's
doors along its walls, then both links together, then a stair round the links in its way
([step 414](slices/S-414-pair-moves/tasks.md)), and only then a U-route. A straight link shifts
its doors only in line; a cave takes no U-route, and its door slides only within its throat
([step 416](slices/S-416-unraced-clashes/tasks.md)).

A varied race's roof is step 406's fall in an Outline room and flat in a Box room. Step 409's
stepped panels read as thin walls and block artifacts and were removed; no new roof variety may
be blocks ([step 418](slices/S-418-no-block-roofs/tasks.md)).

Froglok and sarnak roofs (`semantics.SHAPED_FALL`) lean to one side and fall to the room's ends,
as stock Guk's and Chardok's do: a plane and a bowl, not a dome (`outline.shaped_fall`). They are
held at full height only at each door's collar and over each Bridge slot
(`outline.ceiling_keeps`). Over seeds 1-160, froglok's ceiling spread is .51 (stock .51) and
sarnak's .45 against Chardok's .59 to .86, with far fewer thin roof strips
([step 429](slices/S-429-roof-variety/tasks.md)).

Two links that cross square on one floor, within `JUNCTION_STEP` (2 u) at the crossing's
middle, build a junction instead of a conflict drop, on stacked builds (`routing.junction`,
`MeshBuilder.add_junction`). The square sits at the level passage's height (else halfway). Each
arm is regraded to it, so there is no riser, and runs at least `JUNCTION_ARM` (4 u) past it.
One roof covers it at the taller passage's height, with a lintel over a lower one's arms. The
layout, the mesh and the walk gate's `corridor_conflicts` read the one rule, so the gate lets
the pair meet ([step 430](slices/S-430-junctions/tasks.md)). Few crossings qualify (2 over seeds
1-160); a merge, a T or a route over or under is still dropped ([P-5-368](OPEN.md#p-5-368)).

## The `cave` Purpose

One of the 12 Purposes, listed in [`rules/rooms/purposes.toml`](../../../rules/rooms/purposes.toml)
and read by [`generators/semantics.py`](../../../generators/semantics.py). Its room types are
`cave_mouth` (entrance), `cavern` (hub), `grotto`, `flooded_gallery`, `sump` and
`crystal_grotto` (climax), with `passage`, `collapsed_gallery` and `warren`. It has cold and
crystal light and a damp-rock palette. It is never lit warm and has no torches, chests or urns.
Most Graph rooms have rough walls. Footprints come from
[`styles/cave.json`](../../../styles/cave.json) (a size shift, with ceilings kept).

## Water

A bridge carries no water: the room's water ends at its doorway ([step 502](slices/S-502-doorways-and-halls/tasks.md)).
A flooded room gets a flat, non-collidable `liquid_water` surface over its whole floor at 0.6 H,
and its `AWT` region fills the room up to that line. The gate and decor skip non-solid faces. A
lava room's lava is a pool or channel sunk 1.5 to 3 H under its floor, with a low cup of rock in the
lava as its source, a third of the way up to the floor. Its regions are strips of the lava alone, and a bank round it is kept clear by the
room's grid and Features ([step 246](slices/S-246-lava-pools/tasks.md)). A lava fall comes out of a kinked crack high on
a wall with no door in it, widens as it runs down, stands out from the wall in its middle, lies on the ledge as a
puddle and draws in over the rim to the sheet (`shapes/lavafall.py`). It is only a picture: a body passes through it.
The lava of a crack in the floor lies 0.15 u under the floor all along its rim, so it shows from across the room
([step 500](slices/S-500-misfits/tasks.md)).
[Step 328](../P-7-engaging/slices/S-328-floor-features-build/tasks.md) adds the other pool kinds
(P-7's design, "What a room holds").

Which painted liquid a zone's water and slime are drawn as depends on its theme
(`generators/liquid_looks.py`, [step 421 archive](slices/S-421-painted-liquids/archive.md)): a
temple's water is the sunken ruin's blue sea water, a tomb's is ectoplasm, and a corrupted sanctum's slime is blood.
The material keeps its name, so only its picture changes. A pack is asked for a liquid by what the
zone draws, `liquid_dark_water` or `liquid_blood`, and `liquid_water` fills any water no pack has
painted by its own name. Its entry may say how many units one repeat covers (`repeat`), else it is
40 in a dungeon, as the painted ones are (`liquid` in the texture sheet), and 100 anywhere else: a pool, its column's
foot and the falling water are each laid at their own picture's size
([step 503](slices/S-503-picked-liquids/archive.md), [step 500](slices/S-500-misfits/tasks.md)). The default pack has lava, dark water, dark water
falling down a shaft, and green slime, each a painted loop that repeats every 40 units; the other
liquids are our own.

A water column's pour is one sheet: a closed tube from its lip's line to the column's whole top
ring, with no cap, each ring point joined to the lip point beside it (`generators/shafts.py`
`_pour`, [step 354](slices/S-354-pour-join/tasks.md)). Every pour curls from level in
`COLUMN_POUR_ROWS` (3) rows: a stream's over `COLUMN_POUR` 0.5, and a seep's from its source's
crest (no round is drawn there) out and down over `COLUMN_POUR_SEEP` 1.0. No swim surface is
drawn in the water. The column is low poly, `COLUMN_SIDES` 8 with a row every `COLUMN_ROW`
12 u, close to stock falls' faces per unit of height
([step 368](slices/S-368-seep-arc/tasks.md)).

## Light

A room of a dungeon has one lamp, and its hue says what kind of room it is: a torch's orange, a crypt's cold
blue, a shrine's violet. A dungeon room's lamp has half the colour its kind names and is as bright to the eye
(`semantics.soften_lamp`, [step 504](slices/S-504-dungeon-light/archive.md#decisions)), so that the stone's own colour
shows. The rooms under an outdoor dungeon's hill are dungeon rooms too. Districts, cities and wilderness keep the
full colour, and a burning Prop keeps a flame's. The page adds the lamps up as it draws; a dungeon's file holds the
same sum, worked out once for each corner ([P-3's design](../P-3-rof2-eqemu/DESIGN.md)).
The page opens a level with no lamp markers and no room names; a link to one room shows that room's name
([step 504](slices/S-504-dungeon-light/archive.md#decisions)).

## The blind look

How the look of a theme is judged ([`docs/acceptance/BLIND.md`](../../acceptance/BLIND.md),
[step 498](slices/S-498-blind-look/archive.md#decisions)). `scripts/blind_look.py` builds dungeons, draws stills of
them and of real ones, and deals them unmarked to judges who know nothing of the project, with planted faults that
test the judges. The bar is the real dungeons' score in the same look less half a point, and at most five pictures of
a theme's twenty may show a fault seen at once. A theme that has passed is not judged again for the first release.

## Decor ([`generators/decor/`](../../../generators/decor), [`rules/decor/`](../../../rules/decor))

Props come from asset packs ([step 465](../P-9-engineering/slices/S-465-packs/tasks.md)):
[`packs/`](../../../packs) holds folders, each with a `pack.toml` and glTF models, checked by
[`scripts/check_pack.py`](../../../scripts/check_pack.py), with each kind's defaults in
[`rules/packs.toml`](../../../rules/packs.toml). A build reads the committed fixture pack
(`packs/fixture/`, 113 models made from numbers) unless `EQ_S3D_PACKS` names other folders. No
build reads the EverQuest install for Props; the stock catalogue and importer are gone.

- **Catalogue**: every pack model, tagged by its manifest with kind, Mount, Set, condition and
  looks; its size and footprint are measured from the glTF. `catalogue.shipped()` is the one a
  build places from.
- **Recipes** choose by tag: [`rules/decor/rooms.toml`](../../../rules/decor/rooms.toml) (by room
  type, kind, zone type and Site kind) and [`rules/decor/sets.toml`](../../../rules/decor/sets.toml).
  Layers in [`rules/decor/layers/`](../../../rules/decor/layers)
  ([`cave.toml`](../../../rules/decor/layers/cave.toml), [`tomb.toml`](../../../rules/decor/layers/tomb.toml))
  merge in the order base, theme, race, request
  ([`rules/decor/themes.toml`](../../../rules/decor/themes.toml)). A clash is refused unless the
  entry says `mode = "add"` or `"replace"`.
- **Placement** ([`generators/decor/placement.py`](../../../generators/decor/placement.py)) reads
  each room through a RoomContext ([`generators/room_context.py`](../../../generators/room_context.py)),
  the same way the gate does: rooms, corridors except stairs and Bridges, and Sites. It stays
  inside stock bands of Props per room and Category shares (read with step 110's survey since
  [step 119](slices/S-119-stock-bands/tasks.md)). It has its own `decor_seed`, and per-room
  seeds. A room's frame follows its dominant wall direction, and a POI whose near ring is all
  walkway is dressed off it ([step 145](slices/S-145-odd-room-decor/tasks.md)). A POI's way in is
  the door toward the entrance, with the nearest breaking ties
  ([step 148](slices/S-148-poi-way-in/tasks.md), [step 151](slices/S-151-entrance-door/tasks.md)).
  A far end is away from the shallowest doors ([step 156](slices/S-156-far-end/tasks.md)).
- **Models**: Props come from asset packs, [`packs/fixture`](../../../packs) by default or the folders
  `EQ_S3D_PACKS` names ([`rules/packs.toml`](../../../rules/packs.toml)); no build needs an
  EverQuest install. The EverQuest export packs each model a build uses into the `.eqg`, with one
  ZON object each and a ZON light at each light Prop's flame. The glTF export writes them as
  meshes.
- **Room view** ([`generators/decor/room_view.py`](../../../generators/decor/room_view.py),
  `/api/room_decor`, [`web/src/roomview.ts`](../../../web/src/roomview.ts)) decorates one saved
  room again with the rule files read fresh and the same seed derivation as the build. A reroll
  runs the build's floor-cut check on the room's new Props against the floor the build kept, in
  about half a second ([steps 59](slices/S-59-room-view/tasks.md) and
  [65](slices/S-65-reroll-speed/tasks.md)). Opening the view draws the room, then warms that
  floor in the background, so a later reroll finds it ready
  ([steps 69](slices/S-69-first-reroll/tasks.md) and [87](slices/S-87-spec-readers-warm/tasks.md)).
  The server loads the view's models and warms the newest build's floor at start, so a first
  open takes about 0.14 s ([step 92](slices/S-92-room-view-speed/tasks.md)). A Prop that cuts
  floor moves before it drops, a stacked Prop with its base and a Group whole. A reroll judges a
  moving Prop on the room's own floor where that check proves it
  ([step 121](slices/S-121-cut-moves/tasks.md)). A lone Prop's move also tries the off-walkway
  spots and the rest of the floor ([step 167](slices/S-167-lone-cuts/tasks.md)).
  [`scripts/decor_room.py`](../../../scripts/decor_room.py) draws a build's room the same way from the command line, as
  built, and the inspector prints a zone from the side too ([step 57](slices/S-57-room-tools/tasks.md)).

Props draw at stock's median scale, with no 0.5 to 2 clamp
([step 106](slices/S-106-decor-data/tasks.md)). A big one that can't fit is refused at the fit
checks, never shrunk, and BLOCK models are tagged by what they are in `tags.toml`
([step 110](slices/S-110-decor-scale/tasks.md)). The decor surveys read sky only from the faces
stock doesn't draw, never a built zone's top ceiling (steps 106 and 110). A chamber lays fewer
tables and crates (`rooms.toml` `[weights.kinds.chamber]`). A ceiling model that stock hangs
upside down hangs turned over (roll pi), with its base flush with the ceiling
([step 348](slices/S-348-hanging-props/tasks.md)). Nothing stands floor to ceiling
([step 366](slices/S-366-hanging-stalactites/tasks.md)): a column with a blunt top stands in no
room that has a ceiling, and one whose top runs to a point stands free, as a stalagmite does.

A build the page shows warms its room view too (`/api/room_warm`,
[step 100](slices/S-100-shown-warm/tasks.md)), and a warm gives way to a room being drawn. A
Prop that cuts floor was first moved, not dropped, in [step 109](slices/S-109-props-kept/tasks.md).
A reroll judges its room's floor alone first, and falls back to the whole floor only when that
can't show it cuts nothing. A wall Prop that cuts floor moves along the wall
([step 112](slices/S-112-reroll-walls/tasks.md)).

A stalagmite stands sunk as deep as stock sinks its foot (`_foot_sink`,
[step 359](slices/S-359-sunk-stalagmites/tasks.md)). A ceiling Prop keeps its plan
`HANG_WALL_GAP` (1 u) off every wall face at the size it takes (`Room.wall_gap`,
[step 357](slices/S-357-wall-spindle/tasks.md)).

A model that stands back to a wall (a chest, a shelf, a rack) faces the room by its own measured front
([step 349](slices/S-349-prop-facing/tasks.md)). A seat's plan keeps `SEAT_LIGHT_GAP` (1.5 u) off every light, a boss's
throne stands behind or beside it, and a boss's flanking lights are its room's floor lights
([step 365](slices/S-365-seat-spots/tasks.md)). In a throne room the throne stands its sitter's height and 6 u, on the
plinth or at the walkway's end, facing the door, and has a court: two fires beside it, two banners on the wall
behind, sized by that wall, and a runner on the middle line from the door, of hides in raw rock
(`decor/placement.py`, `_enthrone` and `_court`; [step 426](slices/S-426-dais-halls/tasks.md)). A typed room's defining set (its own recipe's first line, when that is a
Group) is placed first, at least once, clear of the chamber trim ([step 381](slices/S-381-typed-room-sets/tasks.md));
a one-of set is drawn once and a moved seat keeps off lights ([step 384](slices/S-384-set-tidy/tasks.md)).

The light sits where stock puts it ([step 377](slices/S-377-light-balance/tasks.md)). The room
kinds (chamber, entrance, lair, hall, deep, passage) take a light Weight of 0.37 in
`rooms.toml`, with webs, a rock or bones and more furniture in its place. Hubs, the boss's
flanking braziers (0.6) and `bare` are unchanged. A dungeon's corridors have a recipe of their
own (`[corridors.dungeon]`, `recipe_for(source="corridor")`), drawn once for each 1000 u² of
reached floor at about 3 times stock's survey rates (15 dungeon-style zones: 0.252 lights and
0.683 Props per 1000 u²). That is because our corridor contexts hold about a quarter of the
floor that stock's survey counts as corridor. A cave's layer replaces this recipe. Floor Props
stand within `CORRIDOR_SIDE` (4 u) of a corridor's edge, keeping its middle clear and their
plans out of its wall faces. Lights spread evenly, no nearer than `LIGHT_SPACING` (38 u), of a
model that hangs under the walls' tops. A zone type with no corridor recipe keeps a light every
`LIGHT_SPACING` along its walls. The band test sweeps dungeon seeds 0-80.

A themed dungeon's typed rooms take the light cut through their kind, with their own theme's
Props in its place, in their type's recipe ([step 380](slices/S-380-typed-room-swap/tasks.md)):
a barracks gear, sacks and stools; a forge a tool rack and an ore heap; a laboratory a table, a
chair and jars; a shrine pews and a rug (no webs); an inner sanctum a rug and urns; a throne
room trophies. Types already at their kind's level are unchanged.

Every floor Prop keeps to `HANG_SHARE` (0.75) of the room's height where it stands
([step 382](slices/S-382-low-roof-decor/tasks.md)). One that would reach past it shrinks, never
under stock's `observed.scale` p10, else it stands elsewhere or not at all. A Dressing model too
tall even at p10 gives way to a lower one of its kind (`_Chooser.lower`, tallest first). So a
boss under a low roof takes a lower stalagmite at its back before a fallback that is smaller in
plan.

## Wilderness and trees

[`generators/wilderness/`](../../../generators/wilderness) builds a Design_Matrix of cells
(plains, river, cliff, mountain rim, lava, zoneline gap, water) grown by graph replacement. Then
come noise subordinate to it, hydraulic and thermal erosion, a sharp-edge upsample, and the
**bowl**: mountain slope seal, invisible wall on the river, zoneline gaps and interior lava. The
interior lava patch is drawn only when the plan's element is lava or its Purpose is
`lava_forge` (`matrix.wants_lava`). A zone's extent comes from the plan's Size at stock's aspect
(see P-7's design, "Landscapes"). Trees ([`generators/vegetation/`](../../../generators/vegetation))
are a procedural `.mod` per species (solid trunk, passable canopy), placed in groves on ground
no steeper than 30 degrees, clear of water, rim, Spawn and exits.

A mountain rim's rock is laid in the plane each triangle faces (UV stretch 10 to 1.01), with a
dirt strip where grass met the wall's foot ([step 321](slices/S-321-mountain-blend/tasks.md)).

A scenic cliff's and the mountain rim's regions are rock layers in the ground blend
(`ROCK_REGIONS`, ranked after the path and before the ground's layers). So ground beside them
fades into their rock unless either quad is a wall; water, river bed and lava keep their hard
line. The line between soft ground and rock wanders up to `EDGE_WANDER` quads off the grid,
never across a wall (`rock_edge`), and stands on dirt, so grass fades into dirt and dirt into
rock ([step 334](slices/S-334-rock-edge-fade/tasks.md)).

The dirt band at a wall's foot wanders. Past `FOOT_REACH[0]`, a quad reads its wall distance
from a quad up to `EDGE_WANDER` away, so the band's outer line leaves the grid
(`generators/wilderness/build.py`, [step 358](slices/S-358-dry-dirt-edge/tasks.md)).

An outdoor dungeon's Mouth with a flare (a hill mouth or a cliff opening) is an irregular cave
arch, not a square cut (`outdoor_dungeon._rim`): leaning sides, a dropped roof with lips, and a
rock brow and jambs folded into the notch, each drawn in its `RIM_*` range and seeded per
Entrance. The flare's inner half stays square (`RIM_SQUARE` 0.5), which keeps it low poly. A
one-cell Mouth, or one with no flare, keeps the square cut
([step 374](slices/S-374-natural-mouth/tasks.md)).

## Notes from the removed cave pipeline

The cave pipeline was removed in [M0](../P-9-engineering/slices/S-M0-hygiene/tasks.md); caves
came back as a dungeon Purpose ([step 21](slices/S-21-cave/tasks.md)). The notes below describe
that removed field pipeline, not current code. They were moved here, word for word, from the
always-on lessons in project-docs task 4, as hard-won guidance for whoever rebuilds the natural
geometry style with signed distance fields (umbrella M5,
[ZG-Req-7](../../umbrella/requirements.md#requirement-7-natural-geometry-style-for-dungeons)).
The general lesson of the first one, "structural tests can pass while the 3D view is broken",
stays in [`docs/LESSONS.md`](../../LESSONS.md#geometry--fields).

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
