# Design — S-315 Race texture scale (roadmap step 315)

Written at master `b0de7921` by task 1. Verify against the code before building. Requirement:
[S-315-Req-1](requirements.md#s-315-req-1).

## The question

The user, 2026-12-06: "since giants are larger the texture pack we had was for generally human
sized creatures. we wouldn't expect giants to have the same brick size, so let's consider how if
possible we could scale the textures appropriately or what might be a better approach."

Two ways to get bigger bricks: lay the same texture over more world units (**UV density**), or
draw a texture with fewer, bigger bricks in it (**larger motif**). Stock was measured to see which
one EverQuest's artists used.

## What stock does (task 1, `scripts/texel_survey.py`)

[`scripts/texel_survey.py`](../../../../../scripts/texel_survey.py) reads 29 zones (read only):
per texture, the world units one repeat spans (each face's UV map solved as a Jacobian,
area-weighted median), and the motif's world size, from counts made by eye off the dumped images
(`HAND` in the script; the script's autocorrelation count misreads trim bands and noisy stone).
H is the builders' default height from `racedata.txt`.

### Repeat per builder group (medians over each group's zones)

| Group | Zones | H | Wall repeat (u) | Wall repeat / H | Wall px per u | Floor repeat (u) |
|---|---|---|---|---|---|---|
| giant | kael | 20 | 50.0 | 2.5 | 5.1 | 40.0 |
| dragon | skyshrine, templeveeshan, sleeper, veeshan | 21 | 85.0 | 4.0 | 3.0 | 57.0 |
| god | potactics, bothunder, hohonora | 20 | 64.0 | 3.2 | 3.3 | 64.0 |
| ogre | oggok | 9 | 60.0 | 6.7 | 4.3 | 50.0 |
| human-sized | qeynos, qeynos2, freportw, freportn, highkeep, befallen, qcat, halas, erudnint, felwithea, neriaka, cabeast | 6 | 26.8 | 4.3 | 9.1 | 25.0 |
| small | kaladima, kaladimb, thurgadina, thurgadinb, akanon, rivervale | 4 | 46.2 | 13.3 | 5.6 | 28.0 |

### Motif sizes, counted by eye

| Builders | Texture (zone) | Repeat (u) | Motif (u, along x along) | Over H |
|---|---|---|---|---|
| giant | blumarbbrk (kael) | 30 | brick 15.1 x 7.5 | 0.76 x 0.38 |
| giant | pupmarbbrkpl (kael) | 40 | brick 20.0 x 10.0 | 1.00 x 0.50 |
| giant | blumarbbrkplsm (kael) | 20 | brick 10.0 x 5.0 | 0.50 x 0.25 |
| giant | purpblutile, purptileflo (kael) | 40 | floor tile 20, 16 | 1.0, 0.8 |
| dragon | tow4brik, bludiabriksm (skyshrine) | 65, 45 | brick 13.0 x 8.1, 11.3 x 5.0 | 0.6 x 0.4, 0.5 x 0.2 |
| dragon | blubrik, slpwal3 (sleeper) | 64, 115 | brick 32 x 16, 23 x 19 | 1.5 x 0.8, 1.1 x 0.9 |
| dragon | hextileflo2 (skyshrine), redtile3 (templeveeshan), gobtileflo (sleeper) | 30, 20, 64 | floor tile 15, 10, 32 | 0.7, 0.5, 1.5 |
| god | mnstwall (potactics) | 51 | brick 8.5 x 3.2 | 0.39 x 0.15 |
| human | citywal4 (qeynos2) | 40 | brick 8.9 x 5.7 | 1.5 x 1.0 |
| human | freewal0 (freportw), bertw1 (qcat) | 28, 14 | brick 5.6 x 3.5, 7.0 x 3.5 | 0.9 x 0.6, 1.2 x 0.6 |
| human | uwbrik1 (cabeast) | 14 | brick 3.1 x 1.7 | 0.5 x 0.3 |
| human | rnaflr04 (befallen), cityflr (felwithea), cityflr1 (erudnint), newfloor1 (cabeast) | 14-16 | floor tile 7-8 | 1.2-1.3 |
| dwarf | palacewal3, highbrick2 (kaladima) | 24 | brick 5.3 x 2.2-2.6 | 1.3 x 0.6 |

### Findings

1. **Big builders' bricks are about 2.7 times a human's.** Brick course (height): human and
   small 1.7-5.7 u, median 3.0; giant and dragon 5.0-19.3 u, median 8.1. Brick length: 5.5 u
   against 15.1 u. Floor tiles: 7 u against about 13 u (1.9 times). H is 3.5 times, so the motif
   grows with H but slower than it: (22 / 6)^0.75 = 2.65 fits.
2. **Stock does both.** Big zones lay their textures over 2-3 times the world units (wall repeat
   50-85 u against 27 u; 3-5 px per u against 9), so their bricks are partly stretched. And
   Kael's and Sleeper's brick textures hold 2 bricks across the image where a human city's hold
   4-5 (citywal4, freewal0), so the rest is a larger-motif texture at about the same texel
   density (Kael 5.1 px/u, Kaladim 5.1).
3. **Small builders don't shrink.** Dwarf and gnome cities repeat at 28-46 u, at or above a
   human's; their bricks are human-sized (Kaladim 5.3 x 2.4 u). Players are human-sized
   whatever the city, so scale only grows.
4. **The god planes are not giant-built in texture terms.** Plane of Tactics' walls stretch
   (51 u) but keep 3.2 u courses. Left out of the rule.
5. **Natural surfaces grow too.** Kael's snow-rock wall repeats at 50 u, Sleeper's at 96-128 u,
   against 20-28 u in human caves (`styles/cave.json`).

### Where the build stands today

A material's UV density comes from `MaterialSpec.texel_density`, which
`builder.assign_texel_densities` sets from the theme profile (`styles/dungeon.json` walls
24.1 u, floors 28.1 u; `styles/city.json` 14 u) whatever the race; `MeshBuilder.material_id`
([`generators/geometry.py`](../../../../../generators/geometry.py)) turns it into `_uv_scale`
(1 / density) for every face of that material. So a giant hall's bricks are a human hall's.

In `library` mode (the default since S-241) the Kenney pack's 64 px tile is repeated 4 times
across each 256 px texture, so its bricks are much finer than stock's even for humans. At the
theme densities: `wall_stone` courses 0.75 u, `wall_brick_stone_center` 1.0 u,
`wall_brick_small_stone` 0.5 u, the city's `wall_brick_small_sand` 0.27 u; floor tiles
1.75-3.5 u. Stock humans: 3.0 u courses, 7 u tiles. The procedural recipes match stock already
(the dungeon wall's 56 x 28 px blocks at 24.1 u are 5.3 x 2.6 u). That is a human-scale gap, not
a race one: [Follow-up 1](#follow-ups).

## The rule

**Both, as stock does: scale the UV density by the builder race, and give big builders the
pack's larger-motif textures.**

1. **Race scale.** `texture_scale(race) = max(1, (H / 6) ** 0.75)`, H from
   `semantics.RACE_HEIGHT`: giant 2.65, dragon 2.56, ogre and sarnak 1.36, troll 1.24, every
   other race 1 (froglok and kobold, at 5, clamp to 1). Every room-graph material's
   `texel_density` is the theme's value times its builder race's scale, all three surfaces,
   built and natural alike (finding 5), in every Texture_Mode but `placeholder` (whose labels
   keep 100 u). A giant dungeon wall repeats at 64 u (stock Kael 50, dragons 85), its
   procedural bricks 14 x 6.9 u (Kael 15 x 7.5).
2. **Larger motif.** Where `semantics.race_scale` (H / 6) is at least 1.4, the existing
   `great_hall` threshold (sarnak, ogre, giant, dragon), the library picks the
   pack's big variant of a small-motif texture: `wall_brick_small_stone` to
   `wall_brick_stone_center`, `wall_brick_small_sand` to `wall_brick_sand_center`,
   `floor_tiles_<c>_small` to `floor_tiles_<c>_large`, `floor_stone_pattern_small` to
   `floor_stone_pattern` (and their `_depth` and `_damaged` forms), `floor_wood_planks` to
   `floor_wood_planks_wide`. The threshold is the existing one, not tuned. Procedural recipes need no swap: the race scale already grows their blocks.
3. **Humans stay as they are.** Every scale-1 race gets exactly today's density and pick, so an
   un-raced zone builds byte-identical (`record_rooms.py --check`, `record_worlds.py --check`).

### Breaches and mixed rooms

- **A room is one builder's.** Its scale is `semantics.room_race(spec, room)`: its District's
  race, else the zone's. No face mixes two scales.
- **The material name carries the race**, as `texture_set` already puts the zone's race first
  (`giant_fortress_wall`). District materials must take the room's race, not
  `spec.dungeon_race` (today `_apply_district_materials` names a giant District in a goblin zone
  `goblin_<purpose>_wall`). The shared `floor`, `wall` and `ceiling` take the zone's race.
- **A corridor is its digger's.** It is sized by `corridor_race` (the smaller race of its two
  rooms: a goblin breach into a giant hall is goblin-sized), so it takes its source room's look
  at its own race's scale: a `<race>_<set>_<surface>` variant registered on demand where the
  two differ (`layout` "hallways match the rooms they join"). A corridor between two giant
  rooms is giant-scaled.
- **The scale changes at the door.** The two materials meet at the door line with a hard cut,
  as built surfaces do ([LESSONS](../../../../LESSONS.md), "A texture blend respects what the
  two materials are"; stock cuts hard at doorways, step 247). The S-301 door sill only lays
  where one floor material runs on two grids, so a scale change takes no sill; none is needed.
- **A breached host keeps its scale.** Its walls stay the host's (S-31 decision 9); a covered
  floor (S-281: dirt where the breach came in) copies its floor's `texel_density`
  (`covered.py`), so it follows the host's scale with no change.
- **A room the layout inserts at a crossing** takes its corridor's material, so its corridor's
  race.

## Files a build changes

| File | Change |
|---|---|
| `generators/semantics.py` | `TEXTURE_SCALE_EXP = 0.75`, `texture_scale(race)`; `_apply_district_materials` names materials by the room's race |
| `generators/builder.py` | `assign_texel_densities` multiplies by the race scale of the material's set (its race word, else `spec.dungeon_race`) |
| `generators/layout.py` | the corridor material pass registers the source room's look at `corridor_race` where it differs (a hotspot file: one owner at a time) |
| `generators/textures/library.py` | `LARGE`, the small-to-big variant map; `pick` reads the set's race and swaps at scale 1.4 and up |
| `tests/` | a giant District's materials' density is the theme's x 2.65 and its library picks are the big variants; a goblin breach corridor into giants is goblin-scaled |

`generators/geometry.py` needs no change: `MeshBuilder.material_id` already maps each material
at its own `texel_density`, and the sill and wall copies (`register_sill`) carry the density
they copy. Placeholder materials and the `DEFAULT_UV_SCALE` path are untouched.

Outdoor Sites ([`generators/textures/sites.py`](../../../../../generators/textures/sites.py),
`FEATURE_U` by Inhabitant) are out of scope: [Follow-up 2](#follow-ups).

## Follow-ups

1. **The pack's motif is 3-11 times finer than stock's for every race.** Library mode repeats a
   64 px tile 4 times per texture repeat, so at the theme densities its courses run 0.27-1.0 u
   against stock's 3.0 u and its tiles 1.75-3.5 u against 7 u. A motif-anchored density (a
   table of each pack texture's bricks per repeat; repeat = stock's human motif x race scale x
   motifs per repeat) would fix it, but it changes every library build's look and drops texel
   density to 1.6-3.6 px/u (stock big zones go to 2.0), so it needs the user's eye first.
2. **Outdoor Sites by race.** A giant's Site (a Structure by a giant Inhabitant) could take the
   same scale on `FEATURE_U`; not measured here.
