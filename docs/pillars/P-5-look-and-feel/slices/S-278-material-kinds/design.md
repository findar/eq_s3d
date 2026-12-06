# Design — S-278 Material kinds (roadmap step 278)

Written at master `e75123e6` on branch `agent/s278`. Verify against the code before working from it.
Requirement: [S-278-Req-2](requirements.md#s-278-req-2). Survey: [`scripts/material_kind_survey.py`](../../../../../scripts/material_kind_survey.py) (task 2). Rule: [LESSONS](../../../../LESSONS.md), "A texture blend respects what the two materials are".

## Overview

Stock never fades a built floor into natural ground. Where tile, slab or planks meet dirt, rock or
snow, the line is a hard seam, and it sits where the eye expects one: at a doorway, or at the foot
of rough ground rising round a laid floor. Where the dungeon's story puts dirt on the floor, stock
paints it into the tile: a **covered** tile (the built picture with dirt, moss, snow or breakage
drawn over it) laid in whole tiles on the tile grid, either as a band a tile or two deep at the
doorway or over a whole floor. The covered tile then meets the natural ground with a hard seam too.

So ours: a built floor meets natural ground with a hard seam, everywhere, unless a cause stands
(a breach, a ruin, a collapse); a cause draws covered tiles, never a blend.

## Survey (task 2)

`python scripts/material_kind_survey.py --eq-path F:\everquest_rof2 --detail` over 13 stock
dungeons (read only): 7 Classic, 5 Kunark, 1 Velious, each a cave broken into a built place, a ruin
or a mine. Stock texture names don't say what a texture is made of, so each zone's floor textures
were looked at (extracted to a scratch folder, never into the repo) and kinded by eye in the
script's `KINDS`: **B** built, **N** natural, **C** covered (built art with natural matter painted
over it). The script's docstring defines each measure; lengths are seam length between ground faces
(within 75° of level) in u.

| Zone | Era | B\|N u | C\|N u | B\|C u | B\|N on a slope break | B\|N axis-laid | B\|N at a threshold | B\|N loop (island) | Covered share of the line | What the cover is |
|---|---|---|---|---|---|---|---|---|---|---|
| befallen | Classic | 1646 | 0 | 0 | 0.97 | 0.12 | 0.31 | 0.68 | 0 | none: the crypt's tile ends where the rock rises |
| permafrost | Classic | 0 | 239 | 0 | — | — | — | — | 1.00 | snow on the keep's bricks, the whole floor (`permkeepf1a`) |
| hole | Classic | 693 | 95 | 164 | 0.86 | 0.69 | 0.18 | 0 (0.82 walled) | 0.12 | broken tiles (`newfloor`, `cityfloor2`) |
| guktop | Classic | 168 | 136 | 322 | 0 | 1.00 | 1.00 | 0 | 0.45 | moss over slabs (`gukf3wide1/2`) |
| gukbottom | Classic | 14 | 152 | 312 | 0 | 1.00 | 1.00 | 0 | 0.92 | moss and blood over slabs |
| runnyeye | Classic | 62 | 742 | 127 | 0 | 1.00 | 1.00 | 0 | 0.92 | dirt tracked over planks (`dirtwood2`), slime |
| cazicthule | Classic | 116 | 0 | 0 | 0 | 1.00 | 0.55 | 0 (0.45 walled) | 0 | none |
| chardok | Kunark | 110 | 162 | 196 | 0.51 | 1.00 | 1.00 | 0 | 0.60 | dirt drifted onto tile (`greytileflodirt`, `..dirt2`) |
| sebilis | Kunark | 701 | 0 | 0 | 0.59 | 0.73 | 0.54 | 0.35 | 0 | none (sand-coloured slabs beside sand) |
| kaesora | Kunark | 72 | 0 | 0 | 0.78 | 1.00 | 0.22 | 0.78 | 0 | none |
| kurn | Kunark | 42 | 0 | 0 | 0 | 1.00 | 1.00 | 0 | 0 | none |
| droga | Kunark | 156 | 0 | 0 | 0.91 | 0.71 | 0.26 | 0.64 | 0 | none (goblin timber on dirt) |
| crystal | Velious | 112 | 0 | 0 | 0.13 | 0.84 | 1.00 | 0 | 0 | none (cobble beside crystal) |

Over the 13: built meets natural for 5417 u (B\|N 3891, C\|N 1526), beside 2720 u of built to built
and 3380 u of natural to natural.

- **No blend, anywhere.** Every one of the 5417 u is a hard seam between two per-face textures; no
  surveyed zone fades a built floor into a natural one (step 247 found the same: indoor seams are
  87% threshold, no softening). The only go-between is the covered tile below, itself a
  hard-edged per-face texture.
- **Without a cause, the line hides in the architecture.** On a slope break (rough ground rising at
  the laid floor's edge) in befallen 97%, droga 91%, hole 86%, kaesora 78%, sebilis 59%; at a
  threshold (wall to wall within 40 u) in kurn, crystal, guktop, gukbottom, runnyeye and chardok
  100%, cazicthule 55%. The "loop" share (befallen 68%, kaesora 78%, droga 64%) is the laid floor
  standing as an island in the cave, the rock rising round it.
- **With a cause, stock paints the cause into the tile.** 1526 u of the 5417 (28%) runs on a
  covered texture, in 6 of the 13 zones. It is laid in whole tiles on the tile grid (C\|N axis share
  1.00 in guk, chardok; 0.94 runnyeye) and at the doorway (C\|N threshold 1.00 in chardok, guktop,
  hole, runnyeye; 0.72 gukbottom; 0.62 permafrost).
- **Two scales of cover.** A **band** at the doorway: chardok lays 4764 u² of dirty tile behind
  162 u of line (about 29 u, a tile or two, deep), and 55% of the covered tiles' seam is to plain
  tile (the band sits between the tile and the cave); hole 63%, guktop 70%, gukbottom 67%. A
  **whole floor**: permafrost's keep floor is all snowed brick (37779 u²), runnyeye's planks are
  all dirt-tracked (116932 u², 92% of its built-to-natural line), gukbottom's slabs mostly mossed
  (112987 u²): an abandoned place the ground has crept over.
- **Objects are not the tool.** The share of the built-to-natural line with a placed object within
  12 u over the share of the floor with one: 0.95 befallen (bone piles), 1.2 sebilis and
  cazicthule, 3.06 runnyeye (torches, slime piles), 5.04 droga (torches). What gathers there is
  lighting at doorways, not rubble; the cover is painted, not modelled.
- **Matched palette** (sebilis, 290 u of `dirtfloor1|dirtfloor2`): sand beside slabs drawn in the
  sand's own colours, so the hard seam reads quietly. Not adopted: our library tints a theme's
  palette already, and the rule wants the seam to read as one.

### Three read by hand

1. **Chardok (`chardok.s3d`, Kunark): dirt drifted onto tile at the cave mouths.** The palace's
   grey tile (`greytileflo`) meets the cave's dirt (`cavedirt`) through `greytileflodirt` and
   `greytileflodirt2`: the same tile picture with dirt drifted over half of it. They lie in whole
   tiles across the doorway where the cave opens into the hall, the dirt side toward the cave: a
   painted "dirt piled into it", the user's own example.
2. **Runnyeye (`runnyeye.s3d`, Classic): a goblin warren's planks under its own dirt.** The floors
   are planks (`plank`, `tile`) but most are `dirtwood2`, `barfloor` and `slimefloordrt`, planks
   with dirt and slime trodden in; every one meets the cave dirt (`1dirt`) at a doorway (threshold
   1.00), on the board lines.
3. **The Hole (`hole.s3d`, Classic): a ruined city in a cave.** The city's marble (`marble2`,
   `marbfloor2`) meets the cave's rock and dirt across whole rooms (walled 0.82, on the slope break
   0.86): the cave wall stands where the floor stops. Between, `newfloor` and `cityfloor2` are the
   same tile grid with tiles cracked and missing: the broken floor of a ruin, laid as a band
   (63% of its seam to plain marble).

## The design for ours

Kinds (task 1, `generators/textures/library.py` `kind`): every material is **built** or **natural**;
a covered material (below) is built for that rule, so it never joins a blend.

| Where built meets natural | What it draws | Stock |
|---|---|---|
| Anywhere with no cause | **hard seam**, at the door line (S-247's indoor rule) or at the foot of rough ground rising round the floor; never a blend, never a covered tile | befallen, kurn, crystal, droga, kaesora |
| **Breach**: a dug race's intrusion broken into a built room ([`generators/transitions.py`](../../../../../generators/transitions.py) `BREACH`, its `breach_into` host room) | a **band of covered tiles** on the host room's floor at the breach's door: the room's own floor picture with the intruder's ground (its natural floor, dirt for a warren) drifted over it, in whole tiles, one to two tiles (about 30 u) deep, the dirt side toward the breach; then a hard seam to the breach's rough floor | chardok (band ~29 u, threshold 1.00, axis 1.00) |
| **Ruin**: a District in its `ruined` variant ([`generators/semantics.py`](../../../../../generators/semantics.py) `VARIANTS`) | where its floor meets natural ground (its links into a cave District, the rough corridors), a band of **broken** tiles (the pack's `_damaged` picture where there is one, else the covered rule with rock) at the door line; its other floors keep their `_damaged` look | hole (broken band, 63% to plain tile) |
| **Abandoned**: a District in its `abandoned` variant beside a natural one | may wear the cover over its **whole floor** (the ground crept in): every floor of the District is the covered material | permafrost, runnyeye, gukbottom |
| **Collapse**: a `collapsed_gallery` room in a built District ([`generators/semantics.py`](../../../../../generators/semantics.py), props "rubble", "cave-in debris") | a **patch** of covered tiles (rock and dirt over the floor) round the debris, its edge a closed hard seam on the tile grid (a "loop") | befallen's islands (loop 0.68), the inverse |
| Outdoors: the Mouth's floor (`wild_dirt`) to the dungeon's first floor | hard seam at the Tunnel's inner door; a breach-like band only when the dungeon's race dug it | — |

How a covered material is drawn, with no new art and no blend shader (Classic's way, per face):

- **One texture, painted.** `covered(built, natural, cover)`: the built material's library picture
  with the natural one composited over it through a seeded value-noise mask (S-247's EQTZ masks:
  a soft rim of a pixel or two), `cover` the share of pixels it takes (about a half for a band
  tile, a quarter for a whole floor). A pure function of the two pictures, the share and a seed,
  so the same input gives the same bytes, as `library_rgb` does. Its name keeps both:
  `<set>_floor_covered_<ground>`; its kind is built.
- **Laid in whole tiles.** The covered material goes on whole floor faces on the room's own grid
  (the texture's repeat), never a partial face, so the line it makes is a tile course, as stock's
  (axis share 1.00).
- **The band runs from the door.** The faces within the band depth of the door line, across the
  door's width plus a tile each side; the side toward the door the most covered (two shares: the
  first row `cover` 0.6, the second 0.3), so the dirt thins into the room.
- **Never a fade.** The covered faces meet the plain floor and the natural floor with hard seams;
  the ground blend (`ground_blend`) never sees them (its guard raises on a built material).

## Follow-ups (for the build steps)

1. **The covered texture**: `generators/textures/library.py` (or a new `covered.py` beside it)
   draws `covered(built, natural, cover, seed)` from two pack pictures; `pick` and `kind` read the
   `_covered_<ground>` name; a test that it is a pure function and keeps the built picture's lines.
2. **Breach bands**: the box backend gives the floor faces of a breach's host room within the band
   of the door the covered material (`generators/geometry.py` room floors, `transitions.py`'s
   `breach_into`); a test that every breach host has a band and no other room does.
3. **Ruin bands and abandoned floors**: a `ruined` District's door lines to natural ground take a
   broken band; an `abandoned` District beside a natural one may take the cover over its whole floor
   (a weight in `rules/`, not always).
4. **Collapse patches**: a `collapsed_gallery` in a built District takes a covered patch round its
   debris props.
5. **A seam check**: in a build, every floor seam between a built and a natural material is on a
   door line or a slope break, or on a covered material at a cause (a gate-style check over the
   built ZoneSpec's floor faces).
6. **A look** (human): a breach band, a ruin band and a covered floor in the 3D viewer and the
   client, against chardok's and runnyeye's.

## Limits of the survey

Kinds are by eye, one person's reading of 13 zones' floor textures; a texture not clearly one kind
(water, trim, an unclear picture) is left out of every pair. Only `.s3d` zones (Classic to Velious)
are read: a `.eqg` zone's floors are often placed models outside its mesh. Placed objects are
counted near the line, not looked at.
