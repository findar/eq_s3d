# Research & Investigations

A record of the external approaches we investigated, what we concluded, and the
resources behind each decision. This is the "why we chose what we chose" log —
so settled questions aren't relitigated and the sources are attributable.

Each source is cited inline. Content from external sources has been paraphrased
and summarised; no substantial verbatim quotes are reproduced.

---

## Layout / dungeon-generation approaches

### TinyKeep spatial layout — ADOPTED (our layout backend)

The room-graph is built by scattering rooms, separating overlaps, Delaunay-
triangulating the centres, reducing to an MST, then adding back a few loop edges.
Chosen over the alternatives below because it yields composed hub-and-branch
layouts without grid regularity or tangling, which fits the "hand-crafted EQ
sprawl" look. Now implemented in `generators/layout.py`.

- Source: the TinyKeep author's write-up of the scatter → separate → Delaunay →
  MST + loops procedure (gamedeveloper.com / "Procedural Dungeon Generation
  Algorithm"). Reviewed; adopted the method, adapted to 3D with graph-based
  elevation.

### Surveyed and rejected layout families

Evaluated against the north-star (natural, non-grid, hand-crafted EQ feel):

- **BSP (binary space partitioning)** — recursive rectangular splits. Too
  grid-regular / boxy; reads as modern/tiled, not organic.
- **WFC (wave function collapse)** — tile-constraint solving. Grid-based and hard
  to steer at a global level; wrong aesthetic.
- **Cellular automata** — great for *cave* carving; effectively what our SDF cave
  backend already does. Kept the idea where it fits (caves), not as the layout.
- **Prefab stitching** — needs authored room content we deliberately don't have.
- **Pure random walk / Drunkard's Walk** — tangles into mazes; low composition.

Context: general proc-gen surveys and the common roguelike-dungeon literature
(e.g. RogueBasin's procedural-generation articles). Decision recorded in ROADMAP
"Deliberately NOT doing".

### Dormans graph rewriting — PARTIALLY ADOPTED (gating only)

Mission/space graph-rewriting (generate a mission as a graph, then rewrite into
space) is a powerful grammar approach. We adopted **only** the solvability-
invariant idea for lock-and-key gating (cut a BFS-tree edge, place the key in the
near partition), not a full grammar engine — EQ gates by depth/danger, not Zelda-
style lock chains.

- Source: Joris Dormans / boristhebrave's writings on graph rewriting for level
  generation (boristhebrave.com). Reviewed; extracted the invariant, not the
  engine. See `generators/layout.py::_apply_gating`.

### Labyrinth (Ryan Carpenter) — EVALUATED, NOT ADOPTED

A 3D dungeon generator (Unity/C#) built around "Blueprints": single-cell grid
marks parsed in a second pass to spawn rooms rule-tile style, placed via
Drunkard's Walk + divergent/unique placement, connected with Delaunay + A*, and
organised into "Zones" with their own rooms/rules/loot. Wrapped in a step-
debuggable "Blueprint Operations" instruction-queue architecture.

Verdict: does **not** improve our design.
- The standard parts (Delaunay, A*, Prim's/MST, Drunkard's Walk) we already do,
  with the stronger-for-our-goal choice (TinyKeep over walk+A*).
- Its signature feature — **grid + rule-tile rooms** — produces grid-snapped,
  tiled rooms that read as modern roguelike (Binding of Isaac / Enter the
  Gungeon, which the author cites), the opposite of hand-crafted EQ sprawl.
  Recorded in ROADMAP "Deliberately NOT doing".
- Its "Zones house their own rooms/rules/loot" idea is the same instinct as our
  planned **content / semantic layer** — mild confirmation of that direction, but
  we theme organic geometry rather than grid tiles.
- Worth noting as engineering: the "Blueprint Operations" step-debuggable
  pipeline is a tidy command/pipeline pattern. Not worth a refactor now (we have
  determinism, tests, and the top-down map for inspection), but a reasonable
  pattern to revisit if generation ever needs step-through debugging.

- Source: Ryan Carpenter, "Labyrinth Procedural Generator"
  (https://ryancarpenterpf.dev/labyrinth_demo.html). The page itself cites
  standard references: procedurally-generated-dungeons write-ups, the
  Bowyer–Watson algorithm (Delaunay), Amit's A* pages (Red Blob Games), and
  Ondřej Nepožitek's Edgar / Enter-the-Gungeon layout example.

---

## Geometry representation

### SDF + marching cubes for caves — ADOPTED

Carve chambers/tunnels into a signed-distance field, roughen with FBM noise,
extract the surface with marching cubes. Chosen because natural rock is irregular
by definition — exactly where procedural shines — and the per-triangle collision
model of EQG means a dense organic mesh behaves like a hand-made zone. See
`generators/field/`.

- Technique references: standard SDF primitive/operation formulas and the
  polynomial smooth-min (Inigo Quilez, iquilezles.org/articles/distfunctions);
  marching cubes via scikit-image's `measure.marching_cubes`.

### Heightfield + thermal erosion for outdoor terrain — ADOPTED

FBM hills relaxed by thermal erosion with a walkable-gradient cap. Standard
terrain-synthesis approach; see `generators/field/terrain.py`.

---

## "Should we train a bespoke model?" — investigated, decided NO (for the core)

Full reasoning in ROADMAP "Should we train a bespoke model instead?" and the
"Content / semantic layer" note. Summary: a from-scratch 3D-mesh zone generator
is the wrong tool (too little data — only a few hundred real EQ zones; hard
global constraints like watertightness/navigability/solvability that generative
models violate; poor controllability; and it doesn't help with the format /
packaging work we've already solved). ML belongs in the planner / semantic layer,
an optional learned "EQ-ness" critic, and textures — not in generating geometry.

---

## Format / ground-truth references

The authoritative sources used to implement the binary formats (also linked from
the README):

- EQEmu/zone-utilities (github.com/EQEmu/zone-utilities) — C++ structs/loaders;
  ground truth for EQG, the PFS CRC (`src/common/pfs_crc.cpp`), and per-triangle
  collision (`azone/map.cpp::CompileEQG`).
- WLD File Reference by Windcatcher (vegaseq.com) — legacy S3D/WLD format.
- xackery/quail (github.com/xackery/quail) — Go PFS implementation (archived).
- EQGZI getting-started (vegaseq.com) — existing zone-creation pipeline.
- knervous/eqsage (github.com/knervous/eqsage) — browser S3D/EQG viewer.

Measured era-fidelity data (triangle edge length by expansion) is derived from a
local RoF2 install, not an external source; see ROADMAP "Geometric fidelity by
era".

---

## Content / semantic layer — dungeon theme vocabulary & districts

The design research behind the content layer (ROADMAP "Next" #1): what a
"dungeon theme" is, the room-type vocabulary, the race-scale axis, and how
multi-area zones are modelled. Grounded in real EQ zones but deliberately not
limited to them. Content from the EQ community wikis below is paraphrased and
summarised (no substantial verbatim quotes); *content was rephrased for
compliance with licensing restrictions*.

### What real EQ dungeons actually are

Surveyed the canonical Classic–PoP dungeons to extract the recurring "place"
archetypes rather than copy specific zones:

- **Iksar fortress-city** — Sebilis / Chardok: ancient reptilian-empire ruins,
  a long entry to a central junction ("the rock") that splits into separate
  camps, royal/throne areas behind picked locks, tunnel warrens. A military
  fortress that is also an ancestral home. ([Old Sebilis, StrategyWiki](https://strategywiki.org/wiki/EverQuest/Zones/Old_Sebilis);
  [Chardok, EQ2 wiki](https://eq2.fandom.com/wiki/Chardok))
- **Frog-people sunken city** — Guk: an ancient Trollish city reclaimed by
  frogloks, split into an intact living upper city and ruined undead lower
  depths, with swimming pools / island platforms and two warring factions.
  ([Into the Depths: Guk, everquest.com](https://www.everquest.com/news/imported-eq-enus-50954);
  [Lower Guk, P1999](https://wiki.project1999.com/index.php/Lower_Guk))
- **Wizard's lava lair/prison** — Najena: a dark-elf magician's carved labyrinth
  in lava mountains, prison cells behind a guard keyring, undead in the halls,
  traps, a ramp from a basement to her chamber. Keyed progression + lava + cells.
  ([Najena, P1999](https://wiki.project1999.com/Najena))
- **Fear-god temple** — Cazic-Thule: an Aztec-like jungle pyramid run by
  lizardman caretakers and priests, built around living sacrifice and altars of
  fear, obelisks, ascending levels, a hidden archon at the top.
  ([Cazic Thule, P1999](https://wiki.project1999.com/Cazic_Thule);
  [Temple of Cazic-Thule, fandom](https://everquest.fandom.com/wiki/Temple_of_Cazic-Thule))
- **Giant war-city** — Kael Drakkel: home of the Kromzek/Kromrif giants, built
  *at giant scale*, covered in war-god statuary, with three temples, a battle
  arena, and a king's hall. ([Into the Depths: Kael Drakkal, everquest.com](https://www.everquest.com/news/imported-eq-enus-51649);
  [Kael Drakkel, P1999](https://wiki.project1999.com/Kael_Drakkel))
- **Buried ice keep** — Permafrost: a ruined castle buried in glacial ice, home
  to an ice dragon; excavated castle rooms *plus* a goblin-dug cave warren — two
  architectures in one zone. ([Permafrost, P1999](https://wiki.project1999.com/Permafrost))

### Design decision — archetypes by function, not by zone

We name themes by **function** (what kind of place it is), so the vocabulary
stays EQ-flavoured (realised through the measured Classic–PoP palette/scale)
while covering general high fantasy and real-world analogues, not only the zones
above. Decided NOT to hard-limit the vocabulary to literal EQ zones — the
north-star is "looks like a natural EQ zone", and the EQ look lives in
resolution/proportion/palette/texture (per the "Content / semantic layer" note
in ROADMAP), not in copying a specific floor-plan.

Archetype set (each carries a room-type arc + palette; realised with **no new
art**):

| Archetype | EQ touchstone | Also covers (high-fantasy / real-world) |
|-----------|---------------|------------------------------------------|
| `fortress` | Sebilis | castle keep, garrison |
| `warren` | Splitpaw / goblin caves | any dug-out creature den (kobold, ratmen) |
| `war_city` | Kael Drakkel, Chardok | civilisation stronghold-city |
| `temple` | Cazic-Thule | Aztec/Khmer temple-pyramid, cult shrine |
| `tomb` / `crypt` | — | Egyptian necropolis, catacombs |
| `wizard_lair` | Najena | mad-mage tower/undercroft |
| `corrupted_sanctum` | — | fallen/defiled holy place, sealed evil |
| `mine_delve` | Sol A/B | real-world mine, dwarven delve |
| `sunken_ruin` | Guk | drowned undercity, Basilica-Cistern-like |
| `lava_forge` | — | dwarven/duergar forge, Solusek |
| `ice_keep` | Permafrost | glacier-buried structure |

### Three orthogonal axes

A theme is **archetype × race × elemental tint**:

1. **Archetype** — picks the room-type arc + palette (table above).
2. **Race** — a *global scale/architecture multiplier* applied to room footprint,
   ceiling height, and corridor width/height, so a giant hall dwarfs a froglok
   warren. Grounded in EQ: Kael Drakkel is explicitly built for giants, Guk for
   frog/troll scale. **Scale values are relative placeholders** (see gap below).
3. **Elemental tint** — optional region/light overlay (`lava` → `ALV_`,
   `ice`/`water` → `AWT_`) layered on any archetype, reusing the existing region
   volumes.

Room semantic-type vocabulary (shared, realisable): `entry_hall, gatehouse,
guard_post, barracks, armory, prison_cell, storeroom, laboratory,
summoning_hall, ossuary, flooded_gallery, sump, shrine, sacrifice_chamber,
forge, ritual_chamber, battle_arena, throne, vault, inner_sanctum,
collapsed_gallery, warren, passage`. Each type → deterministic realization
rules (shape/proportion bias, region, light mood, elevation character, palette)
plus suggestion fields (prop hints, encounter intent, boss) carried as data.

### KNOWN GAP — race scale is relative, pending real EQ model dimensions

The race-scale multipliers (e.g. `giant` 2.2×, `froglok` 0.9×) are **relative
placeholders**. Real limits should come from EQ model bounding boxes (doorway
clearance, headroom per race), which we do not yet have. The RoF2 install at
`F:\everquest_rof2` could later be mined for model bounds the same way the
era-fidelity triangle-edge table was derived. Until then, treat race scale as a
tunable relative knob, not an accurate per-race measurement. Tracked in ROADMAP.

### Multi-area zones — "districts"

Real EQ zones are frequently several places in one: Guk's living upper vs.
undead lower, Sebilis splitting three ways at "the rock", Permafrost's castle +
goblin warren, Chardok's fortress + the separate Halls of Betrayal faction
([Chardok B, Allakhazam](https://everquest.allakhazam.com/db/zones.html?zstrat=185)).
So a zone's narrative is not always one linear arc — it is often 2–3 **districts**,
each its own sub-theme, joined at a hub or a gated threshold, sometimes in
tension (live vs. dead, loyalists vs. betrayers).

Model: a **graph partition on top of the pacing graph**. Grow districts from
seed rooms outward along graph edges (multi-source BFS / graph cut) so each
district is contiguous and boundaries fall on natural chokepoints (hubs). The
boundary corridor becomes a **threshold** — a natural place to reuse the
existing gating (a locked door between districts) and to flip palette/light
mood sharply so crossing *feels* like entering a new place. Each district gets
its own sub-theme and its own entrance→climax arc.

Decisions (from the user):
- **Auto-split large zones by default, with an off switch.** Rough thresholds:
  ≥8 rooms → 2 districts, ≥14 → 3, capped at 3. A `multi_district` control /
  planner field forces single-district.
- **Multiple climaxes are allowed** — climax is *per-district*, not per-zone. A
  2-district warring zone legitimately has two boss rooms. The existing
  single-climax pacing is just the 1-district case.
- **District relationship** tag (`sequential` / `factional` (in tension) /
  `abandoned_vs_active`) proposed by the planner, tinting suggestion fields
  (e.g. "faction skirmish at the boundary").

IR impact (advisory metadata, rides in the sidecar + future SQL export, like
pacing/gates — never baked into geometry): `RoomSpec` gains `district`,
`district_theme`; `ZoneSpec` gains `districts: List[DistrictSpec]`. Planner
`ZonePlan` gains optional district proposals; a deterministic partitioner
realises them and invents sensible defaults when the planner is silent.

### Implementation sequencing (two steps)

- **Step 1 — single-district content layer:** archetype × race × elemental
  tint; semantic room types assigned from the pacing arc; theme →
  geometry/region/light/texture realization; suggestion fields carried to
  sidecar + map + viewer. Verified in the 3D viewer before moving on.
- **Step 2 — districts:** graph partition (auto-split + off switch),
  per-district sub-themes, per-district climaxes, gated thresholds, map/viewer
  rendering of district boundaries. Verified separately.

Each step gets its own acceptance eyeball pass because structural tests passing
is necessary but not sufficient (the cave lesson).

---

## In-client EQ map files (`maps/*.txt`)

The EverQuest client renders its in-game Map window (M key) from plain-text line
files in the client's `maps/` folder (or a selectable subfolder of it). These
are **not** the same as our web `*.map.svg` schematic — they are navigation
overlays the player trusts to match the walls they walk, so they must be derived
from the actual walkable geometry (the TER mesh), not from the ZoneSpec.

Confirmed against the martinlindhe/eqformat_map reader (Rust, with unit-test
vectors) and the EQ forums; the crande25/eql-maps project generates these the
same mesh-derived way we plan to.

### File layout

- One base file per zone, named by the zone **short name**: `<shortname>.txt`.
- Up to three additional layers: `<shortname>_1.txt`, `_2.txt`, `_3.txt`.
  The reader auto-detects layers 1–3 alongside the base. Layers are typically
  used as depth bands (main level vs. above vs. below).
- The client matches a map to a zone by filename short name — renaming breaks it.
- Custom maps go in a **subfolder** of `maps/` (e.g. `maps/Brewall/`) so they
  appear as a selectable set and the patcher doesn't overwrite them.

### Record formats (one record per line)

Two record types, distinguished by the first two characters of the line:

```
L  x1, y1, z1, x2, y2, z2, R, G, B
P  x, y, z, R, G, B, size, text
```

- `L ` — a **line** segment (wall / ledge boundary). Nine comma-separated
  fields: two 3D endpoints then an RGB colour.
- `P ` — a **label/point**. Eight fields: a 3D position, an RGB colour, an
  integer `size` (2 = medium), and the label text. Label text may itself
  contain commas (parsers split into at most 8 fields, text takes the remainder).
- Colour channels are integers **0–255** (readers normalise to 0–1).

Verified example records (from the reader's test vectors):

```
L 2881.0, -2022.0, -295.0, 2885.0, -2027.0, -295.0, 128, 255, 0
P 5531.2642, -168.7061, -299.5485, 128, 255, 0, 2, Gargoyle_Island
```

### Coordinate convention (important)

EQ is Z-up and ~1 unit ≈ 1 foot (same as our world). **But the map file's first
two coordinates are inverted relative to in-game `/loc`:** both negated in sign
*and* swapped in order. In practice the map X/Y are a transform of world X/Y
(negate + swap); Z is world Z. This transform must be applied when writing (and
inverted when reading) or the map renders mirrored/rotated versus the zone.

### Depth-band colouring (community convention)

Lines are coloured by the depth band of the geometry they trace, so overlapping
levels stay legible:

- **Black** — the main walkable level (most of the floor area).
- **Tan / gray** — above the main level.
- **Purple / blue** — below the main level.

Only wall/ledge boundaries are drawn; flat floor interiors are left blank so the
map stays readable when levels overlap.

### How a map is extracted from zone geometry (the mesh-derived method)

The approach used by crande25/eql-maps and the one we adopt:

1. Take the zone's TER triangle mesh (we have it in-process at build time; no
   need to re-unpack the `.eqg`).
2. Classify each triangle as floor / wall / ceiling by its surface normal.
3. Keep the edges where floors meet walls — the walkable boundary — plus open
   ledges. Discard flat floor interiors and ceilings.
4. Chain those edges into polylines; simplify; drop duplicate contours.
5. Convert world → map coordinates (negate+swap XY) and colour by depth band.
6. Emit `L` records (and optional `P` labels for entrance / boss from pacing).

This "extract top-down wall outlines from the mesh" core is reusable: it drives
both the EQ `.txt` export and (separately) an accurate web SVG outline layer.

### Scope boundary

Mesh-derived means the map is only correct where the mesh is trustworthy and in
the room-graph coordinate frame — **dungeon/box backend today**. Outdoor/cave are
in a different coordinate frame (see Known issues) and cave is shelved, so EQ map
export is dungeon-first, matching where the traversability gate already runs.

Sources: martinlindhe/eqformat_map (format + test vectors), crande25/eql-maps
(mesh-derived generation method), EQ official forums (coordinate inversion),
Fanra's EQ wiki (maps folder / layer files). Content rephrased for compliance.

---

## Step 17: takeover and doors

Export spec task 2 (`docs/pillars/P-3-rof2-eqemu/slices/S-17-export/`). Read from the RoF2 install at
`F:\everquest_rof2` (read only) on 2026-11-16, plus EQEmu's server source and docs.
`tests/test_export_grounding.py` pins the install facts below (it skips without `EQ_PATH`).
The decisions are 7 to 9 in the spec's `archive.md`.

### 1. Which archive the client loads for a short name

**Four short names ship both a zone `.s3d` and an `.eqg`:** `arena`, `nektulos`, `tutoriala`
and `tutorialb` (zone archives only; companions such as `_obj`/`_chr` left out). Each `.s3d`
holds a full `<short>.wld` (arena 2,600 polygons, tutoriala 73,633), so neither copy is a stub.

| short | `.eqg` holds | loose `<short>.zon` |
|---|---|---|
| arena | `ter_arena.ter`, 55 `.mod`, no `.zon` | EQGZ, 56 models (`TER_arena.TER` + all 55 `.mod`), 129 objects |
| tutoriala | `ter_jail.ter`, no `.zon` | EQGZ, 29 models, 147 objects |
| tutorialb | `ter_mines.ter`, no `.zon` | EQGZ, 134 models, 938 objects |
| nektulos | its own `nektulos.zon`, no `.ter` | EQTZ (v4 text header, 254 bytes) |

So for `arena` the loose `.zon` is the missing half of the `.eqg` zone: its model table names
`TER_arena.TER` and every `.mod` in `arena.eqg`, and nothing outside it. Across the install there
are 167 loose `.zon` files: 163 EQGZ beside an `.eqg` (3 of them also beside an `.s3d`), 2 EQGZ
with no archive, and 2 EQTZ, both beside an `.eqg` (one of them `nektulos`).

**The client tries `<short>.eqg` first.** The client's own log (`Logs\dbg.txt`, from the user's
October sessions) has one line per zone-in, "Attempting to load `<short>`.EQG.", for every zone
entered: `clz`, `tox`, `erudnext`, `crushbone`, `mistmoore`, `unrest`. When the `.eqg` exists it
logs "Loaded `<short>`.EQG." (`clz`); when it doesn't (the other five, all `.s3d`-only) it goes on
to "Loading zone specific files." and loads the `.s3d`. `clz` (character select) is built
exactly as `arena` is: `clz.eqg` holding `ter_basemain.ter` and no `.zon`, plus a loose EQGZ
`clz.zon` naming only files in it; the client loads it. EQEmu's map builder takes the same order
(zone-utilities `azone/map.cpp`: standard `.eqg`, then v4 `.eqg`, then `.s3d`; its EQG loader
reads a `.zon` inside the archive and falls back to the loose `<short>.zon` only when the archive
has none).

**Conclusion:** with both present the client loads `arena.eqg` + `arena.zon`, not
`arena.s3d`. **Not seen directly for `arena`**: the log has no arena visit. Task 10 confirms it:
zone into `arena` and look for "Loaded arena.EQG." in `Logs\dbg.txt`. Also unverified: which
`.zon` wins when our `.eqg` carries one inside and a loose `arena.zon` is still there (azone
prefers the one inside; the client is unknown).

**Install steps that work either way:** move aside `arena.eqg`, `arena.zon`, `arena.s3d`,
`arena_obj.s3d` and `arena_EnvironmentEmitters.txt` (it places four brazier-flame emitters at
the stock zone's coordinates), then copy in our `arena.eqg` (its `.zon` inside) and our
`maps\arena*.txt`. Keep `arena_chr.s3d` and `arena_chr.txt`: they hold the zone's NPC models,
not geometry.

### 2. What a doors row's `name` names, and our Door model

**The name is a model the client already holds for the zone.** EQEmu's docs give names such as
`IT11161` and `POPCREATE501`; the server only copies `name` into the spawn packet
(`zone/doors.cpp`), so the client draws whatever model of that name it has loaded.

- **`.s3d` zones:** the actor's tag without `_ACTORDEF`, from the zone's `_obj` archive. The
  decor catalogue (`rules/decor/catalogue.json`) lists 199 actors named DOOR/GATE/PORTC across
  163 `_obj.s3d` archives; 155 of them are never placed in any `objects.wld`, as expected of
  models the server places as doors (e.g. `ARENADOOR200` in `arena_obj.s3d`, `DOOR1` in
  `freporte_obj.s3d`).
- **`.eqg` zones:** the `.mod` file name without `.MOD`, keeping its `OBJ_` prefix; an EQEmu
  forum thread shows `dreadspire` rows named `OBJ_BDRM_LDOOR`, and `dreadspire.eqg` holds
  `obj_bdrm_ldoor.mod`. 207 of the 1,057 `.eqg` archives hold 1,177 `.mod` files named
  DOOR/GATE/PORTC, most starting `obj_` (not all: `pok_door.mod`, `bazaardoor.mod`). In
  `arena`, `tutoriala`, `tutorialb` and `dreadspire` every door `.mod` is also in the `.zon`
  model table (and placed once there as an object).
- **Shared door archives** exist but load per zone, not globally: `doors.eqg` (8
  `obj_switch_door_*` models, 1.1 MB) and `pok_book.eqg` load only for zones whose
  `<short>_assets.txt` names them (146 such lists; `doors.eqg` is in 2). `arena` has none.

**Nothing global is a door.** `Resources\GlobalLoad.txt` names no door archive (its object
archive is `Global_obj`, the rest item and character archives), and `global_obj.s3d` holds one
actor, `POKTELE500` (the old PoK stone). The `GEquip*` item models (`IT…`) are global, but no
item model is known to be a plain door.

**Decision: pack the Door model into our `.eqg`.** The model is **`BBDOOR1`**, the classic plain
door, from **`ecommons_obj.s3d`** (`ecommons_obj.wld`; the same mesh ships in `kithicor_obj`,
`nro_obj`, `oasis_obj` and `qeynos_obj`), catalogue mesh hash `b29f16cdfe7d32a6`. It is a
12-triangle slab **1 x 10 x 10.05 units** (x thick, y wide, z tall) with its hinge edge at the
origin (x -1..0, y -10..0, z 0..10.05) and one 256x256 texture, `bbdoor1.bmp`. Through the decor
importer (`generators.decor.stock.Importer`) it packs as a 1,134-byte `.mod` plus a 262,272-byte
DDS. It's era-right for the Classic default and goes through the importer Props already use.
Task 5 packs it as `obj_bbdoor1.mod` (the stock `OBJ_` convention) and lists it in the `.zon`
model table with no placed object; the rows name it `OBJ_BBDOOR1`. **Unverified until task 10:**
that the client draws a door from a `.mod` listed in the `.zon` but not placed there, and that
the `OBJ_` stem (not the file name) is the lookup key in our own zone.

### 3. The doors row for a plain locked door

From the pinned columns (`common/repositories/base/base_doors_repository.h`, 37 columns),
`zone/doors.cpp`, and EQEmu's "Door Open Types" page:

| column | value | why |
|---|---|---|
| `opentype` | `0` | 0-4 and 8 are the standard 90° swing (opens backward), 5-7 the same opening forward; 50, 53 and 54 draw nothing, 57 teleports, 59/60 lift |
| `size` | `100` per 1.0 scale | default 100, a uniform scale of the model. `BBDOOR1` is 10 units, so a 50-unit corridor wants `size = 500` (task 4 computes it from the corridor) |
| `heading` | 0-512 float | EQ units, not degrees: `doors.cpp` wraps it with `fmod(h, 512)` and turns it by `h * pi/256`, rotating by `-h` about Z (clockwise seen from above). Degrees convert as `deg * 512 / 360` |
| `incline` | `0` | int, a tilt of the model; 0 stands it upright |
| `keyitem` | a placeholder item id per tier | locked: the door opens freely only when `keyitem`, `lockpick` and `guild` are all 0 |
| `lockpick` | `0` | with a key set, 0 means anyone with Pick Lock skill and a pick can open it (`lockpick <= skill`); the docs' "-1 = unpickable" has no special case in `doors.cpp` |
| rest | stock defaults | `nokeyring 0`, `triggerdoor 0`, `door_param 0`, `invert_state 0`, `dest_zone 'NONE'`, `client_version_mask 4294967295`, `close_timer_ms 5000`, `min/max_expansion -1`, `version 0` |

The hinge is at the model's origin, so the row's position is one jamb of the opening, not its
centre: the slab runs along local -y from `pos`, turned by `heading` (task 4 offsets it).

Sources: the RoF2 install (archives and `Logs\dbg.txt`); EQEmu/Server
`common/repositories/base/base_doors_repository.h` and `zone/doors.cpp` (master,
2026-11-16); docs.eqemu.dev "doors" schema and "Door Open Types"; EQEmu/zone-utilities
`src/azone/map.cpp` and `src/common/eqg_loader.cpp`; EQEmulator forum threads on doors in
newer zones (via search snippets; the pages refused direct reads). Content rephrased.

---

## Dungeon materials and the era's texture fidelity

Researched 2026-12-09, at the user's request: "Research materials used in dungeons and then come
up with a list. Be fine to have specificity a floor won't be the same type as a wall", then
"also consider the era of graphics and graphical fidelity of this type of game". **Status:
research only; no path chosen yet** ([P-5-263](pillars/P-5-look-and-feel/OPEN.md#p-5-263)).

### What real underground spaces were built from

- **Castle dungeons** sat in the dark, damp lowest parts under the keep. Walls were stone, often
  2.5 to 6 m thick and mortared. Vaults were stone or brick, built over timber centring. Ground
  floors were beaten earth, stone or plaster; upper floors were timber, sometimes tiled.
- **Catacombs** (Rome) were cut into tufa, a volcanic rock that is soft when fresh and hardens in
  air. Burial niches (loculi) were cut in tiers along the walls and sealed with tiles, slabs or
  mortar. Walls were sometimes coated in lime, clay or plaster, and light shafts were cut down
  through several levels.
- **Ossuaries** (Paris) are old limestone mine workings, with bones stacked along the walls for
  display and storage, not as structure.
- **Mines** hold the roof with timber: four-piece sets (two posts, a cap, a sill) and cribs (square
  pens of crossed logs, often filled with waste rock). Firm rock stands with no timber at all, and
  old timber shows dry rot.

### What stock EQ does (measured)

A survey of 28 classic-to-PoP `.s3d` zones in the RoF2 install: Befallen, Unrest, upper and lower
Guk, Sol A and B, Kedge, Crushbone, Najena, Mistmoore, Sebilis, Kaesora, Runnyeye, Permafrost,
Paw, Cazic-Thule, the Hole, Ak Anon, Qeynos, the Qeynos catacombs, Erudin palace, Neriak,
Charasis, Chardok, Karnor, Droga, Kurn and Frozen Shadow. The scripts are in
`F:\Dev Projects\eq_s3d-scratch\texsurvey\`.

| Measure | Stock |
|---|---|
| Texture size | 2,617 of 2,802 (93%) are 256×256; most of the rest are 128 or 64 on a side, and 6 zones have a few at 512 |
| Format in the RoF2 install | all DXT1 (the reissued client's DDS, opaque or 1-bit alpha) |
| Animated bitmaps | 217 of 1,898 (11%): water, falls, lava, slime, blood, fountains |
| Materials per zone | 14 (Befallen, Kedge) to 243 (Qeynos); about 50 is typical |
| Render methods | about 89% plain opaque; the rest are masked, see-through or invisible boundary surfaces |
| Polygons per zone | about 7,000 (Kedge) to 46,000 (Frozen Shadow); the Hole is the outlier at 116,000 |
| Texture names | split by surface: Guk's `gukw` (wall), `gukf` (floor), `gukc` (ceiling); `wall`, `floor`, `roof`, `ceiling`, `side` and trim names (`bricktrim`) throughout |

What else is known about that era, not measured here:

- EverQuest shipped in 1999 for the first consumer 3D cards. The 3dfx Voodoo family's textures
  top out at 256×256, which is why 256 is the ceiling in classic zones. The original files were
  palettized BMPs; the RoF2 install reissues them as DXT1.
- Lighting is baked into per-vertex colour, plus a few dynamic light sources. There are no normal
  maps, specular maps or dynamic shadows. All the shading a surface has is painted into its
  texture or carried by vertex colour.
- There are no decals and no blending of two textures on one polygon. A change of material (a
  damp foot on a wall, a trim band, a moss edge) is its own texture on its own polygons.

### Conclusions for our texture library

1. **Floor, wall and ceiling are separate materials, and stock does that.** Each theme should
   name one for each surface. Today only `dungeon`, `rock` and the city set have a ceiling
   recipe ([`styles/texture_recipes.json`](../styles/texture_recipes.json)); the rest fall back.
2. **We are far short of stock's variety.** Stock uses about 50 materials per zone; a theme of
   ours uses 2 or 3. Variants of a family (worn, cracked, damp, mossy) are the cheap way to close
   that gap.
3. **Paint to 256×256, read at a distance.** Strong value contrast, few colours, big shapes. Fine
   detail does not survive the size: grave-slab lettering becomes suggestive marks, not text.
   Our textures are already 256 ([`generators/textures/base.py`](../generators/textures/base.py)
   `TextureSpec.size`).
4. **Bake the light and grime into the texture.** With no normal maps, joints, wear and soot must
   be painted in, as stock does.
5. **Transitions are separate strips, not overlays.** A damp band, a trim or a moss edge is a
   second texture on its own row of polygons (stock's `bricktrim`, `side`), which matches the
   blend rule that built surfaces cut hard ([`docs/LESSONS.md`](LESSONS.md)).
6. **Some materials want animation or a mask.** Lava cracks, slime and dripping water animate in
   stock (11% of bitmaps); grates and bone piles would want a mask. Whether our EQG writer can
   carry either is not yet checked.

### The materials list

Each row says what it suits and whether a family we already paint covers it (`dressed_stone`,
`brick`, `flagstone`, `cobble`, `cave_rock`, `planks`, `plaster`, `ice`, `earth`, in
[`generators/textures/painters/`](../generators/textures/painters/)) or it needs a new one.

**Floors** (walked on, so worn and dirty):

| Material | Suits | Family |
|---|---|---|
| Beaten earth with straw and grit | castle cellar, warren | `earth` variant |
| Worn flagstone, dished and cracked | castle, keep | `flagstone` variant |
| Herringbone or basketweave brick | hall, temple | new (brick paving) |
| Mosaic or terrazzo, cracked, tiles missing | temple | new |
| Polished marble slabs with a border band | temple, tomb | `flagstone` variant |
| Grave slabs with worn marks | crypt | `flagstone` variant |
| Brick channel with a slime gutter | sewer | new (brick paving) |
| Packed spoil with cart ruts and ore stains | mine | `earth` variant |
| Flowstone with rimstone ridges | natural cave | `cave_rock` variant |
| Cooled basalt crust with glowing cracks | lava | new; animated in stock |
| Obsidian | lava | new |
| Mud with sunken boards | swamp ruin | `earth` + `planks` |
| Packed snow and frost-heaved ice | ice | `ice` variant |
| Grimed flags round a drain grate | prison | `flagstone` variant + masked grate |
| Huge rough-cut slabs | giant, troll | `flagstone` variant (few, big cells) |

**Walls** (built or carved, damp from the floor up):

| Material | Suits | Family |
|---|---|---|
| Rubble masonry, thick mortar | castle | new |
| Dressed ashlar | castle, fortress | `dressed_stone` |
| Damp foot with salt bloom | any built wall underground | new strip texture |
| Brick with stone corner blocks | keep | `brick` variant |
| Cut tufa with pick marks | catacomb | new |
| Tiered burial niches, some sealed | catacomb, crypt | new |
| Stacked bones and skulls | ossuary | new |
| Flaking plaster over stone, faded paint | tomb | `plaster` variant |
| Carved relief or glyph frieze | temple | new (band texture) |
| Timber sets over raw rock, some rotted | mine | new (`planks` + `cave_rock`) |
| Ore-veined rock (quartz, copper green, iron red) | mine, cave | `cave_rock` variant |
| Banded strata (sandstone, shale) | cave | `cave_rock` variant |
| Basalt columns | cave, lava | new |
| Flowstone drapes | limestone cave | `cave_rock` variant |
| Moss and root-crept stone | wet zones | new strip texture |
| Rune-cut black stone | wizard | `dressed_stone` variant |
| Packed mud with stones | goblin, kobold warren | `earth` variant |
| Clear ice over rock | ice | `ice` |
| Rotting log palisade | swamp, orc | `planks` variant |

**Ceilings** (seen from below in the dark, so pattern matters more than detail):

| Material | Suits | Family |
|---|---|---|
| Barrel vault, courses running along it | castle | new (vault) |
| Rib vault | hall | new (vault) |
| Timber joists with planks | keep | `planks` variant |
| Cribbed logs with lagging | mine | new |
| Rough tufa with a light-shaft ring | catacomb | new |
| Stalactite-pocked limestone | cave | `cave_rock` variant |
| Soot-black rock | any lit space | `cave_rock` variant |
| Mineral-crusted, dripping stone | wet zones | `cave_rock` variant |
| Coffered panels | temple | new |
| Smoke-stained basalt, warm underglow | lava | `cave_rock` variant |

**First candidates** (most effect for the work): tufa with niches (a whole crypt theme from one
wall), timber sets over rock (what reads as a mine), the damp-foot strip (makes any built wall
read as underground), flagstone and cave-rock variants, the two vault ceilings, and basalt crust
for lava.

Sources: Goodreads, "How to build a medieval castle"; World History Encyclopedia, "Medieval
Castle"; Designing Buildings, "Medieval wall construction"; museum.de audio guide on vaulting;
Wikipedia, "Roman catacomb" and "Catacomb"; International Catacomb Society, "The Structures of
the Catacombs"; CENT Magazine, "Barebones: the cities of bones"; 911Metallurgist, "Timbering
Underground Mining Tunnels & Galleries"; US CDC/NIOSH, wood crib design method; CIM Bulletin,
Daly-Judge tunnel rehabilitation; the RoF2 install (measured above). Content rephrased.

## Dungeon materials by civilization, trim, raw materials and gems

Researched 2026-12-12, at the user's request: "i want to ensure we consider things like
ossuaries, crypts, and temples inspired both by civilizations that exist both in everquest and in
real life", then "consider as well when you make it, things like nooks, edging for walls or
walkways. also we need to consider raw materials like wood planks for docks and decks, wood for
handrails or support beams, metal, etc. also consider what various gem stone textures might be as
well", and "there's a variety of wood types mostly differentiated by the color, so as long as we
keep a generic enough base texture we can probably recolor the wood itself". Extends
[the list above](#the-materials-list). Families in *italics* are new; the rest are painted today.

Source marks: **[EQ]** what the zones are known for, not yet measured against the files (the
survey scripts above cover 28 of them); **[real]** from the sources at the end; **[general]**
general knowledge, not sourced here.

### EverQuest civilizations [EQ]

| Civilization (zones) | Floor | Wall | Ceiling | Family | Overlap |
|---|---|---|---|---|---|
| Iksar (Sebilis, Kaesora, Karnor's, Charasis) | green-grey flags, moss in the joints | serpent and scale reliefs on green stone, root-crept | corbel-stepped stone | `flagstone`; *relief*; *vault* | moss strip above |
| Sarnak (Chardok) | dark basalt flags | black stone with angular carved bands | flat slabs over beams | `flagstone`, `dressed_stone`; *timber* | new |
| Cazic-Thule's faithful | blood-stained grey steps | grey-green stone with fear masks | corbel vault | *relief*; *vault* | new; pairs with Maya |
| Froglok and troll (Guk, Innothule) | wet green flags, slime gutter | mossy green block, algae at the water line | rough damp stone | `flagstone`, `dressed_stone`; damp strip | above (damp foot, gutter) |
| Erudite (the Hole, Paineel, Erudin) | pale marble with a border band | white and blue marble, fluted pilasters | coffered panels | `flagstone`; *relief*; *vault* | above (marble, coffers) |
| Teir'Dal (Neriak, Mistmoore) | dark polished stone | black stone with rune cuts | rib vault | `dressed_stone`; *vault* | above (rune stone, rib vault) |
| Dwarf (Kaladim, the mines) | smoothed rock with cart ruts | carved rock faces, timber sets, gold trim | timber beams over rock | `cave_rock`; *timber*; *trim* | above (mine timber); gold trim new |
| Gnome (Ak'Anon) | riveted plates and grates | bolted plate, pipes | metal girders | *metal* | new |
| High and wood elf (Felwithe, Kelethin) | white flags with green inlay | pale stone with leaf carving | arched white vault | `flagstone`; *relief*; *vault* | new |
| Ogre and troll (Grobb, Oggok) | mud with sunken boards, hides | crude piled stone, log palisade | thatch and poles | `earth`; *timber* | above (mud boards, palisade) |
| Necromancers (Befallen, Qeynos catacombs) | grave slabs | plain block, burial niches | low barrel vault | `flagstone`; *relief* (niches); *vault* | above (grave slabs, niches) |
| Haunted house (Unrest, Frozen Shadow) | broken floorboards, rugs | peeling wallpaper, wood panels | plank and joist | *timber*; `plaster` | partly above; wallpaper new |
| Goblin and gnoll caves (Runnyeye, Paw) | packed dirt, walkways | raw rock with lashed scaffolds | rough rock | `earth`; `cave_rock`; *timber* | above (warren mud) |
| Orc in elf ruins (Crushbone) | cracked old paving | elven stone patched with timber | open or plank | `flagstone`; *timber* | new |
| Dragon and fire (Sol A and B) | basalt with glowing cracks | red rock, basalt columns | smoke-stained basalt | `lava`; `cave_rock` | above; lava done (S-419) |
| Ice (Permafrost, Velious giants) | frost-heaved ice | ice over rock, giant blocks | icicle-hung rock | `ice` | above |
| Sea (Kedge Keep) | sand and coral | coral-crusted stone | coral ribs | *coral*; `cobble` | new |

### Real-world civilizations

| Civilization | Floor | Wall | Ceiling | Family | Overlap |
|---|---|---|---|---|---|
| Egypt, rock-cut tomb [real] | sand-dusted limestone | painted plaster in bands of figures and glyphs; red granite burial chamber | yellow stars on blue | `plaster`; `dressed_stone`; *star ceiling* | new |
| Maya temple [real] | lime plaster [general] | limestone over rubble, red stucco, glyph panels, serpent masks | corbel vault of stepped stones | `plaster`; *relief*; *vault* | new |
| Aztec temple [general] | red volcanic flags | red and black volcanic stone, skull-rack wall | flat beamed | `flagstone`; *bones* | new |
| Khmer temple, Angkor [real] | sandstone over laterite | bas-relief galleries, dancing figures on pillars, carved lintels | corbelled sandstone | `flagstone`; *relief*; *vault* | new |
| Greek and Roman tomb [general] | mosaic or marble slabs | columbarium of small urn niches, marble veneer | coffered or barrel vault | *mosaic*; *relief* (niches); *vault* | above (mosaic, coffers); columbarium new |
| Roman catacomb [real, above] | tufa | cut tufa with tiered niches | tufa with a light shaft | *relief* (niches) | above |
| Gothic crypt [general] | tomb slabs with brass lettering | ashlar with tracery arcades | rib vault | `flagstone`; *relief*; *vault* | above (rib vault, slabs) |
| Norse burial [general] | earth and stone | vertical stave timber with interlace carving | turf over timber | *timber*; *relief* | new |
| Paris catacombs [real, above] | limestone grit | stacked long bones with skull bands | rough limestone | *bones* (stacked) | above |
| Sedlec ossuary [real] | stone flags | bone garlands and skull chains, bone pyramids | vault with a bone chandelier (a model) | *bones* (garland) | new layout |
| Capuchin crypt, Rome [real] | soil, grave beds | skulls, pelvises and thigh bones laid in patterns | bone motifs over plaster | *bones* (pattern); `earth` | new layout |

### Nooks, niches and edging

Stock splits a change of material onto its own row of polygons
([conclusion 5](#conclusions-for-our-texture-library)), so each of these is its own texture:

| Material | Suits | Family |
|---|---|---|
| Arched burial niches in tiers, some sealed | catacomb, crypt, columbarium | *relief* (niches) |
| Shrine nook with a carved surround | temple, iksar | *relief* |
| Moulded cornice or skirting band | castle, Erudite, temple | *trim* (moulding) |
| Dentil band under a cornice | Greek, Erudite | *trim* (dentil) |
| Rope or cable band | dwarf, sea | *trim* (rope) |
| Metal edge band with rivets (walkway lip, stair nosing) | gnome, dwarf, forge | *trim* (strap) |
| Kerb stones along a walkway | city, sewer | `flagstone` strip |

### Raw materials

Wood species and metals differ mostly by colour, so each form is one neutral texture recoloured
by its material's base colour (the user, above): oak, pine, cedar, ebony, mahogany and
weathered driftwood are colours of one `timber` picture, as iron, bronze, copper and gold are
colours of one `metal` picture.

| Form | Suits | Family |
|---|---|---|
| Deck and dock planks with gaps, nails and wear | docks, ships, walkways | *timber* (deck) |
| Squared support beam with adze marks and bolts | mines, halls, scaffolds | *timber* (beam) |
| Round pole or handrail | rails, palisades, ladders | *timber* (pole) |
| Riveted plate | gnome, doors, forges | *metal* (plate) |
| Hammered sheet | bronze doors, gold leaf, copper roofs | *metal* (sheet) |
| Rust, verdigris or tarnish over either | old or wet metal | *metal* patina |

### Gems and crystal

| Material | Suits | Family |
|---|---|---|
| Crystal cluster wall: bright prism facets | crystal caverns, Velious | *gem* (cluster) |
| Gems set in stone | treasure rooms, Erudite, dwarf | *gem* (inlay) |
| Polished stone: jade, obsidian, marble | iksar (jade), lava (obsidian) | *gem* (polished) |

Ruby, sapphire, emerald, amethyst, topaz, diamond and quartz are colours of the same pictures.

Sources: World History Encyclopedia, "Maya Architecture"; Wikipedia, "Khmer architecture",
"Ancient Egyptian architecture" and "Capuchin Crypt"; National Geographic, "Sedlec Ossuary".
Content rephrased.

---

## Rule system design: how the generation layers hand off (Dec 2026)

The question: before writing a large, fleshed-out rule set, does the design of the rule files
hold up, and what should change first? Reviewed against the repository at af1bba1 and against
how other procedural generation tools let people write rules. The full write-up, with the
editor and tooling proposals, is the "eq_s3d rule writing" evaluation doc; this records what
was decided and why.

### Verdict: keep the layers, fix the hand-offs — ADOPTED (changes 1 to 3)

Kept as designed, each for a reason other tools bear out:

- **Top-down order** (graph, then rooms, then decor and materials). This is the split between a
  mission graph and the space built for it in Dormans' graph grammars, and Dungeon Architect's
  split between a layout and the theme that dresses it.
- **Abstract room kinds in the graph, concrete content later.** Topology says lair or hall; the
  theme decides what it becomes. This is Dungeon Architect's marker idea: the layout emits named
  markers and a theme file maps markers to meshes, so one layout set serves many themes.
- **Separate axes** for purpose (theme), builder (race), element and zone type, much as Caves of
  Qud keeps culture separate from biome in its population tables.
- **Rules as checked data, measured against stock zones.** Few of the tools surveyed check their
  rule files this strictly.
- **Generate, then test and redraw** within the time budget, rather than a constraint solver.

What needed changing is how a later layer learns about an earlier one. A later layer could only
ask a room one thing at a time (its theme, race, kind or room type), and the step that turns a
graph kind into a room type was Python reading only the theme and the room's depth. Seven
changes were ranked by how much they matter for a large rule set and how costly they'd be to
make later; the user adopted the first three:

1. **One condition model for every family.** Any entry can say when it applies (`when`, the
   topology rules' existing condition table, widened), and more conditions means more specific,
   as in CSS. Lets a rule target a combination, such as a kobold tomb's lair.
2. **Tags on graph rooms, carried down** (`rules/tags/tags.toml`). Topology rules tag nodes; a
   room gathers tags from its zone, District, wing and node. The room type still says what the
   room needs, and the tags filter which models fit (prefer, require or exclude a look). This was
   the user's own framing: "an ice theme might filter the furniture, but the room determines
   which specific furniture it can use". It generalises what decor already did for culture
   (Sets by race, then theme, then zone type) to any tag, as Caves of Qud fills population
   pools by tag rather than by listing every case. Model looks are seeded from the stock zones a
   model is placed in, as door models already take their themes from zones.
3. **Room purposes as rule data.** The kind-to-room-type step moves from Python into a rule file
   that can also read race and tags.
4. **Material roles** (adopted Dec 16). `rules/materials/materials.toml`: a room's tags or
   room type ask for a role (polished, wet stone), each theme fills the role with a texture, and
   the choice is made once per zone (or District) so every room asking for it matches. A graph
   room can set its own look for a one-off. This splits what a room needs from which texture
   fills it, as RimWorld's stuff categories (a building asks for "stony"; the base picks granite
   or marble), Bethesda's material swaps and Dungeon Architect's per-theme marker mappings do.

Ranked but not yet adopted: shared rule fragments and
one add/replace/remove merge model for every layer file (5, as RimWorld's XML patches name each
operation), themes, races and room type properties as data (6), and locks, keys and set pieces
in the graph rules (7, Dormans-style mission rules; least pressing, since EverQuest treats them
as advisory).

### Surveyed approaches

| Tool | How rules are written | What carries over to eq_s3d |
|---|---|---|
| Ludoscope / Unexplored | Subgraph rewrite rules in modules, run by an ordered recipe | Our topology method already; a step-through of which rule fired where |
| WaveFunctionCollapse, DeBroglie, MarkovJunior | Tile adjacencies or rules learned from an example; constraint lists | Not for a room graph (rejected below); a lint for pieces with no neighbour |
| Tracery | JSON symbols with lists of alternatives | Write the literal case first, then abstract it |
| Houdini digital assets | Node networks packaged with a short list of exposed parameters | A few knobs per layer for most writers, the full body for experts |
| Dungeon Architect | Layouts emit markers; theme files map markers to meshes | Markers (our kinds and now tags) as the contract between layers |
| Edgar | Level graph plus room templates with typed door sockets | Defaults, then shared sets, then per-room overrides |
| Caves of Qud | XML blueprints with inheritance and tag-built population tables | Tags select content; sample a table many times to see its spread |
| RimWorld Defs | XML with abstract parents and named patch operations | One written-down merge word per operation |
| Taplo, Tombi, CUE | TOML or config checked against a schema | A schema per family, generated from the loaders, for editor help |
| CityEngine CGA, Spelunky | Shape grammars; character-grid room templates | Re-roll only the layer being edited |

Two gaps run through nearly all of them: explaining why a rule didn't fire, and checking that
every marker one layer emits is handled by the next. eq_s3d's topology preview already shows
why-not notes.

### Evaluated and not adopted

- **Wave function collapse for topology.** It suits tile adjacency; a room graph with sizes,
  levels and reattachment is a better fit for graph rewriting.
- **A constraint solver (answer set programming).** Smith's work shows it can express design
  constraints declaratively, but our test-and-redraw loop already fits the time budget and keeps
  rules readable.
- **Leaving TOML.** The format stays; each family's loader does the checks.

### Sources

- Boris the Brave, Dungeon generation in Unexplored:
  https://www.boristhebrave.com/2021/04/10/dungeon-generation-in-unexplored/
- Dormans, Adventures in level design (2010): https://pcgworkshop.com/archive/dormans2010adventures.pdf
- WaveFunctionCollapse README: https://github.com/mxgmn/WaveFunctionCollapse
- MarkovJunior syntax: https://github.com/mxgmn/MarkovJunior/blob/main/syntax.md
- DeBroglie config files: https://boristhebrave.github.io/DeBroglie/articles/config_files.html
- How Townscaper works:
  https://www.gamedeveloper.com/game-platforms/how-townscaper-works-a-story-four-games-in-the-making
- Tracery: https://github.com/galaxykate/tracery
- Houdini asset parameters: https://www.sidefx.com/docs/houdini/assets/asset_ui.html
- Dungeon Architect themes and Grid Flow graph: https://github.com/coderespawn/docs.dungeonarchitect.dev
- RimWorld stuff (material categories a building asks for): https://rimworldwiki.com/wiki/Stuff
- Fallout 4 Creation Kit Material Swap form: https://falloutck.uesp.net/wiki/Material_Swap
- Edgar room templates and level graphs: https://ondrejnepozitek.github.io/Edgar-Unity/docs/basics/room-templates,
  https://ondrejnepozitek.github.io/Edgar-Unity/docs/basics/level-graphs
- Caves of Qud populations and objects: https://wiki.cavesofqud.com/wiki/Modding:Populations,
  https://wiki.cavesofqud.com/wiki/Modding:Objects
- RimWorld XML patches and abstract Defs: https://rimworldwiki.com/wiki/Modding_Tutorials/Xml_Patches,
  https://spdskatr.github.io/RWModdingResources/abstracts
- Tombi JSON Schema and Taplo schema: https://tombi-toml.github.io/tombi/main/docs/json-schema/,
  https://www.schemastore.org/taplo.json
- CUE defaults: https://cuelang.org/docs/tour/types/defaults
- CityEngine shape grammar tutorial:
  https://doc.arcgis.com/en/cityengine/latest/tutorials/tutorial-6-basic-shape-grammar.htm
- Spelunky level generator explainer: https://tinysubversions.com/spelunkyGen2/
- Smith, Answer Set Programming for PCG: https://course.ccs.neu.edu/cs5150f14/readings/smith_asp4pcg.pdf

Not checked against a page: Ludoscope Lite's interface, Tracery's editor features and
Houdini's live update.

## Rule editor forms: how other editors present settings (Dec 2026)

The first built form showed only the fields a file already had, as text boxes, with no
help. The rework follows four editors that turn a schema into a form.

| Editor | What it does | What we took |
|---|---|---|
| VS Code settings editor | Every setting in view with its description; enums as drop-downs with a line per value; search; a modified marker | Every field shown, unset ones as "(not set)"; pick lists; the filter box; the changed marker |
| react-jsonschema-form | A schema drives the form: an enum is a select, help text and errors sit under the field | Hints as the schema; the loader's error outlines its own field |
| Godot inspector | `##` doc comments become the property's tooltip; enum export hints become drop-downs | A field's tooltip from the comment above it in the TOML file |
| Unity inspector | `[Tooltip]`, `[Header]` and `[Range]` (a slider) on fields | `help`, section labels, and `min`/`max` sliders |

The rule files already explained their fields in comments, so the tooltips read those
first-hand where a family gives no `help`. A `when` key means the same in every file, so
its line is written once (`generators/conditions.py` `WHEN_HELP`).

### Sources

- VS Code, contribution points (settings schema, enumDescriptions):
  https://code.visualstudio.com/api/references/contribution-points
- VS Code, user and workspace settings: https://code.visualstudio.com/docs/getstarted/settings
- VS Code UX guidelines, settings: https://code.visualstudio.com/api/ux-guidelines/settings
- react-jsonschema-form, uiSchema: https://rjsf-team.github.io/react-jsonschema-form/docs/api-reference/uiSchema
- Godot, GDScript documentation comments:
  https://docs.godotengine.org/en/4.6/tutorials/scripting/gdscript/gdscript_documentation_comments.html
- Godot, GDScript exported properties:
  https://docs.godotengine.org/en/4.6/tutorials/scripting/gdscript/gdscript_exports.html
- Unity, TooltipAttribute: https://docs.unity3d.com/ScriptReference/TooltipAttribute.html

## Trees and foliage in EverQuest (Dec 2026)

The question: how does EverQuest build and texture its trees, so the generator's foliage can
look like it belongs? Answered from community texture and zone-editing write-ups and from this
repository's own measurements of the stock client (trees spec, design "Research findings").

### What the game does

- **Classic and Kunark trees are flat cards, not modelled canopies.** A tree is a handful of
  solid trunk faces wrapped in bark and two to six flat pictures of foliage crossed through the
  crown, "2D bitmaps that fake 3D by using perpendicular angles". Turning round one shows it is
  made of planes. Velious kept the method; Luclin and later zones moved to modelled 3D foliage
  with DDS textures.
- **The leaves are masked, not blended.** A leaf picture's background is palette index 0 (or
  magic pink) in an 8-bit BMP, drawn fully clear; the rest is fully opaque. The material's
  masked flag is what tells the client to cut it out. Our stock reading (`decor/stock.py`) maps
  that render method to the Chroma shader, and the EQG trees use `Chroma_*`/`Alpha_*` shaders
  for leaves and `Opaque_*` for trunks.
- **A zone shares very few tree textures.** A classic zone's `_obj.s3d` usually holds two or
  three tree textures that every tree in it uses, so a zone's woods read as one kind of place.
- **Measured shape** (the Karanas' TREE5, TREETRY, TREE71, TREE10, BPINE1): 31 to 40 triangles,
  about 15 solid trunk and 16 walk-through (WLD flag 0x10) double-sided canopy triangles; 35 to
  90 u wide, 46 to 130 u tall (a tall pine 304), sunk 2 to 6 u into the ground; 3 to 6 species a
  zone at scales 0.10 to 2.25. Burnt trees (the Bloodfields' OBJ_ snags) are fully solid.
  Density runs from about 12 trees per million square units (East Karana) to 77 (the Faydarks).
- **The pictures are hand painted**: clumps of leaves lit from above, dark gaps between them,
  a few branches showing through, a hard ragged edge, in a 256-colour palette.

### What the generator does with it

- Trees stay cards on a sunk trunk (`generators/vegetation/models.py`), now in six forms:
  broadleaf, conifer, willow (cards reaching low for hanging strands), dead (bare-branch cards
  over a taller trunk), bush (a trunk stub under cards standing on the ground) and palm (frond
  cards and one level card on a tall leaning trunk). All within 24 to 96 triangles, canopies
  walk-through and double-sided.
- Bark and leaves are painted in that manner (`generators/textures/painters/foliage.py`):
  tileable bark in seven looks and leaf cards in six, with stepped tones like a palettised
  texture and a binary alpha for the Chroma shader. Clear pixels are fully transparent and carry
  the nearest leaf's colour, not black, so a filtered edge shows no dark halo.
- Each kit keeps two or three species, as a stock zone keeps two or three tree textures:
  `styles/vegetation.json` holds the Karana plains, a Faydark-like deep forest, a swamp, snowy
  northern woods, a jungle and burnt ground. Only the plains biome uses a kit so far.

### Sources

- Shards of Dalaya forum, "Adventures in texture editing" (tree textures, masking, how trees
  are built): https://forum.shardsofdalaya.com/threads/adventures-in-texture-editing.28215/page-9
- EQEmulator forums, OpenZone thread (masked textures, palette index 0, placeable objects):
  https://www.eqemulator.org/forums/showthread.php?p=109193
- This repository: the trees spec's design "Research findings" (stock measurements) and
  `decor/stock.py` (the masked render method read as Chroma).

---

## Wall bands: trims, wall zones and texture alignment (Dec 2026)

Why an ossuary wall is painted in bands (S-453) and how the bands are placed. Asked after the
first banded wall showed a skull cut off where the wall met the ceiling, and the question of
how game artists and procedural generators handle textures used together on one wall.

### What the practice is

- **Tile textures plus trims.** Environment art covers large surfaces with textures that tile
  both ways and covers edges, transitions and seams with narrow trim strips that tile one way
  (a trim sheet), plus decals or floaters for one-off detail. The mesh is built or UV-mapped to
  fit the trim rather than the trim to the mesh. Nobody expects the big tiling texture to line
  up by itself at an edge; a trim over the edge is the standard fix. Insomniac textured most of
  an open-world game from one standard trim layout. [Frozenbyte, 80.lv, GDC 2015]
- **Wall zones.** Classical rooms divide a wall like a pedestal and column: a plinth or
  baseboard, a dado (wainscot) capped by a chair or dado rail, the field, then a frieze and a
  cornice at the ceiling. Wainscot height is commonly given as a fifth to a third of the wall,
  with no fixed rule; a tall wall with a shallow frieze wants a deeper dado. [JLC, Victorian
  Society]
- **One texel density, world-aligned mapping.** Pick one texels-per-unit figure so textures
  side by side match in scale, and map in world units so a pattern runs on unbroken across
  separate pieces. Triplanar projection extends that to surfaces that aren't axis-aligned, at
  the cost of blending and extra texture reads. [Frozenbyte, Unreal docs, Catlike Coding]
- **Procedural placement.** Split grammars (CGA) cut a facade recursively into bands and tiles,
  round a repeat to a whole count and stretch it slightly so whole tiles fill the span, and
  split at snap lines so parts start cleanly; attributes choose each part's material. Modular
  kits snap to a coarse grid and use "glue" pieces to hide joins. Wave Function Collapse picks
  tiles from declared neighbour rules. [Müller et al., Wonka et al., Skyrim GDC 2013, WFC]

### What the generator does with it — ADOPTED

- A look's `base`, `trim` and `cap` (rules/materials/materials.toml) paint the one flat wall in
  zones: the base on the lower third (5 to 12 u), a trim course capping it, the look's wall
  above, and a cap trim under the ceiling. Nothing is added to the wall's geometry; its faces
  are cut on the band lines (`MeshBuilder._band_walls`, `_cap_walls`).
- A base of `"dungeon"` is the room's own wall before the look, kept on the walls' world
  mapping, and its top snaps to that brick's joints (`_courses_per_tile`), so the courses run on
  from the walls round it: one texel density and snap lines.
- The bones start a whole tile at the shelf's top, so their rows stand whole on it (anchoring
  the tiling at a meaningful edge), and the cap covers the part row the ceiling cuts.
- The cap's `v` is measured down from the wall's own top edge, found per flat wall, so it
  follows a sloped or curved ceiling. No source found covers this case directly; it is our own
  extension of the trim-over-the-edge practice.

### The ossuary's cornice — ADOPTED

- What a crypt has where wall meets vault is plain: a chamfered string course or impost, the
  Norman ornaments on it being billet (a row of short rolls) and chevron. [Looking at Buildings]
- Real bone walls finish their faces with the bones themselves: the Paris catacombs face their
  walls with rows of femur and tibia heads, ends out, between rows of skulls; Sedlec hangs
  garlands and chains of bone. [Catacombes de Paris, Atlas Obscura]
- So the bone looks' cap (`craft_trim_knuckles`, painter profile `knuckles`) is a plain stone
  lip against the ceiling over two staggered rows of bone ends, each showing its two knuckles,
  which reads like billet ornament made of bone. It is 3 u deep (`WALL_CAP`), and one tile of
  it runs as far along the wall as it is deep, so the ends stay round at any texel density.

### Doorway surrounds — ADOPTED

- An opening in a finished wall is framed: a casing or architrave in joinery, and in masonry
  dressed stone jambs and a head (or lintel) round the opening, often in a finer or paler
  stone than the wall's own, the same way corners are quoined. It is the doorway's version of
  the trim-over-the-edge practice above: the frame covers the line where the wall's tiling
  meets the opening. Rough rock, timber and bone walls are left plain.
- So a room whose wall, or the base its look stands on, is brick, dressed stone or plaster
  (`materials.FINISHED_FAMILIES`) gets `door_surround = craft_door_surround_wall`
  (`apply_door_surrounds`), and `MeshBuilder._surround_doors` paints it on the room's own wall
  round each doorway: jambs beside it and a head over it, about a fifth of the opening wide
  (2 to 4 u). The texture is one squared block to the tile (painter profile `surround`: a
  tooled margin round a pitched face), mapped square and evened so whole blocks span the
  head. Nothing is added to the geometry, as with the bands.
- Not yet: rooms built from an Outline, whose doors are cut another way, and corridors'
  own frames (a Transition's `frame`, which already stands in a doorway pack texture).

### Doorway frames by wall material — ADOPTED

- A builder frames a door in the wall's own trade, so the frame follows the wall:
  - **Fortress stone:** rusticated blocks, often long and short in turn up the jambs (a
    Gibbs surround is the best known form), the same treatment as quoins on a fort's corners.
  - **Temple stone and carved walls:** a classical architrave, an outer moulding over two or
    three fasciae that step back towards the opening and run round it.
  - **Brick:** gauged (rubbed) brick, bricks cut to fit with fine joints, set on end over the
    head as a soldier course, in the wall's own brick.
  - **Plaster:** a plain raised plaster band with a bead along the opening.
  - **Timber:** a planed casing, the head casing over the side casings, an edge chamfered.
  - **Metal and gem walls:** a riveted strap frame in iron or gilt.
  - **Rock cut, ice and bare bone walls:** no frame; a bone wall's stone base still frames
    its doors (dressed stone, as the Paris catacombs' carved stone portals do).
- In the generator: `materials.door_frame(wall)` picks the frame set by the wall's recipe
  family (dressed stone and brick: the wall's own courses, below). Brick and plaster frames
  have no colour of their own (`WALL_COLOURED_FRAMES`): `apply_door_surrounds` paints them in
  the colour that makes them show, once graded, the mean colour the wall's own texture shows
  (`_matched_colour`), so a wizard's purple brick gets purple gauged brick and a city's warm
  plaster gets warm plaster (the wall is graded to the city look, the frame to the dungeon one,
  so the wall's colour alone came out grey on the frame).
- Frames whose bands run along them (architrave, rustic, gauged, stucco, casing, strap) carry
  the recipe parameter `turn`: `_surround_doors` maps the jambs turned, so each band's outer
  edge stays outermost and the bands run round the door; the head sits over the jambs, the
  way a head casing does. The block surround is mapped square and needs no turn.
- Not yet: a doorway a corridor's Transition already frames in geometry (a splayed frame)
  keeps that, and the paint stops at the wider hole it cuts.

#### Fit check against the walls and the classic look (Dec 17) — ADOPTED

Each frame was laid on its own wall at its real size and measured against the classic dungeon
band (`styles/dungeon.json` `textures.look`) and the era-style retro trims in
`assets/textures/kenney-retro-fantasy`.

- All frames sat inside the band, but flatter than its median: contrast (`lum_std`) 0.045 to
  0.065 against the median 0.069; the retro door frames run 0.12 to 0.14. The classic walls
  carry grime, chips and dark joints, and a clean frame among them reads as new work.
- Texel density mattered less than expected: resampled to the walls' ~10 texels a unit, the
  frames looked much the same at play distance. Block size mattered more: one square block to
  each frame width gave 3 u stones beside the tomb's 8 u stones and the fort's 6 u stones,
  while jamb stones and quoins are as big as the wall's or bigger.
- Changes: a `length` recipe parameter lays a turned frame's repeat over that many frame widths
  (surround 2, rustic 3, iron, gilt and plaster 2), and the painter draws the tile that much
  finer along X (`_long`, `_long_fbm`) so stones stay square-grained; `_wear` adds the walls'
  grime and chips; gauged brick takes dark mortar joints and per-brick tones; plaster takes the
  wall's stains and hairline cracks; iron becomes `riveted` (rivets at the wall plates' pitch,
  rust bleeding from them); gold becomes `gilt` (bright beads with dark lines and tarnish).
- Kept: the temple architrave, the timber casing and the carved frame on glyph walls already
  fitted; the architrave takes light wear only.

#### The head rests on the jambs (Dec 17) — ADOPTED

In a built opening the head is a lintel carried by the jambs: a lintel over a door "rests on
the jambs" (Building Construction, Lintels, Window and Door Heads), and a square-cut head casing
is "laid on top of the side casings" (Fine Homebuilding, Casing a door). The frames now draw it
so: the jambs' courses start at the head's underside, so a joint shows where it bears on them.
Two choices of ours, not from these sources: the head is `SURROUND_HEAD` (1.35) jamb widths deep,
since it spans the opening, and runs `SURROUND_EAR` (0.3) jamb widths past each jamb's outer edge
(the "ears" of a classical head), so it reads as resting on the jambs rather than as one band.

- Building Construction, Lintels, Window and Door Heads:
  https://chestofbooks.com/architecture/Building-Construction-3-1/Lintels-Window-And-Door-Heads.html
- Fine Homebuilding, casing a door (a square-cut head laid on the side casings):
  https://www.finehomebuilding.com/project-guides/trim/casing-a-door

#### Laid walls frame doors in their own courses (Dec 17) — ADOPTED

The user, on the four-door sheet: the frames' blocks didn't match the walls, or their detail
didn't fit the rest, and the tomb's frame on rough cave rock looked wrong. In real ashlar and
brick a door's jambs are part of the wall's own coursing: the jamb stones are the wall's stones
cut square at the opening, often long and short in turn (quoining), with a single lintel stone
over the head; in brick the head is a soldier course of the wall's own bricks. A frame painted
at another scale or grain reads as a decal.

- Dressed stone and brick walls now get `<set>_doorframe_wall`: the wall's own recipe and colour,
  with a `frame` parameter that lays strips in the tile (two jamb courses, a lintel or soldier
  course, a short quoin course) at the wall's block size (`recipes.frame_params`).
- `_surround_doors` maps those strips at the wall's own texel density: a jamb is as wide as one
  course, its slabs split on the wall's bed joints (`_wall_courses` fits the wall's UV plane), odd
  courses take the short quoin stone, and the head sits on a bed joint over the opening.
- A wall that becomes rough rock (`wall_styles` rough, hewn) drops its frame; rock-cut openings
  aren't framed, and nor is a breach's broken hole. Splayed corridor mouths are framed at the
  hole they cut (`_hole_edges`).
- The cuts leave no face the walk gate reads as an open seam: a quoin's end a hair from a corner
  moves to it, and `_drop_slivers` drops a face two of whose corners the gate's float32 rounding
  makes one (the built temple, flat, seed 2's room_4 retried on one before this).
- An adversarial review of the renders (four rounds) still flags: the tomb's frame is plainer
  than its skull wall and its head is pinched under the cornice; the corridor's reveal and
  ceiling materials don't match the room's wall.

#### Flat-arch heads, drafted margins and the passage's ceiling (Dec 18) — ADOPTED

A single lintel stone stretched across a wide opening reads as a smear at the wall's texel
density: real lintels are one stone only over narrow doors, and wider masonry openings take a
flat (jack) arch of upright voussoirs, or in brick a soldier course (Building Conservation,
brick arches; Wikipedia, Jack arch). Big dressed jamb stones are often drafted: a tooled
margin round a pitched or rubbed face, the way quoins are (Wikipedia, Ashlar; Quoin).

- The head is now a flat arch of upright stones at the wall's course height (brick: the soldier
  course), never one long lintel; `frame_params` drops its `lintel` key.
- Stones at least `DRAFT_MIN` (40) texels across take a drafted margin a tenth of the stone wide
  (`draft`), so the tomb's big frame stones carry the detail its skull wall does; brick and small
  stones keep plain faces, since a margin on them reads as a double border.
- A head under a cornice breaks the cornice over the opening (`break_cap`), as an architrave
  breaks a moulding, instead of being squeezed beneath it.
- A corridor takes its source room's ceiling (`layout.py`, the themed-parts loop and the entry
  corridor), so a passage under a herringbone or coffered room ceiling no longer shows dark rock.
- Frame cuts weld the corners on each cut plane to the walk gate's own 0.01 u float32 reading and
  drop a face of no area only where that pairs up more edges than it opens: the temple graph
  seed 4, froglok seed 18 and ogre outdoor stacked seed 577090037 builds pass the gate again
  ([P-5-398](pillars/P-5-look-and-feel/OPEN.md#p-5-398)).
- Left as they were (the same on master): a corridor between rooms of different finish takes the
  rougher wall (`transitions.py`), so a tomb passage between a skull hall and a rock cave is rock;
  a doorway's floor across the wall's thickness takes the wall's texture
  ([P-5-399](pillars/P-5-look-and-feel/OPEN.md#p-5-399)).


- Wikipedia, Jack arch: https://en.wikipedia.org/wiki/Jack_arch
- Wikipedia, Ashlar (drafted margins): https://en.wikipedia.org/wiki/Ashlar

#### Larger frame stones, framed reveals and dressed tomb passages (Dec 18) — ADOPTED

The user, Dec 18: a frame laid in the wall's own size of block shows every small misalignment
with the wall's courses, so frames take generally larger blocks; the frame's stone also wraps
round into the opening, after which the passage can be whatever its rooms call for; and a tomb
passage between a skull hall and a rock cave is dressed stone. Real dressed jambs are cut from
larger stones than the walling they stand in and return through the wall's thickness as the
reveal (Wikipedia, Ashlar; Quoin).

- Frame stones are `FRAME_SCALE` (1.75) times the wall's (`recipes.frame_params`); the head's top
  still lands on one of the wall's bed joints (`_on_course`).
- Each jamb is laid as whole stones of one height from its foot to the head, as near the frame's
  own course height as fits, so no thin stone is left at either end; every slab takes its texture
  from that one course line, whichever band of the wall it was cut from.
- `_wrap_reveals` carries the frame round into the corridor: its sides take the jamb's stones on
  the same course line and its roof the head's, one jamb width deep but no deeper than
  `REVEAL_SHARE` (a quarter) of the passage's run, so a short passage still shows its own walls.
  The room context reads those faces as the corridor's own walls and roof.
- A tomb passage from a skull hall takes the hall's dressed base (`_dressed_passage`), so it is
  tomb masonry, not cave rock, and the doorway's sill there is that stone.
- A room's banded wall keeps its base, shelf and cornice materials when no holder's own wall is
  of them any more (`_apply_look`); before, the ossuary's brick footing was silently dropped in
  every tomb whose rooms all turned to rock.
- Two adversarial reviews of the renders: the grazing-angle blur on the reveals is the preview
  renderer's (no anisotropic filtering), and close views show the joints running through. Still
  as on master: low rooms whose opening reaches the ceiling get no head; the wizard lair's
  threshold is its wall brick ([P-5-399](pillars/P-5-look-and-feel/OPEN.md#p-5-399)); a skull
  hall's cornice stops short on a narrow wall piece beside a door.

- Wikipedia, Ashlar: https://en.wikipedia.org/wiki/Ashlar
- Wikipedia, Quoin: https://en.wikipedia.org/wiki/Quoin

#### Walls in matching tile sets (Dec 19) — ADOPTED

The user, Dec 19 ("Go ahead"): walls in matching tile sets, as EverQuest's are. The desktop
session read the RoF2 install for this (Plane of Hate, `hateplaneb.s3d`; Mistmoore,
`mistmoore.s3d`): the carvings, trims and banners on those walls are painted into opaque 256 px
wall tiles of the same masonry, laid on the wall's own polygons beside the plain block tiles;
nothing is cut out with alpha or a key colour, laid in front of the wall, or blended.

- A masonry wall `<set>_wall` (dressed stone or brick) takes `<set>_frieze_wall` and
  `<set>_panel_wall` (`generators/textures/matched.py`): its own picture, as this build draws it
  (pack or recipe), with a frieze course or a carved panel painted in. Every other pixel is the
  wall's own, so the tiles match it in stone, colour and scale.
- `matched.courses` finds the picture's bed joints (rows dark across the tile, at one pitch that
  divides the tile); the frieze spans whole courses and the panel's top and foot sit on joints.
  A picture with no such courses (plaster, rock, a pack's small rubble) takes no set.
- Motifs follow well-known running patterns (the user's rule on patterned work), one per theme
  in `styles/texture_recipes.json` (`frieze`, `panel`): temple a Greek key and a laurel wreath;
  fortress dentils and a shield with a chevron; wizard lair a dogtooth course and a crescent in
  a ring of rune marks; tomb a guilloche and a funerary urn; the plain dungeon and sunken ruin
  friezes only. Carving is lit from the top left, as the walls' own stones are.
- `MeshBuilder._set_walls` lays them: the frieze round every wall of the room (angled corner
  walls too) on the first bed joint a course over the highest door head and its frame; a panel
  in each stretch of wall wide enough between doors and corners, centred between the floor and
  the frieze, not where a pillar or dais stands in front of the wall, and only where the wall
  is whole behind it. A piece covers exactly the carved rows, its UVs the wall's own shifted by
  whole courses, so its edges fall on the wall's joints at the wall's texel density.
- A banded ossuary wall (base, shelf, cornice) and rock walls take no set. The room context
  counts the matched tiles as the room's wall.
- Two adversarial reviews: the first had the guilloche, dogtooth, skull and a pentagram ward
  redrawn (the pentagram dropped as a symbol players may read badly), the carving's lighting
  turned the right way and the frieze run round angled walls; what the second left is
  [P-5-401](pillars/P-5-look-and-feel/OPEN.md#p-5-401). The Default mode draws laid doorway
  frames in the pack's grey stone ([P-5-400](pillars/P-5-look-and-feel/OPEN.md#p-5-400)).
- Default mode, frames and bone walls (the user, Dec 19: "Use wall's picture"): a laid
  doorway frame takes the wall's own pack picture as its stone (its colour plus its grain,
  the joints filled and the grain shuffled in small squares so no brick line shows through),
  shaded by the frame recipe's larger blocks with the wall's own contrast. The skull and bone
  walls (`craft_*`) are drawn by their recipe in every mode, as no pack picture is one. The
  carved bands and panels take the same grain, so they read as the wall's stone.

- Wikipedia, Meander (art): https://en.wikipedia.org/wiki/Meander_(art)
- Wikipedia, Dentil: https://en.wikipedia.org/wiki/Dentil
- Wikipedia, Guilloché: https://en.wikipedia.org/wiki/Guilloch%C3%A9
- Wikipedia, Dogtooth: https://en.wikipedia.org/wiki/Dogtooth

### Sources

- Frozenbyte wiki, tile textures and trim sheets (trims, seams, texel density):
  https://wiki.frozenbyte.com/index.php/3D_Asset_Workflow:_Tile_Textures_and_Trimsheets
- 80.lv, tiling textures in game environments (tiling plus trim and floater sheets):
  https://80.lv/articles/tiling-textures-in-game-environments/
- GDC Vault, "The Ultimate Trim: Texturing Techniques of Sunset Overdrive" (2015; abstract only,
  the talk may need a login): https://gdcvault.com/play/1022323/The-Ultimate-Trim-Texturing-Techniques
- JLC, classical proportions revisited (plinth, dado, cornice; wainscot heights):
  https://www.jlconline.com/how-to/interiors/classical-proportions-revisited_o/
- Victorian Society, plaster mouldings and dado rails (balancing dado and frieze):
  https://www.victoriansociety.org.uk/advice/plaster-mouldings-and-dado-rails
- Wikipedia, Gibbs surround (alternating blocks round a door):
  https://en.wikipedia.org/wiki/Gibbs_surround
- Wikipedia, Quoin (rusticated corner and opening stones): https://en.wikipedia.org/wiki/Quoin
- Designing Buildings, Architrave (the moulded frame round a door):
  https://www.designingbuildings.co.uk/wiki/Architrave
- JLC, a look at traditional trim designs (architrave and fasciae in door casings):
  https://www.jlconline.com/how-to/interiors/a-look-at-traditional-trim-designs_o
- Designing Buildings, gauged brickwork (rubbed brick, fine joints round openings):
  https://www.designingbuildings.co.uk/wiki/Gauged%20brickwork
- Building Conservation, brick arches (soldier courses and gauged heads):
  https://buildingconservation.com/articles/brickarch/brickarch.htm
- Fine Homebuilding, casing a door (head and side casings):
  https://www.finehomebuilding.com/project-guides/trim/casing-a-door
- Unreal Engine docs, texturing material functions (world-aligned textures):
  https://dev.epicgames.com/documentation/unreal-engine/texturing-material-functions-in-unreal-engine
- Catlike Coding, triplanar mapping:
  https://catlikecoding.com/unity/tutorials/advanced-rendering/triplanar-mapping/
- Müller, Wonka, Haegler, Ulmer, Van Gool, "Procedural Modeling of Buildings" (CGA shape
  grammar): https://course.ccs.neu.edu/cs5150f13/readings/muller_buildings.pdf
- Wonka, Wimmer, Sillion, Ribarsky, "Instant Architecture" (split grammars, attribute-driven
  materials): https://www.cg.tuwien.ac.at/research/vr/instantarchitecture/instant_architecture.pdf
- Game Developer, Skyrim's modular approach to level design (grid snapping, glue kits):
  https://gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design
- mxgmn, WaveFunctionCollapse README (simple tiled model, games that use it):
  https://raw.githubusercontent.com/mxgmn/WaveFunctionCollapse/master/README.md
- Looking at Buildings, Norman to Gothic ornament (billet, chevron):
  https://www.lookingatbuildings.org.uk/styles/medieval/ornament/detail-norman-to-gothic.html
- Catacombes de Paris, the ossuary (bone walls faced with rows of long-bone ends and skulls):
  https://catacombes.paris.fr/en/history/ossuary
- Atlas Obscura, Sedlec Ossuary (bone chains and garlands): https://www.atlasobscura.com/places/sedlec-ossuary

---

## Who built it and what happened: making a generated place readable (Dec 2026)

**The question.** A zone has a theme and may have a race, but nothing in it says who built it,
who holds it now, or what happened there. With texture art about to be cheap to make, what
should the extra pictures be spent on so that a place is interesting to walk through?

### What others do

- **Rules per culture, not random parts.** Ultima Ratio Regum generates religious buildings
  that differ from one religion to the next and stay the same within one, and altars shaped by
  each religion's beliefs. A visitor learns a culture's look and knows it again elsewhere.
- **Make up the event, then explain it.** Caves of Qud doesn't simulate history. It generates
  events for its rulers and then writes the accounts that justify them, which is far cheaper
  and reads as well. Its historic sites are then held by groups tied to those rulers.
- **Carvings that record events.** Dwarf Fortress engravings of good quality show things that
  happened in that world or that fortress, so a wall is a record and not a pattern.
- **The visitor builds the story.** The GDC 2010 talk "What Happened Here?" treats
  environmental storytelling as a space whose properties can be read as a whole, with the
  player doing the reading, and tells designers to think about how the parts connect.
- **Repetition spoils it.** Bethesda's talk on Skyrim's kits names art fatigue: a level built
  of repeated parts shows its grid. Clutter and one-off inserts hide it.
- **Later builders reuse and overwrite.** In real buildings, stone from an older building is
  set into a newer one (the Arch of Constantine's reliefs), sometimes for use and sometimes to
  make a point, and later owners cut their own signs into earlier stones.

### What we take from it: PROPOSED

Spend pictures on what lets a visitor read a place: who built it, who came after, and what
happened where. Keep the base materials of one zone few, and put the variety in marks laid
over them. Make up a short history first and let each event pick a place and a mark; don't
simulate. Give carvings a meaning so the same sign can come back, and be defaced. The proposal
is [`docs/research/builders_and_history.md`](research/builders_and_history.md); nothing is
built from it.

### Sources

- Ultima Ratio Regum: <https://en.wikipedia.org/wiki/Ultima_Ratio_Regum_(video_game)> and the
  0.7 release notes, <https://www.moddb.com/news/ultima-ratio-regum-07-released>.
- Grinblat and Bucklew, "Subverting Historical Cause & Effect: Generation of Mythic
  Biographies in Caves of Qud" (2017): <https://pcgworkshop.com/archive/grinblat2017subverting.pdf>;
  the GDC talk, <https://gdcvault.com/play/1025379/Procedurally-Generating-History-in-Caves>.
- Dwarf Fortress wiki, "Engraving": <https://www.dwarffortresswiki.org/index.php/DF2014:Engraving>.
  The wiki is kept by players; the rule for which events are shown is not written down there.
- Smith and Worch, "What Happened Here? Environmental Storytelling" (GDC 2010):
  <https://www.gdcvault.com/play/1012647>; a summary,
  <https://niemanstoryboard.org/2011/01/14/harvey-smith-on-environmental-storytelling-and-embedding-narrative/>.
- Burgess and Purkeypile, "Modular Level Design for Skyrim" (GDC 2013):
  <https://gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design>; on art fatigue,
  <https://80.lv/articles/building-huge-open-worlds-modularity-kits-art-fatigue>.
- Spolia: <https://en.wikipedia.org/wiki/Spolia>.

These were read as search summaries on Dec 22, 2026; the talks' slides and the paper's full
text were not opened.

---

## Painting textures with an image model: steering against assembling (Dec 2026)

**The question.** A tool outside this project is to paint a pack from a theme's brief
([`docs/BRIEF_FORMAT.md`](BRIEF_FORMAT.md)). Can an image model paint a laid wall whose stones
stay where the mesh expects them?

**The set-up.** ComfyUI 0.49.3 on an 8 GB card, SDXL base 1.0, its built-in seamless tiling
set from the slot's `repeats`. Each picture starts from the generator's own picture of the
material (the layout), is repainted at 1024 px and scaled down to the 256 px tile. The temple
wall was the test: 10 courses of 25.6 px, stones 51.2 px long, a 4 px joint. "Joints kept" is
the overlap of the strongest fifth of edges in the result and in the picture it started from.

### Steering: the model repaints the layout

| Strength (denoise) | Joints kept, 3 pictures | What it looks like |
|---|---|---|
| 0.55 | 35%, 45%, 37% | a rich finish; two of three merge stones into long slabs |
| 0.42 | 60%, 60%, 62% | every picture keeps the bond; a modest finish |
| 0.32 | 70%, 70%, 71% | the bond kept; little more than the layout recoloured |

Every picture tiled (the edge differed from its far edge no more than neighbouring pixels do)
and landed within 2 levels of the brief's average colour, and the ones tried passed the
brief's own check. Strength trades the bond against the finish, and at a low strength the
model copies the layout's own faults.

### Assembling: single stones painted, then laid

24 stones were painted one at a time and laid in running bond with a drawn joint, then given a
light pass over the whole tile.

- Asked for "one stone block" at strength 0.72, the model painted interface panels, gems and
  piles of rock. A weaker repaint (0.5) of a plain lit block gave usable faces; about a third
  still had odd marks.
- A tile holds 50 stones, so one odd face shows as a pattern. The 10 busiest of the 24 had to
  be dropped.
- A stone is 47 by 22 px in the tile. Almost none of a painted face's detail is left.
- The light pass kept 78% of the joints at 0.2 and 69% at 0.3, but added no shared weathering.
- The bond was exact, and the tile passed the brief's check. It looked less like one wall than
  the steered picture at 0.42.

### Verdict

- **Small stones: steer** from the generator's layout at about 0.42. A fault in the pattern is
  fixed in the generator's layout, since the model copies it.
- **Large pieces** (flagstones, big dressed stone, door frame stones) may still be worth
  assembling: a face has the pixels to carry a painting. Not tried.
- **A set of stones needs a check of each face,** not only of the tile.
- **No stone-set slot is added** to [`styles/texture_sheet.json`](../styles/texture_sheet.json)
  on this evidence.
- **Not tried:** a ControlNet fed the joints as lines, which should keep the bond at a higher
  strength; any slot but the temple wall; a look in 3D.

**Two gaps in the brief** showed up: it has no plain picture of each material at tile size
(its templates are marked-up sheets), and a tool has to take the theme's words from
`brief.json` and join them to each slot itself. The scripts and pictures were kept in an
ignored `output/` folder on the lead's machine and are not in the repository.

**Timber and metal (Dec 22, 2026).** Three of the generator's own layouts went through the
same workflow, two seeds at each of two strengths. "Lines kept" is the share of the layout's
strongest edges still there (a new measure; the brick wall scores 0.75 to 0.78 at 0.42 on it,
and 0.59 to 0.68 at 0.55).

| Layout | Lines kept at 0.42 | At 0.55 | What it looked like |
|---|---|---|---|
| plank floor (`craft_deck`) | 0.79, 0.84 | 0.72, 0.74 | boards and board ends held at 0.42; at 0.55 one seed added iron straps nobody asked for, the other lost its board ends |
| riveted iron (`craft_iron_rust`) | 0.79, 0.81 | 0.65, 0.68 | plates and rivet rows held at 0.42, reading as painted metal; at 0.55 rust speckle drowned the rivets |
| timber wall (`craft_beam`) | 0.38, 0.38 | 0.25, 0.26 | the layout is wavy grain with no boards or beams in it; at 0.55 the grain turned to swirls with no direction |

- **Structure in the layout is what holds.** Planks and plates, which have lines, held better
  than brick. The timber wall, which has none, was not held at all: words alone ("grain running
  left to right") did not keep the grain's direction.
- **So a timber wall needs boards or beams drawn in its layout first.** That is a change to the
  generator's recipe, not to the prompt.
- **0.42 is the working strength for all three,** as for brick.
- **Not tried:** more than two seeds; any judging beyond the lead's eye; a look in 3D.

