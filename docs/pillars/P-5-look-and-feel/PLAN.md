# P-5 EverQuest look and feel — plan

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

## Goal

A generated zone is indistinguishable from a hand-crafted Classic–PoP zone: scale, triangle
size, palette, textures, wall shapes, stairs, water and the stuff in rooms all measured from
real zones, with conformance measured rather than claimed.

## Scope

- Measurement of stock zones ([`analyzer/`](../../../analyzer), `styles/*.json`, the `scripts/*_survey.py` scripts).
- Textures ([`generators/textures/`](../../../generators/textures)) and the textured preview.
- Wall styles ([`generators/wall_styles.py`](../../../generators/wall_styles.py), [`rules/walls/`](../../../rules/walls)), winding tunnels, cave clumps.
- Decor: Props from asset packs ([`packs/`](../../../packs), [`generators/decor/`](../../../generators/decor), [`rules/decor/`](../../../rules/decor)).
- The wilderness landscape and trees ([`generators/wilderness/`](../../../generators/wilderness), [`generators/vegetation/`](../../../generators/vegetation)).
- The `cave` Purpose and its dressing.

## Non-goals

- Layout composition, pacing, Districts, Sites placement (P-7).
- Bespoke trained mesh models ([ROADMAP "NOT doing"](../P-9-engineering/history/ROADMAP-2026-11-28.md#deliberately-not-doing-and-why)).
- Later-era (`.eqg`-only) art as the default look: Classic–PoP is the default.

## Requirements

| ID | Requirement | Parent | Status now |
|---|---|---|---|
| <a id="p-5-req-1"></a>P-5-Req-1 | Zones match their era, and conformance against real zones of the same type is measured | [ZG-Req-15](../../umbrella/requirements.md#requirement-15-era-fidelity-and-measured-conformance) | Half built: style profiles drive scale, and textures are graded toward each theme's measured texture statistics ([step 4](slices/S-4-interesting-textures/tasks.md)). The per-zone conformance report (`ConformanceReport` in a planned `analyzer/conformance.py`, [Property 38](../../umbrella/design.md#property-38-conformance-is-measured-and-in-range)) was never built ([P-5-2](OPEN.md#p-5-2)) |
| <a id="p-5-req-2"></a>P-5-Req-2 | Procedural normal maps for every material | [ZG-Req-16](../../umbrella/requirements.md#requirement-16-procedural-normal-maps) | Not built: deferred at [step 4](slices/S-4-interesting-textures/tasks.md), because Classic–PoP zones have none and the user chose the classic look ([P-5-1](OPEN.md#p-5-1)) |
| <a id="p-5-req-3"></a>P-5-Req-3 | A textured preview in the browser | [ZG-Req-17](../../umbrella/requirements.md#requirement-17-textured-preview) | The diffuse half is built ([step 3](slices/S-3-placeholder-textures/tasks.md)); the normal-map half waits on [P-5-Req-2](#p-5-req-2) |
| <a id="p-5-req-4"></a>P-5-Req-4 | The `cave` Purpose of a dungeon | [ZG-Req-33](../../umbrella/requirements.md#requirement-33-the-cave-purpose) | Built ([step 21](slices/S-21-cave/tasks.md)). But the parent's text was never written into the umbrella requirements; it is cited by number only ([P-9-14](../P-9-engineering/OPEN.md#p-9-14)) |

[P-2-Req-4](../P-2-traversable/PLAN.md#p-2-req-4) (a natural geometry style, filed under P-2) is served here, by the `rough` wall style
([step 8](slices/S-8-room-walls/tasks.md)).

## Traceability

Which slices served each requirement. (Kept by hand; generating it from the slices is [P-9-20](../P-9-engineering/OPEN.md#p-9-20).)

| Requirement | Served by |
|---|---|
| [P-5-Req-1](#p-5-req-1) | pre-spec Phase 0 (profiles), [step 4](slices/S-4-interesting-textures/tasks.md) (texture profiles), steps [7](../P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) and [27](../P-7-engaging/slices/S-27-random-placement/tasks.md) (stock scale and room-size spread), [step 11](slices/S-11-room-decor/tasks.md) (stock decor), steps [483](slices/S-483-accepted-packs/tasks.md) and [501](slices/S-501-painted-default/tasks.md) (accepted painted pictures, by default), [487](slices/S-487-ossuary-walls/tasks.md) (an ossuary's walls) and [503](slices/S-503-picked-liquids/tasks.md) (lava, dark water and slime), [426](slices/S-426-dais-halls/tasks.md) and [427](slices/S-427-sunken-aisle/tasks.md) (dais rooms), [488](slices/S-488-rough-walls/tasks.md) (a mine's galleries), [493](slices/S-493-roofs-match-walls/tasks.md), [496](slices/S-496-theme-materials/tasks.md), [497](slices/S-497-picked-shapes/tasks.md), [500](slices/S-500-misfits/tasks.md), [502](slices/S-502-doorways-and-halls/tasks.md) and [504](slices/S-504-dungeon-light/tasks.md) (surfaces, shapes, doorways and light), [498](slices/S-498-blind-look/tasks.md) (the blind look that measures it) |
| [P-5-Req-2](#p-5-req-2) | none |
| [P-5-Req-3](#p-5-req-3) | [step 3](slices/S-3-placeholder-textures/tasks.md), [step 483](slices/S-483-accepted-packs/tasks.md) (how many of a theme's surfaces are painted) |
| [P-5-Req-4](#p-5-req-4) | [step 21](slices/S-21-cave/tasks.md), [step 22](../P-7-engaging/slices/S-22-district-looks/tasks.md) (cave Districts), [step 29](slices/S-29-cave-clumps/tasks.md) (cave clumps) |

## Slices

| Step | Spec | Status | Commits | What it did |
|---|---|---|---|---|
| Phase 0, Classic–PoP profiles (pre-spec, [ROADMAP](../P-9-engineering/history/ROADMAP-2026-11-28.md#phase-0--zone-analyzer)) | — | done | (before specs) | Style metrics from the install; profiles from Guk, Sebilis, Faydark and more |
| Textures, terrain (pre-spec, [ROADMAP](../P-9-engineering/history/ROADMAP-2026-11-28.md#textures)) | — | done | (before specs) | Procedural seamless textures, AI drop-in; eroded heightfield |
| 1 | [`zone-generator-wilderness`](slices/S-1-wilderness/tasks.md) | done 2026-10-29 | 54 | An open wilderness like the Karana plains: Design_Matrix, erosion, cliffs, water, lava, bowl |
| 2 | [`zone-generator-wilderness-trees`](slices/S-2-wilderness-trees/tasks.md) | done 2026-11-01 | 26 | Generated low-poly trees in groves |
| 3 | [`zone-generator-placeholder-textures`](slices/S-3-placeholder-textures/tasks.md) | done 2026-11-01 | 26 | Named materials, placeholder painter, textured GLB, EQ UV convention |
| 4 | [`zone-generator-interesting-textures`](slices/S-4-interesting-textures/tasks.md) | done 2026-11-01 | 25 | Measured texture profiles, recipe painters, texel density |
| 8 | [`zone-generator-room-walls`](slices/S-8-room-walls/tasks.md) | done 2026-11-07 | 31 | `built`, `hewn`, `rough` wall styles as Outlines inside each room's Box |
| 11 | [`zone-generator-room-decor`](slices/S-11-room-decor/tasks.md) | done 2026-11-12 | 92 | 4,651 stock models catalogued and tagged; recipes place them where the gate agrees |
| 15 | [`zone-generator-decor-rules`](slices/S-15-decor-rules/tasks.md) | done 2026-11-15 | 26 | Decor rules as base plus drop-in layers; the room view |
| 21 | [`zone-generator-cave`](slices/S-21-cave/tasks.md) | done 2026-11-20, acceptance skipped | 28 | The `cave` Purpose: room types, cold light, damp rock, rough walls, smaller rooms |
| 23 | [`zone-generator-winding-tunnels`](slices/S-23-winding-tunnels/tasks.md) | done 2026-11-20 | 29 | Rough corridors' plain legs wind at angles from 113 stock tunnels |
| 24 | [`zone-generator-flooded-rooms`](slices/S-24-flooded-rooms/tasks.md) | done 2026-11-21, look skipped | 4 | Water fills a flooded room to its walls at 0.6 H |
| 25 | [`zone-generator-winding-routes`](slices/S-25-winding-routes/tasks.md) | done 2026-11-21 | 24 | One winding centreline door to door |
| 26 | [`zone-generator-winding-control`](slices/S-26-winding-control/tasks.md) | done 2026-11-22 | 29 | The Winding scalar and slider; cave rooms off the lattice |
| 29 | [`zone-generator-cave-clumps`](slices/S-29-cave-clumps/tasks.md) | done 2026-11-25, look skipped | 19 | Cave rooms open into each other through throats and clump |
| 34 | [`zone-generator-decor-off`](slices/S-34-decor-off/tasks.md) | done 2026-11-28 | 6 | A generate builds no decor unless a Decor level is chosen (decor was 44% of generate time); median generate 27.3 s to 6.3 s |
| 43 | [`S-43-feature-tops`](slices/S-43-feature-tops/tasks.md) | done 2026-12-23 | 2 merges | Short pillars, plinths and boulders get a top that draws from above, still not floor ([P-5-41](OPEN.md#p-5-41)) |
| 51 | [`S-51-preview-water`](slices/S-51-preview-water/tasks.md) | done 2026-12-16 | 4 | Water looks like water in the preview ([P-5-12](OPEN.md#p-5-12)) |
| 57 | [`S-57-room-tools`](slices/S-57-room-tools/tasks.md) | done 2026-12-23 | 1 merge | Rooms staged as built; schematic stand-ins; inspector side view ([P-5-29](OPEN.md#p-5-29), [P-5-30](OPEN.md#p-5-30), [P-5-43](OPEN.md#p-5-43), [P-7-51](../P-7-engaging/OPEN.md#p-7-51), [P-9-13](../P-9-engineering/OPEN.md#p-9-13)) |
| 59 | [`S-59-room-view`](slices/S-59-room-view/tasks.md) | done 2026-12-23 | 1 merge | One room redraw with the cut check; Sites in the room list ([P-5-44](OPEN.md#p-5-44), [P-5-45](OPEN.md#p-5-45), [P-5-46](OPEN.md#p-5-46)) |
| 65 | [`S-65-reroll-speed`](slices/S-65-reroll-speed/tasks.md) | done 2026-12-01 | 2 | A quick cut check for a room view reroll ([P-5-47](OPEN.md#p-5-47)) |
| 69 | [`S-69-first-reroll`](slices/S-69-first-reroll/tasks.md) | done 2026-12-01 | 3 | Stage from a spec; warm the floor (P-5-50, P-5-51) |
| 76 | [`S-76-decor-readers`](slices/S-76-decor-readers/tasks.md) | done 2026-12-01 | 3 | decor_stage matches the build; walk-surface readers pass the spec (P-5-43, P-5-49) |
| 87 | [`S-87-spec-readers-warm`](slices/S-87-spec-readers-warm/tasks.md) | done 2026-12-01 | 3 | Generator readers take the spec; warm after the draw (P-5-52, P-5-54) |
| 92 | [`S-92-room-view-speed`](slices/S-92-room-view-speed/tasks.md) | done 2026-12-01 | 3 | Open and reroll; the map writer's spec (P-5-53, P-5-56, P-5-57) |
| 100 | [`S-100-shown-warm`](slices/S-100-shown-warm/tasks.md) | done 2026-12-08 | 5 | Warm on show; lids (P-5-41, P-5-58) |
| 106 | [`S-106-decor-data`](slices/S-106-decor-data/tasks.md) | done 2026-12-08 | 5 | Tags and scale; sky or ceiling (P-5-19, P-5-22, P-5-25) |
| 109 | [`S-109-props-kept`](slices/S-109-props-kept/tasks.md) | done 2026-12-08 | 5 | Pause the warm; move, then drop (P-5-42, P-5-59) |
| 110 | [`S-110-decor-scale`](slices/S-110-decor-scale/tasks.md) | done 2026-12-08 | 5 | Tags and catalogue; bands at stock scale (P-5-60 to P-5-63, P-5-66) |
| 112 | [`S-112-reroll-walls`](slices/S-112-reroll-walls/tasks.md) | done 2026-12-08 | 5 | Reroll first; wall Props (P-5-64, P-5-65) |
| 119 | [`S-119-stock-bands`](slices/S-119-stock-bands/tasks.md) | done 2026-12-02 | 2 | Re-derive the bands (P-5-67, P-5-68) |
| 121 | [`S-121-cut-moves`](slices/S-121-cut-moves/tasks.md) | done 2026-12-02 | 3 | Stacked and Group moves; local moves (P-5-69, P-5-70, P-5-71) |
| 145 | [`S-145-odd-room-decor`](slices/S-145-odd-room-decor/tasks.md) | done 2026-12-03 | 2 | Torch sets and altar dressing in odd rooms (P-5-76) |
| 148 | [`S-148-poi-way-in`](slices/S-148-poi-way-in/tasks.md) | done 2026-12-03 | 2 | A POI's Flank faces the way in (P-5-77) |
| 151 | [`S-151-entrance-door`](slices/S-151-entrance-door/tasks.md) | done 2026-12-03 | 2 | A POI faces the entrance-side door (P-5-78) |
| 156 | [`S-156-far-end`](slices/S-156-far-end/tasks.md) | done 2026-12-03 | 2 | A far end away from the way in (P-5-79) |
| 166 | [`S-166-real-cuts`](slices/S-166-real-cuts/tasks.md) | done 2026-12-03 | 2 | Cut moves checked on real cuts (P-5-73) |
| 167 | [`S-167-lone-cuts`](slices/S-167-lone-cuts/tasks.md) | done 2026-12-03 | 2 | A Prop that cuts floor moved, not dropped (P-5-81) |
| 219 | [`S-219-library-textures`](slices/S-219-library-textures/tasks.md) | done 2026-12-05 | 4 | Third-party textures as better placeholders |
| 224 | [`S-224-sharp-pixels`](slices/S-224-sharp-pixels/tasks.md) | done 2026-12-23 | 3 | Library pixel art stays crisp; the manifest names its PNG |
| 241 | [`S-241-library-default`](slices/S-241-library-default/tasks.md) | done 2026-12-05 | 2 | Every zone type draws from the library by default |
| 246 | [`S-246-lava-pools`](slices/S-246-lava-pools/tasks.md) | done 2026-12-08 | 5 | Lava sunk in pools or channels with a source |
| 247 | [`S-247-texture-transitions`](slices/S-247-texture-transitions/tasks.md) | done 2026-12-05 | 2 | How stock changes texture between areas, and how ours would |
| 248 | [`S-248-jittered-ground`](slices/S-248-jittered-ground/tasks.md) | done 2026-12-08 | 4 | Ground changes along wandering lines, not grid steps |
| 249 | [`S-249-door-line-seams`](slices/S-249-door-line-seams/tasks.md) | done 2026-12-05 | 2 | Floor and wall texture changes on the door line |
| 251 | [`S-251-glowing-lava`](slices/S-251-glowing-lava/tasks.md) | done 2026-12-05 | 2 | Lava glows in the preview |
| 252 | [`S-252-floor-joins`](slices/S-252-floor-joins/tasks.md) | done 2026-12-05 | 3 | Floors meet without coplanar overlaps |
| 254 | [`S-254-region-edges`](slices/S-254-region-edges/tasks.md) | done 2026-12-05 | 2 | Wilderness region edges wander |
| 256 | [`S-256-door-joins`](slices/S-256-door-joins/tasks.md) | done 2026-12-05 | 3 | Corridor walls and slopes begin at the wall plane |
| 257 | [`S-257-grass-pictures`](slices/S-257-grass-pictures/tasks.md) | done 2026-12-05 | 2 | Dry grass gets its own look |
| 258 | [`S-258-local-redraw`](slices/S-258-local-redraw/tasks.md) | done 2026-12-05 | 2 | A local terrain edit stays local |
| 261 | [`S-261-sites-by-place`](slices/S-261-sites-by-place/tasks.md) | done 2026-12-05 | 2 | A local terrain edit moves only nearby Sites |
| 262 | [`S-262-scarp-edges`](slices/S-262-scarp-edges/tasks.md) | done 2026-12-05 | 2 | Scarp cliffs wander off the grid |
| 263 | [`S-263-door-cuts`](slices/S-263-door-cuts/tasks.md) | done 2026-12-05 | 2 | Doors cut where their corridor crosses |
| 266 | [`S-266-scarp-notches`](slices/S-266-scarp-notches/tasks.md) | done 2026-12-05 | 2 | Scarp backs meet the hill without notches |
| 267 | [`S-267-points-by-place`](slices/S-267-points-by-place/tasks.md) | done 2026-12-05 | 2 | World points drawn by place |
| 268 | [`S-268-ground-blend`](slices/S-268-ground-blend/tasks.md) | done 2026-12-23 | 1 merge | Wilderness ground fades between textures |
| 269 | [`S-269-scarp-ends`](slices/S-269-scarp-ends/tasks.md) | done 2026-12-05 | 2 | Scarp ends step down without a sheer drop |
| 271 | [`S-271-host-blend`](slices/S-271-host-blend/tasks.md) | done 2026-12-05 | 2 | Outdoor dungeon hosts blend their ground |
| 272 | [`S-272-blend-edges`](slices/S-272-blend-edges/tasks.md) | done 2026-12-05 | 3 | Blends listed by mode, hard at walls |
| 274 | [`S-274-path-blends`](slices/S-274-path-blends/tasks.md) | done 2026-12-05 | 2 | Paths and District edges fade into ground |
| 275 | [`S-275-notch-copies`](slices/S-275-notch-copies/tasks.md) | done 2026-12-05 | 2 | No unused blend vertices at the Mouth |
| 277 | [`S-277-blend-readout`](slices/S-277-blend-readout/tasks.md) | done 2026-12-05 | 2 | The readout names a blend's textures |
| 278 | [`S-278-material-kinds`](slices/S-278-material-kinds/tasks.md) | done 2026-12-06 | 3 | Blends join natural to natural only |
| 280 | [`S-280-wall-seams`](slices/S-280-wall-seams/tasks.md) | done 2026-12-06 | 2 | Wall texture seams measured at doors |
| 281 | [`S-281-covered-floors`](slices/S-281-covered-floors/tasks.md) | done 2026-12-23 | 1 merge | Dirt and rubble over built floors where caused |
| 283 | [`S-283-wild-vertices`](slices/S-283-wild-vertices/tasks.md) | done 2026-12-06 | 2 | No unused vertices in wilderness TERs |
| 284 | [`S-284-cover-causes`](slices/S-284-cover-causes/tasks.md) | done 2026-12-06 | 4 | Collapse patches, two-row bands, a seam check |
| 285 | [`S-285-covered-modes`](slices/S-285-covered-modes/tasks.md) | done 2026-12-06 | 2 | Covered floors in recipe mode and the manifest |
| 286 | [`S-286-mixed-seams`](slices/S-286-mixed-seams/tasks.md) | done 2026-12-06 | 2 | Wall seams over mixed-style plans |
| 288 | [`S-288-band-depth`](slices/S-288-band-depth/tasks.md) | done 2026-12-06 | 2 | Covered bands near stock depth |
| 289 | [`S-289-earth-recipe`](slices/S-289-earth-recipe/tasks.md) | done 2026-12-06 | 2 | Packed earth in recipe mode |
| 290 | [`S-290-district-seams`](slices/S-290-district-seams/tasks.md) | done 2026-12-06 | 2 | District wall seams on their doors |
| 291 | [`S-291-seam-gate`](slices/S-291-seam-gate/tasks.md) | done 2026-12-06 | 2 | Floor seam check in the analyzer |
| 292 | [`S-292-room-floor-grid`](slices/S-292-room-floor-grid/tasks.md) | done 2026-12-06 | 2 | Floor tiles whole at the walls |
| 294 | [`S-294-sweep-floor-seams`](slices/S-294-sweep-floor-seams/tasks.md) | done 2026-12-06 | 2 | Sweeps report floor seams |
| 296 | [`S-296-corridor-floor-grid`](slices/S-296-corridor-floor-grid/tasks.md) | done 2026-12-06 | 2 | Corridor tiles run on from the room |
| 297 | [`S-297-outdoor-seams`](slices/S-297-outdoor-seams/tasks.md) | done 2026-12-06 | 2 | Outdoor dungeons report floor seams |
| 298 | [`S-298-seam-report-cost`](slices/S-298-seam-report-cost/tasks.md) | done 2026-12-06 | 2 | Seam report reuses the mesh |
| 300 | [`S-300-fast-seam-check`](slices/S-300-fast-seam-check/tasks.md) | done 2026-12-06 | 2 | Seam check in numpy |
| 301 | [`S-301-door-sill`](slices/S-301-door-sill/tasks.md) | done 2026-12-06 | 2 | A sill where the tile grid changes |
| 311 | [`S-311-whole-tile-rooms`](slices/S-311-whole-tile-rooms/tasks.md) | done 2026-12-07 | 2 | Built rooms in whole tiles (P-5-157) |
| 314 | [`S-314-breach-entry`](slices/S-314-breach-entry/tasks.md) | done 2026-12-08 | 5 | A breach dug by its intruder, floor changing at the entry (281.1) |
| 315 | [`S-315-race-texture-scale`](slices/S-315-race-texture-scale/tasks.md) | done 2026-12-07 | 2 | Textures sized for a giant's builders (281.1) |
| 316 | [`S-316-covered-halls`](slices/S-316-covered-halls/tasks.md) | done 2026-12-08 | 4 | A covered floor carried into corridors and stairs (281.3) |
| 317 | [`S-317-floor-variety`](slices/S-317-floor-variety/tasks.md) | done 2026-12-08 | 4 | Floor texture repeats hard to spot (281.3) |
| 319 | [`S-319-ruin-debris-fade`](slices/S-319-ruin-debris-fade/tasks.md) | done 2026-12-08 | 4 | Ruin debris heaviest at the door (281.2) |
| 321 | [`S-321-mountain-blend`](slices/S-321-mountain-blend/tasks.md) | done 2026-12-08 | 4 | Grass and dirt against mountain rock (268.1) |
| 327 | [`S-327-race-scale-build`](slices/S-327-race-scale-build/tasks.md) | done 2026-12-08 | 4 | Textures scaled to the builder race (S-315 design) |
| 331 | [`S-331-giant-bands`](slices/S-331-giant-bands/tasks.md) | done 2026-12-23 | 1 merge | Giant breach bands and ceilings (P-5-177, P-5-178) |
| 334 | [`S-334-rock-edge-fade`](slices/S-334-rock-edge-fade/tasks.md) | done 2026-12-16 | 4 | Dirt and grass fade into mountain rock (321 failed look) |
| 335 | [`S-335-water-column-shape`](slices/S-335-water-column-shape/tasks.md) | done 2026-12-23 | 1 merge | A water column looks like falling water (323 failed look) |
| 336 | [`S-336-breach-break`](slices/S-336-breach-break/tasks.md) | done 2026-12-08 | 4 | A breach hole looks broken (314 failed look) |
| 337 | [`S-337-floor-seam`](slices/S-337-floor-seam/tasks.md) | done 2026-12-08 | 4 | No seam between floors of one material (317 failed look) |
| 338 | [`S-338-covered-fades`](slices/S-338-covered-fades/tasks.md) | done 2026-12-23 | 1 merge | The temple's dirt back; debris fades from the door (316, 319 failed looks) |
| 343 | [`S-343-dirt-drifts`](slices/S-343-dirt-drifts/tasks.md) | done 2026-12-23 | 1 merge | Dirt gathers by cause through every level; a lip and a fast fall at tile edges (338 look) |
| 344 | [`S-344-column-top`](slices/S-344-column-top/tasks.md) | done 2026-12-23 | 1 merge | No square left at the water column's top (335 look) |
| 345 | [`S-345-tree-feet-banks`](slices/S-345-tree-feet-banks/tasks.md) | done 2026-12-23 | 1 merge | No square under a tree; steeper riverbanks (248 look) |
| 348 | [`S-348-hanging-props`](slices/S-348-hanging-props/tasks.md) | done 2026-12-08 | 4 | Ceiling Props hang points-down from the ceiling (110 look) |
| 349 | [`S-349-prop-facing`](slices/S-349-prop-facing/tasks.md) | done 2026-12-23 | 1 merge | Thrones face the way in, chests face the room, chairs clear the centre (106, 109 looks) |
| 350 | [`S-350-breach-throat`](slices/S-350-breach-throat/tasks.md) | done 2026-12-23 | 1 merge | A goblin breach breaks straight into a giant room's wall: no giant-tall strip (331, 217 looks) |
| 354 | [`S-354-pour-join`](slices/S-354-pour-join/tasks.md) | done 2026-12-23 | 1 merge | The stream runs into the water column as one sheet (344 look) |
| 355 | [`S-355-door-shape`](slices/S-355-door-shape/tasks.md) | done 2026-12-23 | 2 merges | A link never reshapes its room: no giant strip, no lip (350 look) |
| 356 | [`S-356-dirt-sources`](slices/S-356-dirt-sources/tasks.md) | done 2026-12-09 | 4 | Dirt heavy at its sources, a fast log fall elsewhere (343 look) |
| 357 | [`S-357-wall-spindle`](slices/S-357-wall-spindle/tasks.md) | done 2026-12-23 | 1 merge | No dark spindle stuck to a cave wall (348 look) |
| 358 | [`S-358-dry-dirt-edge`](slices/S-358-dry-dirt-edge/tasks.md) | done 2026-12-09 | 4 | Dirt fades into dry grass, no square edge (345 look) |
| 359 | [`S-359-sunk-stalagmites`](slices/S-359-sunk-stalagmites/tasks.md) | done 2026-12-23 | 1 merge | Stalagmites sunk as stock sinks them; columns back |
| 360 | [`S-360-breach-dirt`](slices/S-360-breach-dirt/tasks.md) | done 2026-12-09 | 4 | A breach, crack or collapse is a dirt source |
| 365 | [`S-365-seat-spots`](slices/S-365-seat-spots/tasks.md) | done 2026-12-23 | 1 merge | No seat under a light; thrones on their dais; braziers within stock (349 look) |
| 366 | [`S-366-hanging-stalactites`](slices/S-366-hanging-stalactites/tasks.md) | done 2026-12-23 | 1 merge | Stalactites hang from the roof, under 75% of the room; fewer rocks at normal decor (357, 359 looks) |
| 367 | [`S-367-green-dirt-corner`](slices/S-367-green-dirt-corner/tasks.md) | done 2026-12-09 | 4 | Dirt fades into green grass at every corner (358 look) |
| 368 | [`S-368-seep-arc`](slices/S-368-seep-arc/tasks.md) | done 2026-12-09 | 4 | The seep arcs from its lip into the column; low poly (354 look) |
| 374 | [`S-374-natural-mouth`](slices/S-374-natural-mouth/tasks.md) | done 2026-12-16 | 4 | An outdoor dungeon's cave mouth looks natural (72 look) |
| 377 | [`S-377-light-balance`](slices/S-377-light-balance/tasks.md) | done 2026-12-10 | 4 | Room lights cut to stock's share, corridors given stock's Props (349.3) |
| 380 | [`S-380-typed-room-swap`](slices/S-380-typed-room-swap/tasks.md) | done 2026-12-10 | 4 | Typed rooms get theme Props where lights were cut (P-5-243) |
| 381 | [`S-381-typed-room-sets`](slices/S-381-typed-room-sets/tasks.md) | done 2026-12-23 | 1 merge | A typed room's defining set always stands (P-5-251, P-5-252) |
| 382 | [`S-382-low-roof-decor`](slices/S-382-low-roof-decor/tasks.md) | done 2026-12-10 | 4 | Floor Props fit under low roofs; the boss keeps a backdrop (P-5-249, P-5-250) |
| 383 | [`S-383-grid-notches`](slices/S-383-grid-notches/tasks.md) | done 2026-12-10 | 4 | Grid rooms keep their notches by doors (P-5-246) |
| 384 | [`S-384-set-tidy`](slices/S-384-set-tidy/tasks.md) | done 2026-12-23 | 1 merge | Seat spacing in room tools, expected counts, one forge, blocked far ends (P-5-248, 255-257) |
| 385 | [`S-385-blob-notches`](slices/S-385-blob-notches/tasks.md) | done 2026-12-10 | 4 | Voronoi rooms keep their shape by doors (P-5-259) |
| 386 | [`S-386-door-lips`](slices/S-386-door-lips/tasks.md) | done 2026-12-23 | 1 merge | No lip beside a door: the wall leaves the door straight (P-5-261) |
| 387 | [`S-387-hewn-door-cuts`](slices/S-387-hewn-door-cuts/tasks.md) | done 2026-12-23 | 1 merge | Hewn corners cut clear of doors at 45 degrees (P-5-262) |
| 388 | [`S-388-door-wander`](slices/S-388-door-wander/tasks.md) | done 2026-12-15 | 4 | Rough walls wander again soon after a door; lava corner seam (P-5-264) |
| 392 | [`S-392-dug-mouths`](slices/S-392-dug-mouths/tasks.md) | done 2026-12-15 | 4 | A passage's mouth reads dug out of its wall; no gap (P-5-272) |
| 394 | [`S-394-race-homes`](slices/S-394-race-homes/tasks.md) | done 2026-12-10 | 3 | Survey how stock race homes shape their rooms; propose a race build profile (P-5-274, design) |
| 395 | [`S-395-race-baselines`](slices/S-395-race-baselines/tasks.md) | done 2026-12-10 | 2 | Race profile values from named baselines (Thurgadin, Najena, Permafrost, Sol B); P-5-274 |
| 396 | [`S-396-shape-contract`](slices/S-396-shape-contract/tasks.md) | done 2026-12-10 | 2 | One contract and a property test for every room Outline (stage A of P-5-274's shapes) |
| 397 | [`S-397-race-height-finish`](slices/S-397-race-height-finish/tasks.md) | done 2026-12-23 | 1 merge | Each race's room height and finish from its measured profile (P-5-274 fields 1 and 5; P-5-276) |
| 398 | [`S-398-shape-templates`](slices/S-398-shape-templates/tasks.md) | done 2026-12-10 | 2 | Room shapes as data templates; today's five drawn from them (stage B of P-5-274's shapes) |
| 399 | [`S-399-contract-fixes`](slices/S-399-contract-fixes/tasks.md) | done 2026-12-23 | 2 merges | Today's shapes hold the contract's lip, narrow, fill and sliver rules (P-5-283 to P-5-285, P-5-288) |
| 400 | [`S-400-template-parts`](slices/S-400-template-parts/tasks.md) | done 2026-12-10 | 2 | Hewn rooms take a template's parts; the topology shape list comes from the rules (P-5-289, P-5-290) |
| 401 | [`S-401-size-mix-doors`](slices/S-401-size-mix-doors/tasks.md) | done 2026-12-23 | 1 merge | Each race's size mix and door places from its profile (P-5-274 fields 2 and 7) |
| 402 | [`S-402-new-shapes`](slices/S-402-new-shapes/tasks.md) | done 2026-12-23 | 1 merge | Dog bone, T and clover as data, weighted by room kind (P-5-274 stage D) |
| 404 | [`S-404-hewn-raised-floor`](slices/S-404-hewn-raised-floor/tasks.md) | done 2026-12-23 | 5 | Hewn rooms raise floor in stock's share of rooms (P-5-307) |
| 406 | [`S-406-door-width-ceiling`](slices/S-406-door-width-ceiling/tasks.md) | done 2026-12-23 | 2 merges | Each race's doorway width and roof profile (P-5-274 fields 6 and 9) |
| 407 | [`S-407-dais-size`](slices/S-407-dais-size/tasks.md) | done 2026-12-23 | 1 merge | Daises keep a quarter of their room against the room's own wall (P-5-308) |
| 408 | [`S-408-great-hall-first`](slices/S-408-great-hall-first/tasks.md) | stopped: measured, no change (P-5-318) | — | The great hall placed first; lizardman and giant mixes back (P-5-302, P-5-300) |
| 409 | [`S-409-varied-roofs`](slices/S-409-varied-roofs/tasks.md) | done 2026-12-23 | 1 merge | Varied ceilings in Box rooms and low rooms (P-5-311) |
| 410 | [`S-410-low-room-daises`](slices/S-410-low-room-daises/tasks.md) | done 2026-12-16 | 4 | A low room's wall dais judged by its own head room (P-5-313) |
| 411 | [`S-411-hub-hall`](slices/S-411-hub-hall/tasks.md) | done 2026-12-23 | 1 merge | The topology grows a raced zone's great hall as a hub (P-5-318, P-5-302) |
| 412 | [`S-412-tile-rounding`](slices/S-412-tile-rounding/tasks.md) | done 2026-12-23 | 1 merge | Whole-tile rounding serves each race's size mix (P-5-301, P-5-300) |
| 413 | [`S-413-hub-corridors`](slices/S-413-hub-corridors/tasks.md) | done 2026-12-23 | 2 merges | Corridor clashes round a hub hall rerouted, not dropped (P-5-325) |
| 414 | [`S-414-pair-moves`](slices/S-414-pair-moves/tasks.md) | done 2026-12-16 | 4 | Clashing corridor pairs moved together, raced and unraced (P-5-326, P-5-327) |
| 415 | [`S-415-hub-links`](slices/S-415-hub-links/tasks.md) | done 2026-12-11 | 4 | Every raced great hall a hub with 3+ links, the biggest room (P-5-324) |
| 416 | [`S-416-unraced-clashes`](slices/S-416-unraced-clashes/tasks.md) | done 2026-12-11 | 4 | Unraced zones take the clash moves; facing rooms keep straight corridors (P-5-333) |
| 418 | [`S-418-no-block-roofs`](slices/S-418-no-block-roofs/tasks.md) | done 2026-12-11 | 4 | Step 409's block roofs removed: they read as thin walls (P-5-337, P-5-341) |
| 419 | [`S-419-painted-lava`](slices/S-419-painted-lava/tasks.md) | done 2026-12-25 | 3 | Lava painted in the pack's liquid style, playing a loop (P-5-85) |
| 421 | [`S-421-painted-liquids`](slices/S-421-painted-liquids/requirements.md) | done 2026-12-25 | 2 | Every open liquid painted as a loop with a pool and a falling form; a zone draws the one its type and theme call for |
| 422 | [`S-422-conflict-drops`](slices/S-422-conflict-drops/tasks.md) | done 2026-12-23 | 1 merge | The largest remaining cause of links dropped to conflicts fixed (P-5-334, 342 to 344) |
| 424 | [`S-424-liquid-test-zone`](slices/S-424-liquid-test-zone/tasks.md) | queued | — | Every liquid a rule entry; one test zone showing every liquid |
| 426 | [`S-426-dais-halls`](slices/S-426-dais-halls/tasks.md) | done 2026-12-31 | — | A dais room is large and tall; a stage dais wall to wall (P-5-338, P-5-339) |
| 427 | [`S-427-sunken-aisle`](slices/S-427-sunken-aisle/tasks.md) | done 2026-12-31 | — | A sunken middle walkway between raised sides; dais rooms get their dais (P-5-340, P-5-352) |
| 428 | [`S-428-doorway-frames`](slices/S-428-doorway-frames/tasks.md) | done 2026-12-16 | 5 | No frame without a door; a door's frame in a doorway material (P-5-336) |
| 429 | [`S-429-roof-variety`](slices/S-429-roof-variety/tasks.md) | done 2026-12-16 | 4 | Froglok and sarnak roofs fall like stock, smooth, no blocks (P-5-348) |
| 430 | [`S-430-junctions`](slices/S-430-junctions/tasks.md) | done 2026-12-16 | 4 | A crossing link builds as a junction, not a drop (P-5-349) |
| 431 | [`S-431-material-test-zone`](slices/S-431-material-test-zone/tasks.md) | done 2026-12-23 | 5 | One zone showing every wall, floor, ceiling and doorway material, for looks (the user, 2026-12-12) |
| 433 | [`S-433-shapes-that-read`](slices/S-433-shapes-that-read/tasks.md) | done 2026-12-16 | 4 | Clovers with distinct leaves, dog bones with a narrow middle, Ts that read (P-5-370 to 372) |
| 435 | [`S-435-wall-strip`](slices/S-435-wall-strip/tasks.md) | done 2026-12-16 | 4 | No wall strip at another texture scale (P-5-376) |
| 436 | [`S-436-pillar-height-one-wall`](slices/S-436-pillar-height-one-wall/tasks.md) | done 2026-12-23 | 16 | Pillared rooms taller; one dungeon's walls match (P-5-373, P-5-374) |
| 482 | [`S-482-tomb-roof-slabs`](slices/S-482-tomb-roof-slabs/tasks.md) | done 2026-12-24 | 2 merges | A tomb's ceiling is long roof slabs in a running bond, a step darker than its walls; the vault painter reads its block size from the recipe |
| 483 | [`S-483-accepted-packs`](slices/S-483-accepted-packs/tasks.md) | done 2026-12-26 | 5 merges | Accepted art packs are shown on the site through a link setting (`pack=`), with a test that fails when a theme changed under an accepted picture and a page counting each theme's painted materials; no default build changes |
| 487 | [`S-487-ossuary-walls`](slices/S-487-ossuary-walls/tasks.md) | done 2026-12-26 | 5 merges | An ossuary's bone walls are redrawn from real ones (a whole skull, bone ends packed tight), its shelves have three tiers and one upright, and its cornice is a stone course with a rope and carved skulls |
| 488 | [`S-488-rough-walls`](slices/S-488-rough-walls/tasks.md) | done 2026-12-31 | — | Natural walls (cave, hewn rock, earth, ice, mines) break into a few facets that lean in, never out; a mine's galleries get shorter sections and cut bends, which answers look 459.3; built walls stay flat |
| 493 | [`S-493-roofs-match-walls`](slices/S-493-roofs-match-walls/tasks.md) | done 2026-12-31 | — | A room cut from rock has a roof of the same rock, and a rock floor where its style asks for one, in every theme; paving, tiles and vaults lie flat, a laid roof is set out from its walls, and a rock roof's picture keeps its size where the roof slopes |
| 494 | [`S-494-stone-edges`](slices/S-494-stone-edges/tasks.md) | done 2027-01-01 | — | Every doorway in a laid wall has its frame, its floor is the passage's own, pits and pools have sides in the wall's stone, a carved panel shows its whole carving, and rock runs on round a pillar |
| 496 | [`S-496-theme-materials`](slices/S-496-theme-materials/tasks.md) | done 2026-12-31 | — | The mine, the warren, the war city and the corrupted sanctum get their own walls, floors and roofs, each picked by the owner from five |
| 497 | [`S-497-picked-shapes`](slices/S-497-picked-shapes/tasks.md) | done 2026-12-31 | — | Boulders look like rocks, blocks and platforms like a mason's work and rails like rails, each picked by the owner from five; a course of cut stone shows the edge of every drop, steps have fronts that fit them, and the solid wall of skulls, which every corner cut through, is gone |
| 498 | [`S-498-blind-look`](slices/S-498-blind-look/tasks.md) | done 2026-12-31 | — | The blind look is one command, one page of instructions and a score: our dungeons and real ones judged together, unmarked, with planted faults that test the judges, and a count of the known faults |
| 500 | [`S-500-misfits`](slices/S-500-misfits/tasks.md) | done 2026-12-31 | — | What doesn't fit goes: painted earth over paving, a door's frame at the wrong end, a lone peak in a rock floor or roof, colours that don't belong together in three themes, blue joints, a rock picture that shows where it repeats, raw caves on polished marble, and fallen rock papered with brick |
| 501 | [`S-501-painted-default`](slices/S-501-painted-default/tasks.md) | done 2026-12-26 | 1 merge | A dungeon built with no setting draws the painted pictures the owner accepted, and our own where nobody has painted one; the stock library is left to cities and wilderness |
| 502 | [`S-502-doorways-and-halls`](slices/S-502-doorways-and-halls/tasks.md) | done 2026-12-31 | — | A doorway cut in rock reads as a dug opening: the passage behind it is darker, and its top corners are cut in a shape the owner picks from five; no large hall stands as one bare box, and nothing stands right before a door |
| 503 | [`S-503-picked-liquids`](slices/S-503-picked-liquids/tasks.md) | done 2026-12-26 | 2 merges | Lava, dark water and green slime are the three the owner picked, moving, at the size they were picked; a pack can name one liquid without changing the others |
| 504 | [`S-504-dungeon-light`](slices/S-504-dungeon-light/tasks.md) | done 2026-12-31 | — | A room's lamp has half the colour it had, as the owner picked, so more of the stone's own shows; the exported file lights a room as the page does; and a level opens without markers in the air |
| 505 | [`S-505-rock-rooms`](slices/S-505-rock-rooms/tasks.md) | done 2026-12-29 | 6 merges | A room of bare rock reads as a cave: it is never shaped as a mason's room, its tunnels open as the cave going on, and pits, steps and fallen rock look worn, in shapes the owner picks |
| 506 | [`S-506-third-look`](slices/S-506-third-look/tasks.md) | done 2026-12-30 | 2 merges | The faults the third blind look proved are mended: no large room stands bare, tunnel mouths have level heads, and no straw lies on an upright face |
| 507 | [`S-507-fourth-look`](slices/S-507-fourth-look/tasks.md) | done 2026-12-30 | 2 merges | The faults the fourth blind look proved are mended: no block stands in raw rock, no large rock room is left bare, and a tunnel's mouth is in line with it and no taller than it needs |
| 508 | [`S-508-fifth-look`](slices/S-508-fifth-look/tasks.md) | done 2026-12-31 | 4 merges | The faults the fifth blind look proved are mended: rock pictures large enough for a big wall, whole round a pillar, no gravel on a step front; the look has planted faults however few themes it judges |
| 509 | [`S-509-furnished-warren`](slices/S-509-furnished-warren/tasks.md) | in flight | — | One theme with its own decorations, seen with their pictures on the page: the warren |

Also served by: [step 9](../P-7-engaging/slices/S-9-room-layouts/tasks.md) (Features in each wall style's form; P-7), [step 22](../P-7-engaging/slices/S-22-district-looks/tasks.md) (District looks; P-7).

This is the largest pillar by commits. Steps [21](slices/S-21-cave/tasks.md)–[29](slices/S-29-cave-clumps/tasks.md) were mostly cave look; normal maps and the
conformance report, the two requirements that measure the look, were never picked up.
