# Design — S-247 Texture transitions (roadmap step 247)

Written at master `02d5d679` on branch `agent/s247`. Verify against the code before working from it.
Requirement: [S-247-Req-1](requirements.md#s-247-req-1). Survey: [`scripts/texture_transition_survey.py`](../../../../../scripts/texture_transition_survey.py) (task 1).

## Overview

Stock EverQuest changes texture between areas in two ways, and which one depends on where the line is:

- **Open ground blends.** Outdoors the line is softened: Classic-PoP paints the change into the tiles
  themselves (a path tile is grass with the path drawn in), later zones blend two textures per vertex
  or paint a splat mask. A hard seam on open ground is rare in the classic outdoor zones (2 of 32).
- **Built spaces cut hard, at a line the eye expects.** Indoors the floor texture changes at a doorway
  or across a passage from wall to wall, and the wall texture changes in a corner or at a jamb. No
  blending, no shading trick: the geometry hides the seam.

So ours would blend where land meets land (wilderness ground, a District's open edge) and cut where
rooms meet (a room's floor to its corridor, a District's gate), always at the threshold or the corner.

## Survey (task 1)

`python scripts/texture_transition_survey.py --eq-path F:\everquest_rof2` over the install (read
only), 503 zones: 253 `.s3d`, 197 `.eqg` with a `.ter`, 53 `EQTZ`. The script's docstring defines each
measure. Medians per zone, by era and zone type:

| Group | Zones | Floor seam / 1000 u² | Named share | Soft share | Grid-laid | On a slope break | Thresholds of chain length | Wall change in a corner |
|---|---|---|---|---|---|---|---|---|
| Classic outdoor | 32 | 1.58 | 0.88 | 0.99 | 1.00 | 0.39 | 0.00 | 0.71 |
| Classic dungeon | 16 | 2.40 | 0.00 | 0.04 | 0.91 | 0.15 | 0.87 | 0.75 |
| Classic city | 20 | 1.54 | 0.00 | 0.00 | 0.85 | 0.42 | 0.43 (+0.46 walled) | 0.72 |
| Kunark outdoor | 17 | 0.96 | 0.00 | 0.32 | 0.98 | 0.49 | 0.00 | 0.79 |
| Velious outdoor | 12 | 0.28 | 0.00 | 0.07 | 1.00 | 0.40 | 0.00 | 0.84 |
| Luclin outdoor | 20 | 0.63 | 0.01 | 0.02 | 0.96 | 0.20 | 0.00 | 0.77 |
| PoP outdoor | 17 | 0.44 | 0.29 | 0.29 | 0.92 | 0.12 | 0.02 | 0.91 |
| Kunark-PoP dungeon | 20 | 0.8-1.1 | 0 | 0-0.12 | 0.71-0.82 | 0.01-0.55 | 0.26-0.79 | 0.84-0.87 |
| Later `.s3d` dungeon | 60 | 4.14 | 0.00 | 0.15 | 0.84 | 0.35 | 0.32 | 0.94 |
| `.ter` v3 outdoor | 100 | 0.24 | 0.00 | 0.13 | 0.43 | 0.15 | 0.07 | 0.86 |
| `.ter` v3 dungeon | 63 | 5.64 | 0.28 | 0.96 | 0.71 | 0.18 | 0.11 | 0.90 |

Per zone counts (zones in the group where it holds):

- **Painted transition tiles** (named share > 0.5): classic outdoor 24 of 32, classic city 5 of 20,
  classic dungeon 1 of 16; Kunark to PoP outdoor 15 of 66. The kinds: 483 numbered tile sets
  (`drymud1..9`, `spg1..10`), 228 blend names (`sandtrans`, `hhdrockgrass`), 74 path pieces
  (`spathtol`, `cpath45`, `spathend`) across the `.s3d` outdoor zones.
- **Thresholds** (more than half the floor seam length in chains that cross from wall to wall within
  40 u): classic dungeon 14 of 16, classic city 9 of 20, Kunark to PoP dungeons 11 of 20. Median 34
  thresholds per classic dungeon.
- **Slope-keyed texture**: everywhere, outdoors and in. A texture changes 3 to 8 times more often on
  an edge where a floor meets a steep face than between two floor faces (classic outdoor 2.9, `.ter`
  v3 outdoor 5.3, classic dungeon 8.0).
- **EQG techniques** (zones with at least one material): coverage overlay 159 of 163 `.ter` v3 zones;
  per-vertex blend (`Opaque_MPLBlend*.fx`) 24 zones (21 outdoor); palette splat (`*DTP.fx`) 7 and
  `Opaque_MaxTerrain.fx` 2 zones, all `.ter` v1-2 (bloodfields, causeway, dranik, draniksscar,
  wallofslaughter, fhalls, broodlands, lavastorm). Every blend vertex has a weight of exactly 0 or 1
  in u (v = 1 - u), the tiling UV in the second set; the fade spans one triangle, median edge 23 u
  outdoors, 10.5 u in dungeons.
- **EQTZ splat layers**: 48 of 53 zones paint layers; 13% of tiles carry one; masks are 64 x 64 over a
  tile (2.25 u a pixel); 10% of mask pixels are in between 0 and 255 (a soft rim of a pixel or two).
- **What isn't used**: vertex colour doesn't hide seams (brightness at a seam over the floor's: 1.06
  to 1.14 by `.s3d` zone type, 1.0 on `.ter` v3; the step across a seam 0.85-1.28 times the step
  across a same-texture edge); placed objects barely gather at a texture line (lift, the share near
  a seam over the share near any floor: 1.05-1.46 by `.s3d` zone type); no texture shares UVs across a seam (0 everywhere: every change splits vertices, each
  texture laid in its own frame).
- **Floor to wall**: 38-51% of floor-to-wall edges (by format and type; 0.21-0.64 by group) carry the
  floor's texture up the wall (no seam at the foot: a cave's one rock).

### Three read by hand

1. **Greater Faydark (`gfaydark.s3d`, classic outdoor): painted path tiles on the grid.** 94% of
   the floor is `sgrass`; the path is `spath` plus `spathtol`, `spathtor`, `spath45`, `spathend`,
   `spatht`, `spathy1`, `spathlh`, `spathrh`, one terrain quad each (~34 u, the grid's step). Looking
   at the bitmaps: every path tile is the grass texture with a sandy path painted through it
   (straight, turning left or right, 45°, ending, T, Y). So the `sgrass|spath` seam is grass meeting
   grass, invisible; the path's edge lives inside the art. `sfrg4..10` are the same idea for grass
   to rock (a rock corner on grass), `grastran` two greens split. Every seam runs on the grid (axis
   share 1.0), and no vertex colour is used (the outdoor colours are ~0).
2. **Beast's Domain (`beastdomain.eqg`, `.ter` v3 outdoor): per-vertex blends.** The ground is five
   blend materials named for their pair: `beastgrass2dirt` (grass, dirt), `beastgrass2stone`,
   `beaststone2dirt`, `beastrock2moss`, `rock2rubble_blend`, all `Opaque_MPLBlendNoBump.fx` with two
   diffuse textures and a coverage overlay. A vertex's u is 1 (first texture) or 0 (second); 13-28%
   of the faces have both, and those faces are the fade, one triangle wide (42-161 u: the terrain's
   triangles are big). Where two blend materials meet they share the texture on that side, so even
   their seam is one texture meeting itself.
3. **Kaladim (`kaladima.s3d`, classic city) and Befallen (`befallen.s3d`, classic dungeon): hard
   seams placed by the architecture.** Kaladim's floor changes texture in 25 places, 67% of the
   seam length in chains that run from one wall to the other within 40 u (doorways and passage
   mouths: `rockfloor|topground2`), the rest along walls; none is softened. 71% of its wall seams
   that stand upright sit on a corner. Befallen's crypt floor (`rnaflr04`) meets the cave rock
   (`rock`) at a slope break 97% of the time (the tiled floor ends where the rough ground rises), and
   its 28 thresholds are where corridors enter rooms.

Also read: Commonlands (`commonlands.eqg`, `EQTZ`): 159 of 1552 tiles carry an `arid` or `desert`
layer; its masks are brush strokes (a road drawn with a round brush, a soft rim of a pixel or two, 2-4 u)
and blobs, so the edge wanders freely of the 8 u terrain grid.

## The choice per kind of edge

| Edge | Stock does | Ours would use | Why |
|---|---|---|---|
| Wilderness ground to ground (grass, dry grass, dirt, mud) | painted tiles (classic), per-vertex blend (later), splat masks (`EQTZ`) | **per-vertex blend**: an `a2b` material (`Opaque_MPLBlend.fx`, `e_TextureDiffuse0/1`), weight 0 or 1 per vertex in u, tiling in the second UV; the fade is the one quad between | the only stock technique that needs no painted art and no new file type; our ground is per-quad materials on a heightfield, so a vertex weight is one rule over the quad corners we already have |
| Wilderness ground to rock (slope) | texture follows the slope break (3-8x) | keep the slope rule; blend the one quad at the break (`grass2rock`), cut hard only where the face is a wall (over 75°) | the break already hides most of it; blending the last quad removes the staircase on a gentle break |
| A path or road over ground | path tiles (classic), splat stroke (`EQTZ`) | the same blend, the path as the second texture along the route's quads | one technique for all open ground |
| A room's floor to its corridor (dungeon) | hard seam across the threshold (87% of classic dungeon floor seam length) | **hard seam at the door line**: the material changes on the opening's line, never mid-corridor or mid-room; the corridor takes one side's floor | stock never blends indoors; the doorway frames the line |
| Wall style to wall style | change in a corner or at a jamb (71-94% of upright wall seams) | change at the opening's jamb (the `frame` and `seam` forms of [`generators/transitions.py`](../../../../../generators/transitions.py)) or at an Outline corner, never mid-face | same reason |
| A District beside its host (city) | thresholds and walls (classic city 43% + 46%) | **at a gate or threshold, hard**; where a District opens onto open ground with no wall, the open-ground blend | a city's quarters are walled; open edges are land |
| Floor to wall | 38-51% carry the floor texture up the wall | rough (cave, rock) styles wrap one texture floor to wall; built styles keep a seam at the foot | the cave look |
| Vertex colour, decor at the line | not used for transitions | not used | the survey finds no stock use |

**Fallback while the blend can't be written** (the writer has no second UV yet, below): break the
staircase instead of hiding it: a per-quad material boundary jittered by value noise over a few
quads, so the line wanders like a splat stroke rather than stepping on the grid. It costs one rule
in `generators/wilderness/biome.py` `ground_materials` and no format change.

## What it needs (follow-ups, not in this step)

1. **The writer**: [`core/ter.py`](../../../../../core/ter.py) writes version 3's two extra floats as 0;
   a blend needs them to carry the tiling UV, u to carry the weight, and a material with two diffuse
   textures and the `MPLBlend` shader (`generators/wilderness/build.py` writes version 2 today).
2. **The preview**: the GLB and [`web/src/`](../../../../../web/src/) draw one texture per material; a blend
   material needs a two-texture material mixed by a vertex attribute, or the preview shows only one side.
3. **A client check** (human): an exported zone with a blend material loads and fades in the RoF2
   client (the shader ships with stock zones, so it should).
4. **Indoor seam placement**: check where our room and corridor floor materials change today and move
   any change off the door line onto it; same for wall material changes off a corner.
5. **Coverage overlay**: 159 of 163 `.ter` v3 zones put a zone-scale overlay over their tiling
   (`e_TextureCoverage0`); a later look item to break the library textures' repeat.

## Limits of the survey

A `.eqg` zone's placed models (its buildings and many of its floors) are not in its mesh, so `.ter`
dungeon and city numbers describe the terrain shell only. A texture's art is judged by its name and
where it lies; only the hand reads looked at the pictures. Era for `.eqg` zones is the file format
(`.ter` version), not the expansion.
