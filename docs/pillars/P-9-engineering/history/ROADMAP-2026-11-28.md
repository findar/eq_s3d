# Roadmap & Open Items

The authoritative list of what's done, what's next, and known gaps. The README
carries the narrative "what it does / how it works"; this file is the tracker.
Keep it in sync when work lands (check items off, move them, note the commit).

Last updated: wilderness (step 1) waves 1–4 merged, and the wilderness spec
moved to card format. The ordered plan is the content sequence under "Pick up
here" below. The umbrella spec's M0–M6 Delivery plan is superseded.

---

## ▶ Pick up here (next session)

**M0 — hygiene + PBT harness is DONE** (merge `b0d412f`, 98 branch commits
since `99d346a`; human pass complete). It added a Hypothesis property suite,
deleted the broken cave pipeline and the `cave` theme, removed the legacy Flask
viewer, bound the server to loopback with explicit CORS, and fixed the
elevation grade-cap bug the properties found. The human pass also turned up an
unsound traversability gate (fixed), and added room-id labels and a stale-code
banner to the viewer. Suite: 249 passed at the branch tip.

**Planning moved to Kiro specs.** The umbrella spec `docs/umbrella/`
(requirements + design) describes the target system, and its Delivery plan
orders the work as milestones M0–M6. Each milestone gets its own spec,
`.kiro/specs/zone-generator-mN-<name>/`, which owns its `tasks.md`. The `docs/pillars/P-9-engineering/history/tasks/`
board is now history; new work doesn't go there. "Next" below is kept for its
detail, but the Delivery plan is the ordering.

**M1 wave 1 — large-zone connectivity is DONE** (merge `c63f056` into master).
The walk surface is faster (union-find, equivalence-proven), all corridors route
through one function, the validator now checks corridor floor-continuity and
corridor-corridor conflicts, and flat + elevation connectivity is proven through
30 rooms with both human 3D passes signed off. One-time M1 seed break recorded
(Decision 13): 765 of 1200 flat builds moved; pre-M1 pinned seeds are not
expected to reproduce. Budget flag carried to wave 3: the suite is ~+140 s over
the +120 s ceiling and the only effective lever (wilderness budgets) lands in
wave 3. A parked backlog note (intersecting corridors on the elevated path, seed
105770060) is in the M1 spec tasks.md — not blocking, possibly a feature.

**M1 wave 2 — zone-type rename is DONE** (merge `43e00f6` into master, 12 branch commits since `5705ce4`). `theme` -> `zone_type` and `outdoor` -> `wilderness` across plan/planner/`generators/zone_types.py`/spec/layout/builder/pipeline/sidecar/server/CLI/web. Legacy load boundaries retained (saved `theme`/`outdoor` still load and map forward); Property 12 (M1-P3) pins the round-trip; all 35 fork-point TER hashes matched, so the rename moved no geometry (Decision 13 invariant holds). Suite 259 passed; frontend builds.

**M1 wave 3 — backend registry is DONE; wilderness terrain DESCOPED** (merge `fbadf63` into master). The `GeometryBackend` registry (task 12) landed: `generators/backends.py` with `BoxBackend`/`TerrainBackend`, `ZoneBuilder` routed through `backend_for(zone_type)` with a box fallback, no cave backend. The wave-3 wilderness TERRAIN work (room-graph drape: pads + graded corridor paths, tasks 13.x) was **REJECTED and abandoned** — wilderness must be an open scenic landscape, not a room-graph in a grass skin. **Wilderness ships in M1 present-but-DISABLED** (`ENABLED_ZONE_TYPES = {dungeon, city}`). The real open-world wilderness generator is its own milestone (see below). Suite 261 passed; the suite now runs in parallel (pytest-xdist, ~2.5 min).

**M1 wave 4 — all-zone-type gate + availability is DONE** (merge `8aecc96` into master). One Enabled set (`ENABLED_ZONE_TYPES = {dungeon, city}`; wilderness DISABLED/deferred) with an availability listing; sidecar on every build; rebuilt `generate_validated` with scratch attempt dirs + the reachability+continuity+format-stub gate + atomic move-on-pass / cleanup-on-fail-and-exception; server gating (disabled-type 400 before any write, prompt-planned disabled type substituted to dungeon with a warning + `planned_zone_type` in the sidecar) and per-build versioned `/api/zones/{zone_id}/{version}/{filename}` paths with traversal guards; Properties 2 and 7. Two root bugs the property tests caught were fixed at root (empty `.attempts/` root left behind; prompt path not canonicalizing the planned zone type). Suite 271 passed. The city 3D pass (16.2) is pending human sign-off.

**M1 wave 5 — modes, `from_controls` and geometry-slice controls is DONE** (merge `17a4d1c` into master, 21 branch commits since `43df9ec`). `ZonePlan.from_controls` (control-alias normalisation + legacy elevation→verticality, funnelled into the same `validate` as `from_dict`); the controls golden test (72/72 cases equal — switching callers to the controls path moved no geometry); server mode resolution (explicit `prompt|controls` + inference) with `StrictInt`/`_require_int`/seed-range and a `RequestValidationError`→400-naming-the-field handler (every 400 before any write), `mode` in the sidecar; geometry-slice CLI options (range-checked exit-2, disabled-type rejection) routed through `from_controls`; the Web_App header (two Generate actions + seed) and Controls panel (zone-type dropdown with disabled reasons, rooms/size/verticality/locks, warnings-in-words, `#m-mode`); Property 5; the surface guards. A root bug the server tests caught was fixed (controls numeric `null` → 500, now a clean 400). Wilderness stays DISABLED. Suite 381; frontend builds. The modes/controls browser pass (18.2) is pending human sign-off.

**M1 — Controls + all-zone-type traversability + format gate is DONE** (all six waves merged; master `ebd3c8f`). Dungeon + city ship, generated by prompt or explicit controls (web + CLI); 30-room connectivity with corridor-floor continuity; a validated-build pipeline that rejects unreachable zones and leaves nothing behind on failure; Build_Name artifacts in per-build folders; a Tier-1 RoF2 format gate; file-system confinement with an EQ-install refusal. Suite 435 (parallel). Wilderness ships present-but-DISABLED. **Pending only the human acceptance walk (task 22.5, `docs/ACCEPTANCE.md` M1 section).**

**Wilderness (step 1) waves 1–4 are merged** (master `917bae3`): the Design_Matrix IR plus biome resolution, termination-bounded graph replacement, matrix-subordinate noise with hydraulic + thermal erosion and sharp-edge upsample, and bowl assembly proven on a real built mesh (Properties 1–15; suite 502). None of it renders yet: the wilderness package is called only by tests until it's wired into `TerrainBackend`. Summary and decisions: `docs/pillars/P-5-look-and-feel/slices/S-1-wilderness/archive.md`.

**Step 1b — true-layout artifacts is DONE** (master `a97231a`, signed off 2026-10-31; see the Done table and `docs/pillars/P-4-true-layout/slices/S-1b-true-layout-artifacts/archive.md`).

**Step 2 — trees for wilderness is DONE** (master `8160b17`, signed off 2026-11-01; see the Done table and `docs/pillars/P-5-look-and-feel/slices/S-2-wilderness-trees/archive.md`).

**Step 3 — placeholder textures is DONE** (master `2ce32f9`, signed off 2026-11-01; see the Done table and `docs/pillars/P-5-look-and-feel/slices/S-3-placeholder-textures/archive.md`).

**Step 4 — interesting textures is DONE** (master `e59e37f`, signed off 2026-11-01; see the Done table and `docs/pillars/P-5-look-and-feel/slices/S-4-interesting-textures/archive.md`).

**Step 5 — outdoor dungeon is DONE** (master `1ad814f`, signed off 2026-11-03; see the Done table and `docs/pillars/P-7-engaging/slices/S-5-outdoor-dungeon/archive.md`).

**Step 6 — graph-replacement dungeon generation is DONE** (master `264b55a`, signed off 2026-11-04; see the Done table and `docs/pillars/P-7-engaging/slices/S-6-graph-layout/archive.md`). Graph is now the default layout for dungeons and outdoor dungeons.

**Step 7 — interesting dungeon verticality is DONE** (master `406292e`, signed off 2026-11-06; see the Done table and `docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/archive.md`). Graph dungeons and outdoor dungeons have Levels, stairs and bridges, and every room-graph build is at stock scale for its race.

**Step 8 — interesting room walls is DONE** (master `f75cef9`, signed off 2026-11-07 with step 9; see the Done table and `docs/pillars/P-5-look-and-feel/slices/S-8-room-walls/archive.md`). Graph rooms take a `built`, `hewn` or `rough` wall style, an Outline drawn inside the room's Box; it replaces the M5 natural-style sketch (umbrella decision 28).

**Step 9 — interesting room layouts is DONE** (master `e7a5219`, signed off 2026-11-07; see the Done table and `docs/pillars/P-7-engaging/slices/S-9-room-layouts/archive.md`). Rooms hold Features, and their Finish, Structure and Clutter come from the rules as weighted Scales, with Transitions where styles meet (umbrella decision 29).

**Step 11 — decorating rooms is DONE** (master `940ae43`, signed off 2026-11-12; see the Done table and `docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/archive.md`). Rooms and Sites hold the client's own catalogued models, placed by recipes the gate agrees with, inside the stock bands.

**Step 12 — World Sockets is DONE** (master `25f6c9e` plus the close commit, signed off 2026-11-13; see the Done table and `docs/pillars/P-8-world/slices/S-12-world-sockets/archive.md`). A build runs as stages (World -> Attach -> Build -> Decor) with saved hand-offs; the World offers Sockets that dungeons and Sites attach to; `seed`, `rooms_seed` and `decor_seed` reroll each stage alone.

**Pick up here: step 17 (export to RoF2 and EQEmu) is DONE, with its acceptance pass skipped at the user's word, so no export has been loaded in the client yet. Step 18 (the rest of M4: chat edits and undo/redo on the versions) is DONE too, its acceptance pass also skipped at the user's word, so no edit has been looked at in person. Step 19 (M3's quality gate) is DONE as well, acceptance skipped at the user's word: a dull layout is redrawn before building and a pinned seed or edit outside the bands is built and shown as degraded. Step 20 (M3's Districts) is DONE too, acceptance skipped at the user's word: a dungeon of 8+ rooms can be split into 2–3 Districts with their own theme, palette, light and boss, joined by Thresholds; off by default (whether to turn it on for 8+ rooms is the user's call). Step 21 (M3's `cave` Purpose) is DONE as well, acceptance skipped at the user's word: cave words pick a `cave` dungeon with cave mouth, caverns, grottoes and a crystal grotto climax, cold light, rough walls on the graph layout and smaller rooms. Step 22 (District looks) is DONE too, acceptance skipped at the user's word: each District's rooms take their own Purpose's walls and decor, a Threshold the outer District's look; cave rooms are cold-lit with no torches or chests and keep their ceilings. Step 23 (winding tunnels) is DONE, and the user looked at it ("looks good"): a cave's rough corridors wind at angles measured from stock tunnels, and cave rooms stand stock-tunnel lengths apart. Step 24 (flooded rooms) is DONE, its look skipped at the user's word: a flooded room's water now fills it to its walls at a water line 0.6 H deep, and the gate and decor read the floor under it. Step 25 (winding routes) is DONE, and the user looked at it ("these look acceptable"): a cave's rough corridors wind as one line door to door, bends cut and ramps winding, and cave rooms stand closer (run factor 4). Step 26 (winding control) is DONE, and the user looked at it twice (second look "it looks good"): a Winding slider (0 straight, 1 stock, 2 twistier) and planner words scale how far rough corridors wander, cave Graph rooms no longer sit on a grid, and framed cave corridors wind. Step 27 (random room placement) is DONE, its second look skipped at the user's word: cave and outdoor Graph rooms leave the lattice, caves at any bearing with angled entries, and room sizes vary in stock's proportions in every zone; step 29 (cave clumps) is DONE, its look skipped at the user's word: cave rooms open straight into each other through throats and clump; step 28 (test speed) is DONE: run the quick tier on every edit and the full suite once at a task's close (`project.md` "Run the suite"); step 30 (hall length) is DONE, and the user looked at it ("as far as look and feel goes hall length is good for now"): a Hall length slider (0.5–3) and planner words space joined rooms closer or farther apart; step 31 (district races, intruder districts and one-way drops) is DONE, and the user looked at it ("just checked, it looks good"): Districts carry their own race, an intruder breaks into its host, links may be one-way drops, and the map has show/hide layers; step 32 (races follow-ups) is DONE ("All passed"); step 33 (layout check and repair) stopped after its measure; step 34 (decor off by default) is DONE; step 35 (outdoor area first) is DONE, and the user looked at it ("all of those things look correct.", "Tunnels look good"): a wilderness's size comes from the plan's Size and stock, lava only by theme, the host hill is sized to its dungeon, the way in is a wide Mouth or a cliff opening with the dungeon laid toward it, and a giant 30-room outdoor dungeon builds in about 30 s. The next step is the user's pick. Candidates: step 35's follow-ups ([its archive](docs/pillars/P-7-engaging/slices/S-35-outdoor-area/archive.md#follow-ups): [P-7-39](docs/pillars/P-7-engaging/OPEN.md#p-7-39) squat giant and dragon cliff openings, [P-7-40](docs/pillars/P-7-engaging/OPEN.md#p-7-40) long cliff-opening Tunnels on big hills, [P-2-16](docs/pillars/P-2-traversable/OPEN.md#p-2-16) seed 1020's wall across a throat, [P-9-17](docs/pillars/P-9-engineering/OPEN.md#p-9-17) per-vertex TER parsing, [P-9-18](docs/pillars/P-9-engineering/OPEN.md#p-9-18) no retry on a stranded area, [P-5-39](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-39) lava moving Sites and trees, [P-1-18](docs/pillars/P-1-web-app/OPEN.md#p-1-18) no Element control); [P-7-38](docs/pillars/P-7-engaging/OPEN.md#p-7-38) vertical travel; [P-7-19](docs/pillars/P-7-engaging/OPEN.md#p-7-19) three Levels; [P-2-15](docs/pillars/P-2-traversable/OPEN.md#p-2-15); [P-5-13](docs/pillars/P-5-look-and-feel/OPEN.md#p-5-13); the docs refactor's human review ([project-docs task 2](.kiro/specs/project-docs/cards/02-review.md)). Multi-zone worlds wait on the user's design review, and M5's Natural_Style builds on the `cave` Purpose.** Carried from step 29 (its `archive.md` "Follow-ups"): the gate reads a solid Feature's hollow as floor (decor works around it); cave draw time outside `embed.py` (~2 s of 3.2 s, 1.8x pre-step-27); built stairs 135 -> 143 over 41 cave seeds; cave graph flat quality fails 3.8% -> 5.0%; the entrance clump at seed 731402518 nearly in a row; nothing looked at in 3D. Carried from step 27 (its `archive.md` "Follow-ups"): outdoor loop corridors lost to bigger rooms (fidelity 0.925 -> 0.905); `dungeon_keep_clear` fitted to the rooms; decor survey reading the tallest room as open sky; the fortress's bigger median room (17.7 H, a 156 u storeroom) and an outdoor dungeon's lost stair; nothing from tasks 9–13 looked at in 3D. Carried from step 28 (its `archive.md` "Follow-ups"): build time outside the gate (decor placement, map outline, `generators/outline.py` containment); `test_corridor_clearance::test_no_corridor_clips_a_room_over_the_sweep` one 271 s call; the outline fault at thorough in `test_w1_outline_is_inside_connected_and_reaches_every_door` (two wall loops, a folded fan; kept at 60 examples); stale "no `slow` marker" comments in `tests/test_properties_layout.py`. Carried from step 31 (its `archive.md` "Follow-ups"): pairs at 2+ links fell to 68% (place intruder rooms nearer host walls); Dramatic Levels can leave an intrusion with no breach; drops into the goblins are short (7–13 u); classic breaches have no rough form; the seam rule has no wall test; the build-order leak between zones in one process. Carried from step 30 (its `archive.md` "Follow-ups"): `ZONE_PLAN_JSON_SCHEMA` lacks `winding` and `hall_length`; WASD while the Hall length slider has focus, not checked; outdoor halls stop at ~1.6x; check corridor headroom, risers and room crossings on the plan before the mesh is built (the user's question). Carried from step 26 (its `archive.md` "Follow-ups"): warrens don't answer Winding; three gate residuals (footprint cuts); task 10's dropped Bridges, dais decor and a stalactite over s644918873's door not looked at in 3D. Carried from step 25 (its `archive.md` "Follow-ups"): Z corridors only cut a diagonal and straight ones under ~80 u don't wind; warrens wind little (11 of 47); U routes never wind; `corridor_conflicts` measures the straight route; task 5's boss-off-wall and dais fixes not looked at in 3D. Carried from step 24 (its `archive.md` "Follow-ups"): the water's edge at a doorway not looked at in 3D; the water a flat colour in the preview. Carried from step 23 (its `archive.md` "Follow-ups"): no decor or light in any winding tunnel; five pre-existing gate failures, each with its seed (decor alleys and wall gaps, door jambs missing from decor's room data, an outline slit, a decor clear width). Carried from step 22 (its `archive.md` "Follow-ups"): nothing looked at in 3D; cave corridors unlit; a second cave District gets no crystal grotto boss; sparse cave Districts; a cave District drawing mostly `hewn` on some seeds; `layout.rooms.<id>.district` reading 0; `scripts/decor_room.py` ignoring Districts. Carried from step 21 (its `archive.md` "Follow-ups"): classic-layout caves keep box walls; no water in an outdoor cave's flooded galleries; VSPBLOCK301 tagged rock; a warren open seam (graph 18–24 rooms); the outline flake in `test_w1_outline_is_inside_connected_and_reaches_every_door`. Carried from step 20 (its `archive.md` "Follow-ups"): the default-on question; the 3D palette/light change across a Threshold and an edit removing rooms from a districted zone, not looked at; similar light on some Threshold pairs (tomb/sunken_ruin); a repeated Purpose alternating as built/abandoned so Districts 1 and 3 match and `ruined` never appears; overlapping hulls, District numbering 1 on the page vs 0 in warnings, raw Purpose names; a pre-existing thorough failure (`test_raw_navigable`, seed 8869712, room_4 outline gap). Carried from step 19 (its `archive.md` "Follow-ups"): slow outdoor-dungeon layouts (up to 223 s for a 30-room `ice_keep`, seed 1100087430; 1.5 s since step 35, `e214593`); a thorough failure in `test_cave_words_mean_dungeon` ("cave outdoor dungeon" read as an outdoor dungeon); the banner not looked at by the user. Carried from step 18 (its `archive.md` "Follow-ups"): a `rooms_seed` rebuild of an edited version dropping its purpose and lock edits; the add/remove room and region, verticality and topology edits answering "not yet supported"; the edit tint only a disc on classic and city rooms, corridors untinted; decor, lights, regions, lock points and city POIs after a resize not looked at; a pre-existing thorough failure (`test_site_models` p3, a canvas tent at seed 963196 read as enterable). Carried from step 17 (its `archive.md` "Follow-ups"): the in-client load and the SQL on a server, never done; door swing direction unchecked in the client; the zone row setting only the safe point and `underworld` (fog, clip planes, sky, `ztype` stock); placeholder key items; control values set by script not reaching the page's state; pre-existing `tsc` errors. Later candidates: multi-zone worlds and zone lines (the user wants to review that design before it's chosen). Carried from step 15 (its `archive.md` "Follow-ups"): `scripts/stage.py` `decor_stage` not yet using `settle_room` (it calls `builder.BareCap` since `f79d404`); the room view's first call in a fresh server (re-measured 2026-11-17 on 5 builds: 1.9–2.4 s plus 1.6 s of import, later calls under 0.7 s; the 15 s first seen was most likely a cold disk reading the install's archives, so this stays open only if it shows up again); Sites not in the room view. Carried from step 14 (its `archive.md`): the decor seed and Inhabitants are still sent when hidden (dropping them changes the sidecar's record, not the build); the open Controls cover the top of the 3D view. Carried from step 13 (its `archive.md` "Follow-ups"): Site weights against a stock kind survey (farmsteads about 10 % of built Sites vs about 27 % in stock plains, ruins 11 % vs about 1 %); outdoor-dungeon points favouring small recipes (flatter points would let farmsteads and big ruins stand, and Dense add a second Site); Dense gathering less than Normal (archive decision 11); a box build with an extra depth band (30-room dungeon seed 403, moderate, 4 bands on 3 Levels in `test_elevated_box_builds_have_one_band`, pre-existing, dungeon layout); farmsteads still losing their barn on some seeds. Carried from step 12 (its `archive.md` "Follow-ups"): stair and bridge corridors getting no decor; city decor near its band tops after the corridor-light retune; `build_outdoor_dungeon_ter`, `tunnel_doors` and `sidecar_block` still calling `landscape_for` instead of reading the World (fixed by step 35, `1f859da`); a contents seed for a room's Structure and Clutter alone; an exact Mouth Socket and more than one dungeon per World; `test_bridges` and `test_corridor_clearance` now the slowest tests (about 4-5 min each). Carried from step 11 (its `archive.md` "Follow-ups"): assemblies placed whole; wall Props sinking into the wall on some outdoor-dungeon seeds (3, 4) and at corners; floor models along a wall assuming a +X front; the `.eqg` rotation direction unchecked in the client; GENMETCRATE700 at twice stock size; city seed 53 under the per-room hard edge and city shares near their band tops; 16-room Graph dungeon seed 26 failing the gate with Decor none (open seam, geometry); later-era `.eqg` models and generated Props; the web Decor tooltip still saying "in the rooms". Carried from step 10 (its `archive.md` "Follow-ups"): wilderness size (every wilderness is 2400 u; a Size range from stock, random when unset; done by step 35), farmsteads losing their barn on some seeds (carried on by step 13), `altar_stone` unused, and the dungeon failures under the thorough profile (pre-existing; the outline one fixed by `0af5124`). Carried from step 9 (its `archive.md` "Follow-ups"): regenerating a room's contents while keeping its layout (a contents seed; Structure and Clutter only), boulders reading as short pillars, EQ models (bookcases, chairs, tables) among the Features in step 11, and a sunken court and rock columns wider at the foot. Carried from step 8: rough 30-room builds at about 32 s (the gate's seam test is the slowest step), stairs and bridges square in caves, rule set Warren with no theme getting masonry, and the district look (stock zones mix built and cave parts). Carried from step 7 (its `archive.md` "Follow-ups"): a low stacking room type (stock stacks low rooms; our Levels sit far apart), cities sharing dungeon geometry at stock scale, a dragon's very long stairs, Dramatic being only somewhat more than Moderate, outdoor dungeons rarely reaching three Levels, giant and dragon outdoor dungeons dropping rooms (fixed by step 35, `e214593`), and height bands overlapping at the top. Carried from step 6: prompt words don't choose a layout or rule set, the district look, users editing recipes, the rule-format gaps (no wildcard kind in matches, reattach can't pick a side), the warren bands resting on one stock zone, and the page's hard-coded rule-set, theme and race lists. Deferred from step 4: wilderness ground, water and tree textures and normal maps (umbrella Req 16). Known follow-ups still open: shoreline below water level on some seeds (`synth.py`), the 150 u matrix vs 160 u fine-cell frame drift (its size half fixed by step 35, `a21413f`), the PFS footer timestamp that keeps two `.eqg` writes from being byte-identical, `@types/three` plus a frontend type check (deferred by the user), the backend serving `.js` as `text/plain` on this Windows machine when the app is opened through port 8000, and a parallel test run that once hung with its workers gone.

**Roadmap — the 11-step content sequence (authoritative, in order).** Re-sequenced around visible, demonstrable zone outcomes rather than internal architecture (user decision). Each step ends in something a person can look at and judge against the north-star "indistinguishable from a hand-crafted zone".

1. **Wilderness (Karanas)** — open heightfield: water, lava, cliffs, deformation.
   *(DONE — signed off 2026-10-29 and enabled for everyone; see the Done table)*
   - **1b. True-layout artifacts** — the M2 spec (`docs/pillars/P-4-true-layout/slices/S-1b-true-layout-artifacts/`): a map outline traced from the built mesh, the in-client EQ map file, and the build's files downloadable from the browser. Inserted after step 1 (user decision). Numbered 1b so later step numbers stay stable.
     *(DONE — signed off 2026-10-31; see the Done table)*
2. **Trees for wilderness.** Spec: `docs/pillars/P-5-look-and-feel/slices/S-2-wilderness-trees/`.
   *(DONE — signed off 2026-11-01; see the Done table)*
3. **Textures (placeholder)** — enough to identify type (e.g. `gnoll-cave-wall`, `crypt-floor`). Spec: `docs/pillars/P-5-look-and-feel/slices/S-3-placeholder-textures/`.
   *(DONE — signed off 2026-11-01; see the Done table)*
4. **Interesting textures** — the real procedural / AI texture pass. Spec: `docs/pillars/P-5-look-and-feel/slices/S-4-interesting-textures/`.
   *(DONE — signed off 2026-11-01; see the Done table)*
5. **Outdoor dungeon (Mistmoore, Blackburrow)** — generate terrain, THEN carve / add the dungeon into it. Spec: `docs/pillars/P-7-engaging/slices/S-5-outdoor-dungeon/`.
   *(DONE — signed off 2026-11-03; see the Done table)*
6. **Graph-replacement dungeon generation** support. Spec: `docs/pillars/P-7-engaging/slices/S-6-graph-layout/`.
   *(DONE — signed off 2026-11-04; see the Done table)*
7. **Interesting dungeon verticality** — multi-level sections. Includes outdoor dungeons (step 5 follow-up) and the staircase and bridge connectors. Starts from step 6's vertical relations and `may_overlap_in_plan`. Spec: `docs/pillars/P-7-engaging/slices/S-7-dungeon-verticality/`.
   *(DONE — signed off 2026-11-06; see the Done table)*
8. **Interesting room walls** — rough cave vs man-made cave vs dungeon. Spec: `docs/pillars/P-5-look-and-feel/slices/S-8-room-walls/`.
   *(DONE — signed off 2026-11-07; see the Done table)*
9. **Interesting room layouts** — POIs within rooms. Spec: `docs/pillars/P-7-engaging/slices/S-9-room-layouts/`.
   *(DONE — signed off 2026-11-07; see the Done table)*
10. **Interesting wilderness POIs** — huts / camps, shrines, etc. Spec: `docs/pillars/P-7-engaging/slices/S-10-wilderness-pois/`.
   *(DONE — signed off 2026-11-08; see the Done table)*
11. **Decorating rooms.** Spec: `docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/`.
   *(DONE — signed off 2026-11-12; see the Done table)*
12. **World Sockets** — the world offers attach points (a dungeon mouth, a Site, a building),
   and dungeons, rooms and Sites build off a Socket, so world, rooms and decor are separate
   stages with saved hand-offs (user, 2026-11-08). Spec: `docs/pillars/P-8-world/slices/S-12-world-sockets/`.
   *(DONE — signed off 2026-11-13; see the Done table)*
13. **Point Site Sockets** — the World offers point `site` Sockets in Groups the way stock
   hamlets cluster, and each Site stands on one (user, 2026-11-14: "Pick one and go").
   Spec: `docs/pillars/P-7-engaging/slices/S-13-site-sockets/`.
   *(DONE — signed off 2026-11-14; see the Done table)*
14. **Web UI cleanup** — show only the controls that apply, line everything up, and generate from
   the description or the Controls with only that one on screen (user, 2026-11-14).
   Spec: `docs/pillars/P-1-web-app/slices/S-14-web-cleanup/`.
   *(DONE — signed off 2026-11-14; see the Done table)*
15. **Decor rule sets and the room view** — decor rules as a base plus layers a user writes and
   drops in, like the topology rules, and a page view of one room's decor (user, 2026-11-14).
   Spec: `docs/pillars/P-5-look-and-feel/slices/S-15-decor-rules/`.
   *(DONE — signed off 2026-11-15; see the Done table)*
16. **Partial rebuild** — a reroll makes a new version of the same zone, rebuilt from the previous
   version's saved stages and re-checking only what changed; a room re-decorated in the room view
   can be kept into the zone (user, 2026-11-15: "Partial rebuild (M4)", then "Sounds good").
   Spec: `docs/pillars/P-6-iterative-feedback/slices/S-16-partial-rebuild/`.
   *(DONE — signed off 2026-11-17; see the Done table)*
17. **Export to RoF2 and EQEmu (M6)** — a build exported under an existing short name (default
   `arena`), with a reviewable EQEmu SQL script (the zone row's safe point, one door per Gate)
   and a bundle with install steps (lead's choice, 2026-11-16, after the user's "Keep working and
   we can validate this in the next step"; confirmed at its first look).
   Spec: `docs/pillars/P-3-rof2-eqemu/slices/S-17-export/`.
   *(DONE — closed 2026-11-17, acceptance skipped at the user's word; see the Done table)*
18. **Edits on the versions (rest of M4)** — chat edits typed against a version ("make the boss
   room bigger"), read by a rule interpreter (an LLM optional), applied to the saved spec and
   built as the next version; undo and redo walk the versions' parent links (user, 2026-11-18:
   "Rest of m4"; shape chosen by the lead, confirmed at its first look).
   Spec: `docs/pillars/P-6-iterative-feedback/slices/S-18-edits/`.
   *(DONE — closed 2026-11-18, acceptance skipped at the user's word; see the Done table)*
19. **Quality gate (M3, first part)** — a meter that reads the room graph from the spec, bands per
   zone type, layout, room count and verticality measured from the generator's own output, and a
   soft gate that redraws a dull seed before building; a result outside the bands is shown plainly
   (lead's choice, 2026-11-18, after the user's "Skip and continue more work"; confirmed at its
   first look). Spec: `docs/pillars/P-7-engaging/slices/S-19-quality/`.
   *(DONE — closed 2026-11-18, acceptance skipped at the user's word; see the Done table)*
20. **Districts (M3, second part)** — a dungeon of 8 or more rooms split into 2–3 Districts, each with
   its own Purpose, palette, light and climax, joined by one Threshold corridor each; off by default
   in this step, on from the Controls, the CLI or a prompt phrase (lead's choice, 2026-11-18, after
   the user's "continue working"; confirmed at its first look). Spec:
   `docs/pillars/P-7-engaging/slices/S-20-districts/`.
   *(DONE — closed 2026-11-19, acceptance skipped at the user's word; see the Done table)*
21. **Caves (M3, last part)** — the `cave` Purpose for dungeons: cave mouth, caverns, grottoes,
   flooded galleries and a crystal grotto climax; cold light and damp-rock palette; the measured
   `rough` wall style; room scale from `styles/cave.json`; cave words in prompts pick it (lead's
   choice, 2026-11-19, after the user's "Continue"; confirmed at its first look). Spec:
   `docs/pillars/P-5-look-and-feel/slices/S-21-cave/`.
   *(DONE — closed 2026-11-20, acceptance skipped at the user's word; see the Done table)*
22. **District looks** — a room's walls and decor follow its own District's Purpose (stock zones mix
   built and cave parts), and step 21's cave dressing: cold light, no torches or chests, ceilings
   kept (lead's choice, 2026-11-20, after the user's "Pick the next step yourself"; confirmed at its
   first look). Spec: `docs/pillars/P-7-engaging/slices/S-22-district-looks/`.
   *(DONE — closed 2026-11-20, acceptance skipped at the user's word; see the Done table)*
23. **Winding tunnels** — a rough corridor's plain legs wind at measured angles into the free space
   around them; the layout is untouched (lead's choice, 2026-11-20, after the user's "Pick the step
   yourself"; angled corridors wanted since M1; confirmed at its first look). Spec:
   `docs/pillars/P-5-look-and-feel/slices/S-23-winding-tunnels/`.
   *(DONE — closed 2026-11-20, first look "looks good"; see the Done table)*
24. **Flooded rooms** — a flooded room's water fills it to its walls instead of a square in its
   middle (raised by the user at the step 23 first look; "Yes, fix it"). Spec:
   `docs/pillars/P-5-look-and-feel/slices/S-24-flooded-rooms/`.
   *(DONE — closed 2026-11-21, look skipped at the user's word; see the Done table)*
25. **Winding routes** — a rough corridor winds as one centreline door to door, so ramps wind,
   bends are cut and cave rooms can come back toward stock tunnel length (lead's choice,
   2026-11-21, after the user's "continue ... keep working"). Spec:
   `docs/pillars/P-5-look-and-feel/slices/S-25-winding-routes/`.
   *(DONE — closed 2026-11-21, first look "these look acceptable"; see the Done table)*
26. **Winding control** — a Winding scalar (0 straight, 1 stock, higher twistier) scales how
   far rough corridors wander, set by a Controls slider or prompt words (the user's idea at the
   step 25 look; "Windiness scalar"). Spec: `docs/pillars/P-5-look-and-feel/slices/S-26-winding-control/`.
   *(DONE — closed 2026-11-22, second look "it looks good"; see the Done table)*
27. **Random room placement** — every Graph zone's rooms leave the row-and-column lattice,
   still joined as their graph says (the user at the step 26 look: rooms "should end up
   randomly positioned and connected"; chose it as step 27). Spec:
   `docs/pillars/P-7-engaging/slices/S-27-random-placement/`. *(DONE — closed 2026-11-25, second look
   skipped at the user's word; see the Done table)*
28. **Test speed** — the suite in tiers, so an edit is checked in minutes (the user,
   2026-11-24: "That should be a priority to speed up iteration"). Spec:
   `docs/pillars/P-9-engineering/slices/S-28-test-speed/`. *(DONE — closed 2026-11-25; see the Done table)*
29. **Cave clumps** — cave rooms open straight into each other and clump as stock caves do,
   and cave draw time comes back down (step 27 follow-ups the lead picked on the user's "You
   pick step 27 followups"). Spec: `docs/pillars/P-5-look-and-feel/slices/S-29-cave-clumps/`. *(DONE — closed 2026-11-25, look skipped
   at the user's word; see the Done table)*
30. **Hall length** — a Hall length scalar (1 today, lower compact, higher sprawling) scales
   how far joined rooms stand apart, set by a Controls slider or prompt words (the user at the
   step 26 look: "a future task should also adjust length of halls"; the lead picked it on
   "You pick next"). Spec: `docs/pillars/P-7-engaging/slices/S-30-hall-length/`. *(DONE — closed 2026-11-26;
   the user's look: "as far as look and feel goes hall length is good for now"; see the Done table)*
31. **District races** — each District gets its own race (sizes) and hall length, a younger
   District can intrude on an older one through several breaches, and an entry between Districts
   may be a one-way drop (weighted toward flush; never the only way back), so a giant fortress
   the goblins tunnelled into reads as layered history (the user's ideas at the step 30 look).
   Spec: `docs/pillars/P-7-engaging/slices/S-31-district-races/`. *(DONE — closed 2026-11-27;
   the user's look: "just checked, it looks good"; see the Done table)*
32. **Races follow-ups** — step 31's follow-ups, breach rate first: intruder Districts overlap their
   host again (pairs at 2+ links back to 80%+ with goblin-length links), the map's return marks come
   from the layout, and a zone builds the same whether built alone or after others (the lead's pick
   on the user's "You pick"). Spec: `docs/pillars/P-7-engaging/slices/S-32-races-followups/`. *(DONE 2026-11-28; look: "All passed")*
33. **Layout check and repair** — check the laid-out plan before the mesh and repair failures where
   they are instead of redrawing the whole zone (ideas from Edgar's graph-based generator), measured
   first for build time. The user: "can we pause the step 32 work and focus on that if it should improve our build times?" Spec: `docs/pillars/P-2-traversable/slices/S-33-layout-repair/`. *(STOPPED after its measure, 2026-11-27: 210 generates,
   no gate rejection, 0-0.05% to save; decor 44%, finish 28%, gate 16%, plan 6%)*
34. **Decor off by default** — a generate builds no decor unless a level is chosen (decor was 44% of
   generate time at step 33). The user: "since decor placement takes so much of build time, can we disable it for now? it's not critical at the moment since we only worry about room generation and can decorate and optimize that part later as well" Spec: `docs/pillars/P-5-look-and-feel/slices/S-34-decor-off/`. *(DONE 2026-11-28, master `25866e4`: generate median 27.3 -> 6.3 s, max 144 -> 69 s)*
35. **Outdoor area first** — the area layer of the user's working order: a wilderness's size from stock and
   the plan, themed ground features, a host hill sized to the dungeon it holds, wide Mouths and other ways in,
   the landscape read once. After steps 32 and 34. Spec: `docs/pillars/P-7-engaging/slices/S-35-outdoor-area/`. *(DONE 2026-11-28;
   the user's look: "all of those things look correct.", "Tunnels look good"; see the Done table)*
- **Docs refactor (beside step 33)** — pillars (the umbrella's P-A to P-G, plus World and Engineering),
  each with a plan, a living design, decisions and open items; one `OPEN.md`; a one-page roadmap.
  The user: "i also still want to revist the documentation refactor at some point soon so if possible do that in parallel" Spec: `.kiro/specs/project-docs/`. *(In progress)*

**Where the old `zone-generator-followup` runway goes (dispersed, not dropped).** Its three pieces are now prerequisites pulled into the steps that actually need them, rather than a milestone of their own: the **3D `Envelope` + gate-learns-connectors (staircase/bridge)** land with **step 5/7** (outdoor dungeon carved into terrain, and multi-level verticality); the pluggable **`LayoutEngine` seam** lands with **step 6** (graph-replacement dungeon gen). The existing specs are re-scoped to match: `docs/pillars/P-5-look-and-feel/slices/S-1-wilderness/` is the basis for step 1 (expanded from its lean landmark-first v1 to Karanas with water/lava/cliffs/deformation); `docs/pillars/P-7-engaging/slices/S-followup/` is retired as a standalone milestone (its tasks survive as the step-5/6/7 prerequisite work). Each step gets its own spec authored when it starts.

**Still open from M1:** the human acceptance walk (M1 task 22.5). **Angled
corridors** landed for rough corridors in step 23 (umbrella decision 42): their
plain legs wind; built (non-rough) corridors, stairs and bridges stay
axis-aligned.

**Restart the server after pulling.** It runs without auto-reload and keeps
serving the code it started with. The side panel shows `server <hash> · web
<hash>` and a banner when the server is stale or the frontend build doesn't
match.

**Validate major changes** with the acceptance checklist in
[`docs/ACCEPTANCE.md`](docs/ACCEPTANCE.md). Proc-gen approach investigations and
their verdicts are in [`docs/RESEARCH.md`](docs/RESEARCH.md).

---

## Done

| Area | Summary |
|------|---------|
| Analyzer (Phase 0) | Extract style metrics from a RoF2 install; profiles in `styles/` |
| Core I/O (Phase 1) | PFS read/write (EQ big-endian CRC), TER/ZON serialisers, EQG assembler |
| WLD reader | Classic–PoP `.s3d`/WLD geometry reader (0x36 meshes) |
| Inspector (Phase 1b) | Rich terminal metrics + zone comparison |
| Geometry (Phase 2) | Box rooms/corridors; inward walls; planar UVs |
| Elevation (Phase 2.5) | Multi-level layout; ramp & staircase corridors |
| Web app | FastAPI + Vite/Three.js; generate + first-person walk + overlays + seed input (reproduce a zone) |
| ~~Organic caves~~ | Removed in M0 (rendered as disconnected blobs). Caves return as a dungeon archetype (M3) and the natural geometry style (M5) |
| ~~Walkable floors + features~~ | Cave-only; removed in M0 with the cave pipeline (lessons kept in steering for M5) |
| Outdoor terrain | Heightfield + erosion; walkable rolling hills |
| Textures | Procedural seamless (no API) + AI provider drop-in |
| Prompt planning (Phase 3) | Rule planner (no API) + LLM drop-in; expand → ZoneSpec |
| Classic–PoP profiles | Analyzer reads s3d/WLD; profiles from Guk/Sebilis/Faydark… |
| Theme-accurate scale | Room size from measured per-theme floor_area |
| TinyKeep layout | Scatter → separate → Delaunay → MST + loops → graph elevation |
| Pacing | Graph-derived roles (entrance/hub/climax/deadend) + depth; biased geometry & lighting |
| Gating | Optional lock-and-key suggestions, solvability-guaranteed |
| Top-down map | SVG floor-plan sidecar + web modal |
| Corridor connection fix | Z/L/straight routing meets both wall openings flush; elevation grade-capped and carried by subdivided (walkable) ramps |
| ~~Cave connectivity fix~~ | Removed in M0 with the cave pipeline |
| Acceptance checklist | `docs/ACCEPTANCE.md` — manual UAT for validating major changes |
| Content layer — Step 1 | Dungeon semantic themes: archetype × race × tint; per-room type, shape/region/light/palette realization; props/encounter/boss as suggestions; surfaced in viewer panel + top-down map |
| M0 — Hygiene + PBT harness | Hypothesis property suite (P1–P16 + CORS; `slow` marker; derandomised default and 5× `thorough` profiles); cave pipeline, `cave` theme and legacy Flask viewer deleted; loopback bind + explicit CORS; elevation grade-cap root-cause fix; agents and steering re-pointed at spec `tasks.md`. Merge `b0d412f` |
| Traversability gate soundness | `analyzer/traverse` connects floor faces only on true triangle contact at matching floor height; bounding-box overlap + centroid Z had bridged real gaps |
| Viewer room-id labels | `room_N` floats over each room in 3D and is printed in each map box, so a reported room can be named |
| Build identity | `/api/version`; side panel shows server and web build commits with a stale-code banner; generate responses carry `build_commit` |
| M1 wave 1 — large-zone connectivity | Faster walk surface (union-find; 6-room validate 118 s to <1 s, equivalence proven vs a frozen fork-point reference); all corridors routed through one function (`generators/routing.py`, byte-identical over 32 TER captures); corridor floor-continuity + corridor-corridor conflict checks in the validator; flat AND elevation connectivity proven through 30 rooms; both 3D passes signed off. Merge `c63f056` |
| M1 wave 2 — zone-type rename | `theme`->`zone_type`, `outdoor`->`wilderness` across plan/planner/spec/layout/builder/pipeline/sidecar/server/CLI/web; legacy load boundaries retained; Property 12 pins the round-trip; 35/35 fork-point TER hashes unchanged (no geometry moved); suite 259. Merge `43e00f6` |
| M1 wave 3 — backend registry | `GeometryBackend` protocol + Box/Terrain backends + `BACKENDS` registry; `ZoneBuilder` routed through `backend_for` with box fallback; no cave backend. Wilderness terrain-drape work REJECTED/abandoned; wilderness ships DISABLED. Open-world wilderness moved to its own milestone. Suite 261. Merge `fbadf63` |
| M1 wave 4 — gate + availability | One Enabled set (dungeon+city; wilderness disabled) + listing; sidecar on every build; `generate_validated` scratch-attempt gate (reachability+continuity+format) with atomic move/cleanup; server gating + per-build versioned `/api/zones` paths; Properties 2 & 7; two property-caught root bugs fixed. Suite 271. Merge `8aecc96` |
| M1 wave 5 — modes + controls | `ZonePlan.from_controls` (+ golden test 72/72 equal); server mode resolution + StrictInt/field-naming 400s before any write + mode in sidecar; geometry-slice CLI options; Web_App two-Generate header + Controls panel; Property 5; surface guards; controls-null 500→400 fix. Suite 381. Merge `17a4d1c` |
| Wilderness waves 1–4 (step 1, not yet rendered) | Design_Matrix IR + plains/Karana biome resolution (P1–6, 17); graph replacement with monotone-progress commit gate (P7–9); matrix-subordinate noise + hydraulic/thermal erosion + sharp-edge upsample, plain-terrain checksum unchanged (P10–14); bowl assembly (mountain slope seal, river invisible wall, zoneline gap, interior lava) proven on a built TER (P15). Not wired into the build yet. Suite 502. Master `917bae3` |
| Wilderness tasks 2–11 (step 1 DONE) | Wilderness built end to end and enabled: TerrainBackend builds the bowl TER, bowl gate in `generate_validated`, `--edges`/web Edges selectors; visual water plane (passable alpha surface, AWT regions, sunk bed); plains biome kit as data (`styles/biomes.json`, ground layered by slope/height/moisture); `.zone.json` advisory data (biome, edges, invisible walls, damaging lava, region intent, Spawn POI); Property 16 reproducibility + timing test; acceptance section "Step 1 — Wilderness". Two human passes signed off with no findings. Dev flag removed. Known follow-ups: shoreline below water level on some seeds (`synth.py`), 150 u matrix vs 160 u fine-cell frame drift. Master `6d79286` |
| True-layout artifacts (step 1b / M2 DONE) | Map outline traced from the built TER (`generators/mapgeom.py`: signed Floor_Faces, geometric Floor_Boundary by exact interval coverage, wall/ledge classes, ≤ 4 depth bands); grounded EQ map convention negate + swap and `.txt` writer/parser (`generators/eqmap.py`, all 143 stock maps parse); outline layer in the map SVG; pipeline post-pass writes the SVG and `maps/<name>*.txt` for accepted builds only, with `outline_unavailable`/`eqmap_unavailable` fallbacks; server `maps/` route, HEAD and `artifacts` URLs; web Files panel (SVG, 2× PNG, `.txt`, `.eqg`); `scripts/eqmap_preview.py` overlay. Geometry fixes found on the way: walls beside and above every doorway, corridors kept a full width clear of rooms with walled bends (every box layout moved), grade-cap fallback, wilderness playable cells always reachable from spawn. In-client `.txt` check moved to M6. Suite 580 (fast and thorough). Human pass signed off. Master `a97231a` |
| Trees for wilderness (step 2 DONE) | Generated trees on wilderness plains, tasks 1–14: ZON object/region rotations corrected to radians; vegetation kit as data (`styles/vegetation.json`: broadleaf, conifer, sapling); procedural low-poly `.mod` models (solid trunk, passable chroma canopy) with bark/leaf textures; placement on eligible ground (≤ 30°, clear of water, rim, Spawn and zone exits) in groves with meadow between; models, textures and one ZON object per tree in the `.eqg`; trunk walkability check in the bowl gate; `vegetation` sidecar block; GLB `vegetation` node; format gate checks placed models, textures and shaders; density none/sparse/normal/dense from prompt words, `--trees` and `controls.trees`; web Trees selector and toggle; acceptance section "Step 2 — Trees". Terrain untouched at every density; dense adds ~0.4 s (budget 3 s). Suite 655 (fast and thorough). Two human passes signed off with no findings. 24 trailed commits, master `8160b17` |
| Placeholder textures (step 3 DONE) | Every surface says what it is, tasks 1–12: materials named `<set>_<surface>` (`gnoll_temple_wall`, `gnoll_dungeon_floor`, `city_ceiling`, `wild_plains`; race first, rename-only, proven by golden geometry hashes) with the `<fixed-function>` shader replaced by `Opaque_MaxCB1.fx` and rejected by the format gate; a 5×7 bitmap font and 256×256 placeholder painter (base colour, a pattern per surface class, the name twice, seamless, pure) as the default texture mode, with procedural/ai by override and tree bark/leaf left on their own path; a sidecar `textures` list; a textured GLB terrain (one primitive per material, TER UVs, embedded PNG, base-colour fallback) and viewer support; wall, floor and ceiling UVs following EQ's Direct3D convention (stock walls run v down on 88–98 % of edges), so labels read upright and unmirrored; acceptance section "Step 3 — Placeholder textures". Found on the way: the build-file route let a segment ending in a newline reach the filesystem (`re.match` with `$`), now `fullmatch`. Builds are slightly faster than before (0.20 s vs 0.26 s dense wilderness). Suite 738 (fast; thorough 3× green). Two human passes signed off. 22 trailed commits, master `2ce32f9` |
| Interesting textures (step 4 DONE) | Dungeon and city textures that match the measured classic look, tasks 1–13: the WLD reader keeps UVs and polygon textures; the analyzer measures each theme's texel density per surface and Look_Stats into `styles/*.json` `textures` (replacing the always-1.0 `uv.scale`); recipes as data (`styles/texture_recipes.json`) map every material to a family; structured, tileable, pure painters (dressed stone, brick, flagstone, cobble, cave rock, planks, plaster, ice, sky); grading toward the classic median and into the p10–p90 band; recipe mode the default for dungeons and cities (placeholder and ai by override; wilderness and trees unchanged); `texel_density` recorded on each `MaterialSpec` (dungeon walls 24.1 u, floors 28.1, ceilings 28.0; city ~14 u; placeholders keep 100 u); hallways in themed dungeons match their rooms; the salted-`hash()` procedural seed fixed; acceptance section "Step 4 — Interesting textures". Found on the way: the Windows `\\?\` path-prefix race behind the fresh-worktree test failures, fixed in `core/paths`. A 30-room dungeon adds ~0.35 s. Suite 843 (fast; thorough green). Two human passes signed off. 22 trailed commits, master `e59e37f` |
| Outdoor dungeon (step 5 DONE) | A hillside cave (Blackburrow, Runnyeye) in a compact ~1200 u wilderness, tasks 1–14: a walk-based anatomy survey of the classic outdoor dungeons; the 3D `Envelope` (`generators/envelope.py`: hill footprint, floor limit, surface less Rock_Cover) and room layout inside it; a `Landform` (hill or pit) on the Design_Matrix; the Envelope taken from the built TER; one Entrance on the terrain grid (Apron trench, Tunnel, Mouth stitched to the terrain's vertices) in one merged TER; `TerrainBackend` builds it and the gate checks the bowl and every room from the outdoor spawn; the `outdoor_dungeon` zone type (prompt phrases, CLI, server, web, `LANDSCAPE_ZONE_TYPES` for edges and trees, sidecar block); maps put dungeon and hill on separate depth bands with no new code; acceptance section "Step 5 — Outdoor dungeon". Found on the way: the Tunnel opened into the climax room a third of the time (now the entrance room, via the Envelope's `entry`); themed dungeons failed to plan (fortress 15/30, now 2/30, by shrinking rooms). A fortress generate takes 6.8 s (budget 60 s). Suite 1019 (fast; thorough green). Two human passes signed off. 25 trailed commits, master `1ad814f` |
| Graph-replacement layouts (step 6 DONE) | Dungeon room graphs grown by graph rewriting, tasks 1–21: a stock dungeon topology survey; the `LayoutEngine` seam (classic TinyKeep byte-identical behind it); TOML rule sets under `rules/topology/` (`classic_eq`, `warren` written as data only, a `temple` layer) checked strictly on load; the rewrite driver (recipes of stages, pattern → replacement rules, invariants, step cap); spring placement with size classes and each neighbour on its own wall; `check` / `dry-run` / `draw` tooling and the authoring guide `docs/TOPOLOGY_RULES.md`; Layout, Rule set, Theme and Race in the Controls panel, CLI and server; graph outdoor dungeons; Graph the default layout (old saved plans rebuild Classic). Found on the way: grown loops lost to shared walls (fidelity 0.82 → 0.97+, rings of three refused), the climax missing the rules' deep room (now the same room), giant rooms scaled after placement (fidelity 0.865 → 0.991), temples under 10 rooms with no nave, and two step 5 outdoor-dungeon bugs (rooms under the map edge, a floating spawn). Graph passes the gate first try 216/216 and builds faster than Classic (~1 s vs 4 s at 14 rooms). Suite 1225 (fast; thorough green). Two human passes signed off. 46 trailed commits, master `264b55a` |
| Dungeon verticality (step 7 DONE) | Multi-level graph dungeons, tasks 1–19: a stock vertical survey; the walk gate learning stairs and bridges first, then standing on floors only and failing a corridor walled through a room; planned stairs and switchbacks; Levels from the rules' relations with stacked rooms and 3D layout checks; vertical rules scaled by Verticality; outdoor dungeons going down into the hill; bridges over lower rooms through ceiling shafts; sidecar `levels`, `connectors`, `stacked_share` and a map band per stacked Level. Added at the user's request: rooms and corridors sized for their race at stock scale in both engines (human rooms ~121 u tall → 15–60 u; every room-graph build changed once), `dragon` joins the races. Stacked builds pass the gate first try 100%, edge fidelity 0.93–0.97; a 14-room Dramatic build takes ~2.4 s. Suite 1430 (fast and thorough green). Two human passes and a bridge look signed off. 42 trailed commits, master `406292e` |
| Room walls (step 8 DONE) | Shaped graph rooms, tasks 1–16: a stock wall survey (Outlines take 5–20% off the Box); the walk gate judging Outline floors and Throats first; Outlines from Cells (Voronoi `rough`, `facet` `hewn`, grid `built`) with plumb walls and moving floors and ceilings, flat at each Throat; wall styles as checked data; corridors, textures and outdoor dungeons following the style; the Walls control, sidecar and maps. Shaped rooms keep their Box. Replaces the M5 natural-style sketch. Suite 1628 at build (fast and thorough green). First look and acceptance pass signed off (the latter with step 9's). 28 trailed commits, master `f75cef9` |
| Room layouts (step 9 DONE) | Features in rooms and rooms from the rules, tasks 1–26: a stock contents survey (solids in 0–40% of rooms); the walk gate judging Features and then Transitions first; Feature meshes in each style's form, placed by recipes off the Spine; Finish, Structure and Clutter as Weights in `rules/rooms/scales.toml`, blended across Layers (rule set, theme, race, overlay, kind) and leaning toward neighbours; rule-made wings; a room's Finish is its wall style; Seam, Frame and Breach where styles meet; Features, Finish, Structure, Clutter and Overlay controls. Suite 1951 thorough (one pre-existing mapgeom failure). Two looks and the acceptance pass signed off. 53 trailed commits, master `e7a5219` |
| Wilderness POIs (step 10 DONE) | Sites in wilderness and outdoor dungeons, tasks 1–15: a stock survey of 24 Classic outdoor zones (half of Sites are one Structure; DTOW/BTOW are rock spires); the walk gate judging placed models by their Footprints first (replacing the trunk check); 11 Structure kinds in 18 variants with six procedural materials; camp, hut, farmstead, watchtower, shrine and ruin recipes with human, orc, gnoll and centaur Inhabitants in `rules/sites/`; placement on its own stream (Sites `none` is step 9's bytes); Sites and Inhabitant controls, prompt words, Footprints on both maps; built zones inside the stock bands. Suite 2082; thorough 2078 + 4 failed (3 pre-step-10, 1 timing). First look and acceptance pass signed off. 56 commits, master `6c721bf` |
| Decorating rooms (step 11 DONE) | Stock models in rooms and Sites, tasks 1–23: every model in the 293 `_obj*.s3d` catalogued (4,651) with proposed Tags, four review batches, then proposed tags accepted by default with feedback in `rules/decor/tags.toml` (vertex-animated models frozen, skeletal out; `condition` ruined/pristine); a stock survey of what fills rooms (bands for Props per room, Category and Mount shares); the walk gate learning placed models first; a RoomContext per room and Site as the rooms -> decor hand-off, with a recorded corpus; recipes as data in `rules/decor/` (by room type, kind, zone type, Sets by race and theme, Groups, once-a-room kinds); placement reading rooms as the gate does, wall Props flush by a measured wall side, floor Props on their bottom by their mesh outline, lights as symmetric sets at one height; models copied into the `.eqg` with ZON objects and flame lights; Decor none/sparse/normal/dense, a decor seed and reroll, Props on both maps; Site Props on an open-ground screen. Normal and Dense pass the gate first try 40/40 (16-room Dense 39/40, seed 26 geometry); decor adds under 1 s. Suite 2383; thorough 2371 + 1 pre-existing mapgeom failure. First look and acceptance pass signed off. 79 trailed commits, master `940ae43` |
| World Sockets (step 12 DONE) | Builds run as stages with saved hand-offs, tasks 1–21: a World stage (`generators/world.py`: Terrain, Landform, Sockets `root`/`hillside`/`ground`, `door` reserved) with an exact JSON form; the outdoor dungeon attaches to its hillside Socket and Sites to the ground Socket (`generators/stages.py`); the build writes `<name>.world.json`, `.attach.json` and `.rooms.json` into its folder and the sidecar records Sockets, seeds and corridors; stage seeds `seed` / `rooms_seed` / `decor_seed` (each defaulting to `seed`, bytes unchanged) on the CLI, server and page (Seeds section, Reroll rooms, Socket diamonds on the map); `scripts/stage.py world|attach|rooms|decor` runs one stage from its hand-off in seconds; a World corpus and attach tests on it; corridor RoomContexts, so corridors are lit; a gate failure rerolls only the failing stage (Decor, then rooms, else a fresh seed; at most two per World; pinned seeds never); an outdoor dungeon reads one landscape (29 of seeds 0–39 move their Spawn by 0.01–0.85 u). Suites: fast 14.6 -> 5.1 min, full 44 -> 22 min (shared sweep builds, worksteal, a vectorised flush probe, `Outline.contains` box prefilter with no golden byte changed). Default and thorough 3044 passed. First look and acceptance pass signed off. 50 trailed commits, master `25f6c9e` |
| Point Site Sockets (step 13 DONE) | Sites stand on points the World offers, tasks 1–16: World v2 posts `site` Sockets (`site0..`) on good ground in Groups by a per-biome `groups` block (`generators/sites/points.py`), each with its Group, Free radii and hill flag; the Attach stage draws a Site's kind first by the biome's and Inhabitant's weights, then stands it on the next fitting point in Group order (likes choose within a Group), dropping with `NO_POINT` when none fits; the area path, recipe spacing and `NO_GROUND` are retired; an outdoor dungeon keeps only its rooms, corridors, Tunnel and Apron clear (not its hill), so it gets a Site at Normal and Dense on 39 of 39 seeds (was 8); the map SVG writes its frame and the page draws every point (filled where a Site stands, hollow when unused, tooltip naming its Group); `scripts/stage.py` on version 2. Wilderness Normal now clusters as stock plains: R pooled 1.45 -> 0.84 (target 0.50–0.95), within 300 u 8 % -> 47 %, nearest-neighbour p10 383 -> 121 u; kind mix matches the weights (chi-square p 0.60 Normal, 0.75 Dense); the gate's first try 40/40 wilderness, 39/39 outdoor dungeons. Suites: fast 5.7 min, full 3106 passed in 22.9 min; thorough 3103 passed, 3 failed (two temp-folder flakes, one pre-existing dungeon band case). First look and acceptance pass signed off. 32 trailed commits, master `40164af` before the close |
| Web UI cleanup (step 14 DONE) | The page shows only what applies, tasks 1–6: a Describe | Controls switch with one Generate (remembered per browser, Controls by default; Generate off on an empty description, no silent fallback); the Controls in six labelled groups (Zone, Layout, Content, Landscape, Decor, Seeds) as aligned label/control grids, collapsible; each control shown only when it applies (zone type, Graph layout, Decor not None, Sites not None), empty groups hidden, controls that don't apply left out of the request (same builds, proven on 18 request cases); side-panel sections, rows, reroll buttons and overlay toggles only when the build has them, "No zone yet" before the first; the stale-code banner above the open Controls. No build changed. Suite 3106 passed. Look and acceptance signed off. 9 trailed commits, master `3e243fe` before the close |
| Decor rule sets and the room view (step 15 DONE) | Decor rules a user writes and drops in, tasks 1–10: a layer is `rules/decor/layers/<name>.toml` (a `[layer]` header plus any of `rooms.toml`'s sections) merged onto the base, a clash refused unless the entry says `mode = "add"` or `"replace"`; `rules/decor/themes.toml` gives layers to themes and races; a build takes its theme's, its race's, then the ones it names (`--decor-layer`, `controls.decor_layers`, the page's Decor rules select), recorded in the sidecar's `decor.layers`; builds naming none are byte-identical. The tomb's Weights moved to `layers/tomb.toml` (tomb builds byte-identical, a new TOMB golden); `docs/DECOR_RULES.md` is the authoring guide; `topology_rules.py check` and `draw-decor --layer` check and draw layers. `POST /api/room_decor` re-decorates one room of a build from its saved RoomContexts with the rule files read fresh (the build's seed gives the build's Props: 16/16 rooms of the Graph dungeon seed 2; reroll about 0.6 s), and the page's Room view shows the room alone (walls cut away) with Props by recipe line, POIs and Dressing, drops with reasons, two-way hover, reroll, Decor level, Decor rules and re-read rules, opened from the side panel's Rooms list or a map click. Two page fixes at acceptance: the 3D view fills its space again (a step 14 regression had left it at 300x150) and the map dialog grows to fit the window. Thorough run: 3176 passed, 2 named pre-existing/environmental failures. 22 commits before the close, head `9ca7fa2` |
| Partial rebuild (step 16 DONE) | A reroll makes the next version of the same zone, tasks 1–9: every reroll writes `v<n+1>` beside the last in `output/web/<zone>/` (v1 is what Generate makes, unchanged), and the page's header steps through them (◂ `v2` ▸, the Version row naming its parent and the seed that changed). A decor rebuild (reroll decor, or Use in zone from the room view) builds from the parent's saved stages and equals a full build of the same request and seeds byte for byte (footer aside); the gate re-checks only what changed against the shell's kept result (`shell_report` then `report_with_props`, the map outline kept per TER), with the full gate when no result is kept and the wilderness keeping its bowl gate; reroll rooms builds the whole zone again. A room can keep its own decor seed (Use in zone), its bare draw still the zone's, so no other room changes. Live: decor reroll about 3 s on a 16-room Graph dungeon (Generate 9.6 s), 1–1.5 s city, about 4 s outdoor dungeon, about 1.5 s wilderness; Use in zone 2.8 s. Thorough 3248 passed. First look and acceptance pass signed off. 18 trailed commits, head `4e401c9` before the close |
| Export to RoF2 and EQEmu (step 17 DONE) | Umbrella M6, tasks 1–12: a version exports beside its build under a known short name (default `arena`; 496 names from the install, long names from the client's zone table, no zone ids: A1, A2) as a renamed `.eqg`, `.zon`, maps and sidecar with the Export format checks, an EQEmu SQL script to review (the target's `zone` row gets the safe point and `underworld`, its `doors` rows are replaced with one per Gate across the doorway nearest the lock (A3), `BBDOOR1` packed into builds with Gates, `lockpick 32767`, placeholder key items; optional spawn cleanup), install notes and a zip bundle, through `POST /api/export`, the CLI and the page's Export row (filtered picker, spawn cleanup, files listed). Nothing is copied into the install or run on a server. Suite 3319 passed. First look signed off; the acceptance pass and in-client load skipped at the user's word (2026-11-17), so the client load is unverified. 26 trailed commits, head `fda9b14` before the close |
| Edits on the versions (step 18 DONE) | The rest of umbrella M4, tasks 1–10: an edit typed against a version ("make the boss room bigger") is read by a rule interpreter (an LLM optional, falling back to the rules) into ops, applied to the saved spec (`generators/edits.py`: purpose, locks with the layout's gating rule, room and decor rerolls, decor level, regenerate; `generators/resize.py`: widen, narrow, taller, lower, clamped with the share applied named) and built as the next version, partially from the parent's stages where it can (byte-identical to a full build). `POST /api/edit`, `main.py --edit`, the sidecar's `edit` block, a per-zone 429; the page's Feedback section with notes, Undo and Redo over parent links and a tint on the changed rooms (A1–A3: no Session store). Live: widen 7.3 s, less decor 2.0 s, purpose about 7 s, regenerate 5.1 s. Suite 3516 passed, thorough 3515 with 1 pre-existing tent failure. First look and acceptance skipped at the user's word (2026-11-18). 20 trailed commits, head `3151de9` before the close |
| Quality gate (step 19 DONE) | Umbrella M3's first part, tasks 1–8: `generators/quality.py` measures the room graph in the spec (loops, dead ends, critical path, elevation, size spread, hub degree); bands per zone type, layout, room count and verticality come from ~24k of the generator's own Draws (`scripts/quality_sweep.py`), one-sided, failing at most 1% (A1, A2). A generate redraws a dull layout (up to 32 Draws, about 1.03 per generate); a pinned seed, rebuild or edit outside the bands is built and marked degraded (A4): `quality` in the sidecar, responses, `warnings`, the listing and the CLI, and an amber banner plus a Quality list on the page (A3). First look skipped at the user's word | 13 commits, head `698a953` |
| Districts (step 20 DONE) | Umbrella M3's second part, tasks 1–10: a dungeon of 8+ rooms split into 2 (3 from 14) Districts by a tree cut of the room graph, joined by Threshold corridors (`generators/districts.py`); each District gets a Purpose (sequential, factional or abandoned-vs-active, or pinned), its own palette, light mood and climax; Threshold Gates first; both layouts. Off by default (A1): the Controls box, `--districts` or a prompt phrase ("fallen to the dead", "upper and lower") turns it on; other zone types get a note (A2). Bands keyed by District count (A6); hulls, gold Thresholds and a legend on the map. First look skipped at the user's word | 17 commits, head `36821ad` |
| Caves (step 21 DONE) | Umbrella M3's last part, tasks 1–10: the `cave` Purpose for dungeons (`cave_mouth` entrance, `cavern` hub, `grotto`, `flooded_gallery`, `crystal_grotto` climax), cold and crystal light, damp-rock palette and textures, a decor layer of crystals, stalagmites, mushrooms and roots; rough walls on 86% of graph rooms, never built; rooms 8–14% smaller from `styles/cave.json`; cave words, the page's Theme list and Districts know it. Fixed on the way: an outdoor Entrance below the top Level, outline floors joined through a sliver. Gate 348/348; bands unchanged; thorough 3799 passed; other zones byte-identical. First look skipped at the user's word | 26 commits, head `7319049` |
| District looks (step 22 DONE) | Tasks 1–9: in a districted dungeon each room's wall style (Scales) and decor follow its own District's Purpose, the lean stopping at a District edge and rule wings keeping their override; corridors take their `from_room`'s look, a Threshold the outer District's; the room view and `stage.py decor` match; cave rooms cold-lit with no torches, lanterns, chests or urns; the cave profile keeps ceilings (classic +1%, graph 0% vs no profile). Five pre-existing gate failures fixed on the way (clashing corridors, a bridge-slot pinhole, slit-blind boulders and decor, a steep boss POI): gate 552/552 on cave-pair Districts, bands unchanged, thorough 3837 passed; other zones byte-identical. First look skipped at the user's word | 26 commits, head `19e4f63` before the close |
| Winding tunnels (step 23 DONE) | Tasks 1–9: a rough corridor's plain legs wind along a centreline measured from 113 stock tunnels (segment 20–72 u, turns up to 60°), only into free space, so the layout is untouched; cave corridors run stock lengths (spring run 9 widths, ~217 u door to door) and ~57% of cave legs bend; mesh, gate, decor contexts, map line and outline follow the tunnel. Fixed on the way: steep floor-relief fans, sliver Throats. Gate 691/696 (5 pre-existing), bands unchanged, thorough 3949 passed (1 pre-existing); zones with no rough corridor byte-identical. First look: "looks good" | 23 commits, head `9e19b5d` before the close |
| Flooded rooms (step 24 DONE) | Tasks 1–3: a flooded room (`flooded_gallery`, `sump`) gets a flat, non-collidable `liquid_water` surface over its whole floor at 0.6 H, and its `AWT` region covers the room up to that line on its final floor (it was a centred box 0.76 of the room with no visible water). The mesh reads the line from the region, so clearing advisory data leaves the mesh unchanged. The gate's outline, feature, transition and corridor checks and decor's mesh read skip non-solid faces. Gate 691/696 with `EQ_PATH` (step 23's five residuals), byte check unchanged, full suite 3550 passed. Look skipped at the user's word | 3 commits + close, head `3871e84` before the close |
| Winding routes (step 25 DONE) | Tasks 1–8: a rough corridor winds as one centreline door to door (`CorridorSpec.path`) where its strip clears every room and corridor by a half-width, else per leg as step 23; bends are cut, ramps wind, and mesh, gate, decor, map and outline read the path. Cave run factor 9 -> 4 widths (61% of rough corridors wind, median 102 u door to door). Fixed on the way: a floor POI kept off outline walls, decor's walk kept off a drop edge. Gate 691/696 with `EQ_PATH` (step 23's five residuals), bands under 5%, full suite 4041 passed, thorough 4040 (1 stale-server test from the run's own commit). Built fortress and classic cave byte-identical. First look: "these look acceptable" | 23 commits + close, head `e5f44c4` before the close |
| Winding control (step 26 DONE) | Tasks 1–11: `ZonePlan.winding` (0..2, default 1) scales rough corridors' wander for mesh, decor, map and gate; 0 is straight, above 1 the cave run grows 2 widths per unit; a Controls slider and planner words set it. At the first look the user found cave rooms on a grid and a square framed corridor: cave Graph rooms now jitter off the lattice with straight doors (grid score 0.170 -> 0.065, wind 61% -> 69%), and framed corridors take a path straight through their line (0 -> 61 of 127 wind). Fixed on the way: a straightened Bridge vs doors, decor diagonal lanes, hollow Props, a hairline outline link, a Bridge slot vs a door, decor on a dais. Gate 693/696 at Winding 0, 1 and 2, bands under 5%, full suite 4100 passed. Built, hewn and warren zones byte-identical. Second look: "it looks good" | 38 commits + close, head `bfa7d26` before the close |
| Test speed (step 28 DONE) | Tasks 1–6: the suite runs in tiers named in `project.md`: quick (`-m "not slow and not gate" --hypothesis-profile quick`, 205 s, 3033 tests) on every edit; full (1323 s at `-n auto`, was 3308 s at `-n 4`) once at a task's close; `-m gate` (768 s, 702 sweep tests) after geometry, layout or gate changes. A `gate` marker and a `quick` Hypothesis profile (25 examples); 64 heavy tests newly `slow`; long sweeps split per case (4114 -> 4243 collected); sweep builds pass the plan's verticality (flat plans had failed every quality Draw). The traversal gate's hot loops run over arrays: 2.8x faster with 144 reports identical to the old gate, so generates gain too. pytest-testmon measured and not adopted (it misses data-file changes and the quick tier's `-m`). No look needed | 13 commits + close, head `18bf5a4` before the close |
| Random room placement (step 27 DONE) | Tasks 1–13: cave and outdoor Graph dungeons leave the row-and-column lattice; built and hewn keep it (the user's choice: no setting kept stock wall measures and hall length). At the first look the user found caves still on a grid and rooms too alike: caves now place rooms at any bearing with corridors entering at an angle (seed 731402518 axis share 0.85 -> 0.38, entry p50 0° -> 30°), and every zone's room sizes and shapes vary in stock's proportions (26 H top; area CV 0.48 -> 0.73, max/min 6–9x). Cave draw 2.7x at 30 rooms, accepted. Gate 694/696, bands under 5%, full suite 4103 passed. Classic, city and wilderness byte-identical except named decor fixes. Second look skipped at the user's word | 47 commits + close, head `81abf03` before the close |
| Cave clumps (step 29 DONE) | Tasks 1–5: cave Graph rooms open straight into each other through throats (8 u wall to wall, doors in line, level; 0.24 of edges, stock 0.30) and clump (nearest pair 1.36 -> 0.95 median sides, CV 0.30 -> 0.46; stock 0.63, 0.38); entry angles over non-throat ends 21°. Cave draws faster with placements float-equal (30 rooms 3.94 -> 3.21 s; step 27's 2.7x was a total over 6 draws). Decor refuses a Prop that would leave the gate's core in a boulder's hollow. Sweep 694/696 (2 pre-existing), bands within 5%, full suite 4242 passed. Other zone kinds byte-identical. Look skipped at the user's word | 18 commits + close, head `0ace7d1` before the close |
| Hall length (step 30 DONE) | Tasks 1–8: `ZonePlan.hall_length` (0.5–3.0, default 1) scales how far joined rooms stand apart: the Graph run, the classic/city scatter, the outdoor gap; a Controls slider and words ("long halls" 2.0, "short corridors" 0.6). Stock built halls reach 2.96x ours. Door to door on seed 731402518: fortress 0.72/3.20x, cave 0.45/3.46x, outdoor 1.00/1.21x (the hill caps it). The first gate run failed (690/696 at 3.0); five causes fixed in the generator (angled lines crossing sibling corridors, corridors grazing third rooms' walls, decor reading the gate's samples), 9 of 942 plans moved at 1. Gate 696/695/696 at 0.5/1/3.0, bands <= 3.5%, full suite 4279 passed. Look: "as far as look and feel goes hall length is good for now" | 21 commits + close, head `e0500f6` before the close |
| District races (step 31 DONE) | Tasks 1–18: each District carries its own race (sizes rooms, halls, decor; giant halls 3x); `intrusion` lets a younger District break into its host by up to 3 breaches sized by the smaller race, with its decor spilling into host rooms; 1 in 10 links between Districts is a one-way drop (6–80 u), and the gate needs strong connectivity (a drop is never the only way back); controls and words ("a giant fortress the goblins tunnelled into"). First look: goblin links ran long (fixed: p50 89 -> 20 H in their own race) and the map got show/hide layers plus an EQ map view. Intrusion sweep 240/240, bands <= 2.4%, 24-room max 144 s, full suite 4408. Look: "just checked, it looks good" | 58 commits + close, head `64beff1` before the close |
| Races follow-ups (step 32 DONE) | Tasks 1–6: intruder Districts seated against their host by a rigid move, so breaches fit (pairs at 2+ links 68.2% -> 91.7%); stair breaches climb Levels in raced zones; `CorridorSpec.drop_return` records a drop's flush return and the map draws it; District labels clear the legend; the stock-model cache keyed by actor so build order doesn't change a zone. The user's look: "All passed"; long single-landing stairs filed as P-7-38. 15 commits, head `6e761ff`. |
| Decor off by default (step 34 DONE) | Tasks 1–2: a generate whose plan chooses no Decor level builds `none` (`ai.schema.DEFAULT_DECOR`; CLI, server, web Controls, planners, stage reruns and edits follow it); sparse/normal/dense build byte-identical to before. On step 33's 210-generate set: median 27.3 -> 6.3 s, p90 92.2 -> 36.9 s, max 144.2 -> 69.1 s (-66% total). Map files are now 57% of generate time, the gate 16%. Sweeps take `--decor`. Not looked at in the browser: the Decor list defaulting to None. Commits `9ca118f`, `fd1dd2f`, `1c04627`. |
| Outdoor area first (step 35 DONE) | Tasks 1–15: the area is made first and the dungeon fitted to it. Stock measured (`scripts/stock_outdoor_area.py`, 62 open zones, 331 interiors). A wilderness's extent comes from the plan's Size at stock's aspect, built long side p10–p90 small 4160–4640, medium 4960–6880, large 7520–10080, huge 10880–13600 u (stock 4054–13899; was always 2400 u square); an outdoor dungeon's zone from its Size, never under its host. Lava only when the theme calls for it. The area read once (`area_world`). The host hill sized from rooms and race (giant and dragon 5 rooms keep all rooms on 20/20 seeds, was 5 and 10; the 223 s plan 1.5 s). A wide flaring Mouth, and a cliff opening in a scarp on about 1 in 3 hills; the dungeon laid toward its Way in: Tunnel median giant 30 1857 → 122 u, dragon 30 1840 → 110 u, human 12 261 → 67 u. Giant 30 generate 75–96 → 29–33 s (map files, one TER read, numpy gate passes), byte-identical. Dense trees within 3 s at huge. The cliff band never strands ground (7 of 1000 seeds failed; a 422 now names the reason). Gate 698/700 outdoor dungeon (seed 1020's throat, [P-2-16](docs/pillars/P-2-traversable/OPEN.md#p-2-16)), 200/200 wilderness; full suite 4658 passed. Look: "all of those things look correct.", "Tunnels look good". Not looked at in 3D: task 15's cliff band on the 7 seeds it changes. Follow-ups in its `archive.md` | 69 commits + close, head `a5a85b0` before the close |

---

## Next — ordered priorities

> **Superseded by the umbrella Delivery plan** (`docs/umbrella/design.md`).
> There, districts (content Step 2) are M3, iterative refinement is M4 and the
> SQL export is M6, with M1 (controls + traversability + format gate) and M2
> (true-layout artifacts) first. The items below are kept for their detail.

Rationale for this order: the north-star is "indistinguishable from hand-crafted"
with the layout as a starting point for a manual pass. Making rooms *theme-coherent*
moves that needle most; iterative refinement is usability polish worth doing once
there's richer output to iterate on; the SQL export is the "now make it playable"
capstone that consumes the content layer's suggestion data. Manual validation
passes (`docs/ACCEPTANCE.md`) are good enough to vet designs until then, so the
export sits last.

### 1. Content / semantic layer — theme-conforming rooms + suggestions

Give each room a semantic **type + theme**, assigned coherently across the graph
so the zone reads as a place with a progression. Scope is **no new art**. Design,
theme vocabulary, and the archetype × race × tint + districts model are in
`docs/RESEARCH.md` ("Content / semantic layer — dungeon theme vocabulary &
districts"). Split into two steps:

- [x] **Step 1 — single-district themes (DONE).** A room gets a semantic type
  from a zone **archetype** (fortress / war_city / warren / temple / tomb /
  wizard_lair / corrupted_sanctum / mine_delve / sunken_ruin / lava_forge /
  ice_keep), scaled by an inhabiting **race** (global size multiplier) with an
  optional elemental **tint** (lava/ice/water). Realized into geometry — shape /
  proportion bias, `AWT_`/`ALV_` region volumes, lighting mood, elevation
  character, per-theme palette (material variants). Props / encounter intent /
  boss are carried as **suggestions** (RoomSpec fields → sidecar + map + viewer,
  for the eventual SQL export). The rule planner detects archetype/race/tint
  keywords; the LLM planner can propose them (schema extended). Code:
  `generators/semantics.py`, wired into `generators/layout.py::generate`.
  *Known gap: race scale values are relative placeholders pending real EQ model
  dimensions (see Known issues).*
- [ ] **Step 2 — districts (NEXT).** Partition the room graph into 1–3
  contiguous **districts**, each its own sub-theme, joined at hubs / gated
  thresholds — so a zone can be several places at once (live vs. dead side,
  fortress + warren). Auto-split large zones (≥8 → 2, ≥14 → 3) with an off
  switch; **per-district climaxes** (multiple boss rooms allowed); a district
  **relationship** tag (sequential / factional / abandoned-vs-active). Renders
  district boundaries on the map/viewer. `RoomSpec.district` exists as a
  placeholder; a `ZoneSpec.districts` list does not exist yet (it arrives with
  the district work in M3).

- **Explicitly NOT doing:** placing prop MODs. A room *is* a theme-conforming
  empty space with written suggestions, not furnished geometry.

### 2. Iterative refinement

Worth building once there's content-rich output to refine.

- [ ] **Iterative chat loop** — refine an existing zone with follow-up prompts
      ("make the entrance wider", "add a water pool to the north") instead of
      regenerating from scratch. Needs: a session/zone-state concept server-side,
      a diff-style prompt interpretation, and a way to carry the seed/spec forward.
- [ ] **Partial regeneration** — re-run only changed rooms/textures, not the whole
      zone, so iteration is fast.

### 3. EQEmu SQL export (capstone — makes a zone playable)

- [ ] Zone records, spawn points, and door/key rows. A `GateSpec` maps to a
      `doors` row (`lock_x/y/z` → position, `corridor_id` → the opening, key →
      `keyitem`); the content layer's spawn/encounter suggestions become spawn
      and loot rows. Deferred to last: empty shells aren't worth standing up on a
      server, and manual validation covers design checks until then. This is also
      where to add a real **in-engine validation loop** (load one generated zone
      on an EQEmu server) so quality isn't judged only by our own reader/viewer.

---

## Design work captured, not yet built

(Opportunistic — slot in around the ordered priorities above. Normal maps in
particular are a cheap, high-impact quick win.)

- [x] **Traversability validator** — ✅ **Done (dungeon/box backend).** An
      automated check that a player can walk to every room, run on the generated
      TER mesh (not the room graph), with an EQ-scale agent (walkable slope cap
      40°, max step-up 3u). Walks the actual triangles from the safe point and
      reports per-room reachability + *why* (cliff ramp / oversized stair step /
      misaligned corridor). CLI: `python -m analyzer.traverse output/<zone>.eqg`;
      suite: `tests/test_traversability.py` (sweeps known-good flat seeds plus
      the formerly-broken elevation seeds, which now walk 9/9 after
      `corridor-connection` landed). It's the objective gate those fixes pass.
      Code in
      `analyzer/traverse.py`. *Known limit: outdoor not swept — its heightfield
      mesh is generated in a different coordinate frame than the room graph
      (terrain starts at origin going +X/+Y rather than centred on the rooms), so
      room-footprint mapping isn't meaningful for it yet. Logged in Known
      issues.* *M0 correction: the adjacency test was unsound (bounding-box
      overlap + centroid Z bridged real gaps), so earlier "walks 9/9" results
      were optimistic. It now requires true triangle contact at matching floor
      height, and the suite re-ran green.* Tracked as
      `docs/pillars/P-9-engineering/history/tasks/traversability-validator.md`.
- [x] **Validator gates the pipeline** — ✅ **Done (dungeon/box backend).** The
      validator now runs in the hot path, not just on demand: a shared
      `generators.pipeline.generate_validated(...)` helper builds → validates →
      **retries on a fresh seed** (bounded by an attempt cap *and* a wall-clock
      timeout) and returns the first passing zone, or raises `GenerationFailed`.
      Both `/api/generate` and `main.py generate` call it, so a validator-failing
      dungeon never reaches a client — on exhaustion the server returns a clean
      503 instead of a broken GLB. Every rejected attempt is appended to
      `output/validation_failures.jsonl` (seed + theme + per-room reasons) as the
      triage feed for `corridor-connection`. Gating is dungeon-only for now;
      city and outdoor pass through **ungated** (gating them is M1; outdoor's
      coordinate-frame mismatch would false-fail every zone — see Known issues).
      A pinned seed that fails errors out (never a
      silent seed swap); `main.py generate --no-validate` bypasses the gate for
      debugging broken seeds. Tracked as `docs/pillars/P-9-engineering/history/tasks/validate-in-pipeline.md`.
- [ ] **Multi-level / stacked-floor dungeons** — today's box layout is 2.5D:
      rooms scatter + separate on XY only (so one can never sit directly above
      another) and elevation is just a per-room `floor_z` nudge on a planar
      graph, with every corridor a horizontal run + ramp/stairs. Add true
      stacked floors — rooms above/below each other joined by vertical
      connectors (stairwells/shafts) — behind a "levels" control, so a zone can
      be a tower or a deep vertical dungeon. Follows `corridor-connection`
      (vertical connectors reuse its stair helper) and is gated by the
      traversability validator. Becomes the follow-on spec `multi-level-dungeon`
      after M3 (umbrella design, "Scope of open task files"); scoping lives in
      `docs/pillars/P-9-engineering/history/tasks/multi-level-dungeon.md` until then.
- [x] **Cave rebuild — "cavify the dungeon layout"** — superseded. M0 deleted the
      broken cave pipeline and the `cave` theme outright. Caves return as a
      dungeon archetype built by the box backend (umbrella M3) and as the
      optional natural geometry style that reshapes a validated box layout (M5).
      `docs/pillars/P-9-engineering/history/tasks/cave-backend-refactor.md` is absorbed by M0 and
      `docs/pillars/P-9-engineering/history/tasks/cave-cavify-dungeon.md` by M5.
- [ ] **Doorway-fit for gates** — catalogue the RoF2 door models used for doorways
      and their world-space footprints by theme (swinging wood/stone, portcullis,
      double doors, archway frames), then snap gated corridor openings to a chosen
      door type and record the model name on `GateSpec`. Prerequisite for a
      meaningful door export. (See README "Doors are records, not geometry".)
- [ ] **Water & mixed-environment zones**
  - [ ] Outdoor + water: a water plane at fixed Z, terrain sloped beneath it for a
        shoreline/lakebed, and an `AWT_` region so the client treats it as swimmable.
        Terrain backend needs a "water level" + shoreline shaping.
  - [ ] Cave-mouth-in-hillside: compose a cave with heightfield terrain in one
        TER. The SDF cave backend this relied on was removed in M0; revisit once
        the M5 natural geometry style exists.
- [ ] **Outdoor rooms as real places** — outdoor "rooms" currently only set terrain
      bounds; make them clearings, lookouts, etc.
- [ ] **Procedural normal maps** — textures are diffuse-only; real zones use the
      `e_TextureNormal0` material slot. No-API, high visual impact. Scheduled
      in umbrella M3.
- [ ] **Doorway-fit** also gates a real door export (listed above); it depends on
      the catalogue of RoF2 door models.

---

## Known issues / smaller fixes

- [x] **Cave theme broken in 3D despite passing tests** — resolved by removal:
      M0 deleted the cave pipeline and the `cave` theme, and cave prompts now
      build a `dungeon`. The lesson stands: automated structural checks can pass
      while the viewer shows something wrong, so validate major geometry changes
      in 3D per `docs/ACCEPTANCE.md`.
- [x] **Corridors between same-axis room pairs mis-connect, esp. with elevation**
      — ✅ **Fixed.** When two rooms faced each other on parallel walls (both
      E↔W or both N↔S — the common case), the single-corner L-bend forced one
      leg parallel to a wall and met the opening at the wrong XY/floor height,
      leaving a gap (seeds 1955208177, 1516796975, 678358326). `add_corridor`
      now routes a 3-segment **Z-corridor** for same-axis pairs (perpendicular
      stub → cross-jog → perpendicular stub), keeps the L-bend for genuine
      cross-axis pairs and a straight leg for collinear openings, all through one
      `_emit_route` helper. Elevation is now bounded by corridor run (grade cap
      0.5 ≈ 26.6°, with loop-edge relaxation) and carried by **subdivided ramps**
      so the per-triangle traversability agent (step-up ~3u) can climb them — a
      single-quad ramp read as a cliff regardless of slope. `analyzer.traverse`
      passes 9/9 on the reported seeds and across a 160-zone + 100-themed sweep
      (measured with the gate later found unsound; the suite re-ran green after
      the M0 fix). Delivered by `docs/pillars/P-9-engineering/history/tasks/corridor-connection.md`.
- [ ] **Outdoor mesh vs room graph are in different coordinate frames** —
      surfaced while building the traversability validator. The heightfield
      terrain mesh places vertices at `x = i*res` (origin → +X/+Y), while the
      room graph is centred near the origin (negative coords common), so the
      terrain isn't actually under its rooms. Consequence: the validator can't
      map room footprints onto that mesh, so outdoor navigability stays manual
      for now. Fix direction (umbrella M1): offset/centre the terrain mesh onto
      the room-graph frame so
      world positions agree. (`generators/field/terrain.py::_heightfield_to_ter`.)
- [ ] **Race scale values are relative placeholders** — the content layer's
      per-race size multipliers (`giant` 2.2×, `froglok` 0.9×, …, in
      `generators/semantics.py::RACE_SCALE`) are tuned-by-feel, not measured.
      Real per-race limits (doorway clearance, headroom) should come from EQ
      model bounding boxes, which we don't have yet; the RoF2 install at
      `F:\everquest_rof2` could be mined for model bounds the way the
      era-fidelity triangle-edge table was. Until then they're a tunable knob.
- [ ] Style profiles for `city` and `cave` are thin (3–4 zones) — expand once more
      zone names are identified.
- [ ] Light-density stat reads 0 in profiles (most dungeon references use embedded
      MOD placement without ZON lights). Accurate, not a bug — but worth a note so
      it isn't "fixed" by mistake.
- [ ] Inspector ASCII bbox diagram doesn't render Z height — add a side-elevation view.
- [ ] Outdoor terrain is just the ground surface — no cliff walls, boulders, or
      vegetation yet.
- [ ] Web bundle is a single ~570 kB chunk (Vite warns > 500 kB). Cosmetic; could
      code-split Three.js if it ever matters.
- [ ] **Build-level properties don't cover large zones** — the navigability,
      ramp and determinism properties draw 2–12 rooms, but users generate up to
      30. The disconnected-corridor reports in the M0 pass were all on 30-room
      zones (they cleared after a server restart). Raise the range and add a
      corridor-floor continuity property in M1.
- [ ] **Server doesn't auto-reload** — `python -m server.app` runs with
      `reload=False`, so it serves the code it started with. Restart after
      pulling or editing. The viewer shows the server and web commits and a
      stale-code banner (`/api/version`).
- [ ] **Stale-code banner covers the Controls and can't be dismissed** — the
      user, at step 25's look (2026-11-21): the frontend/server mismatch banner
      gets in the way of the controls; make it dismissable. Related: the banner
      fires on any HEAD move, so a docs-only merge flags the server stale even
      though `source_fingerprint` is unchanged (`/api/version` `stale`); consider
      keying it on the fingerprint. (`web/src/main.ts` ~line 123,
      `server/app.py` version route.)
- [ ] **Stairs come in two shapes only, so big rises make very long stairs** — the user,
      2026-11-22: stairs generally have one intermediate landing, which makes some very
      long stairs; wants other variations such as spiral and multi-level stairs. Today a
      stair corridor is a straight flight or a Switchback (two half-rise flights, one
      landing; `generators/geometry.py` `StairPlan`, ~line 65), and the generated rise
      mostly uses ramps (lessons-learned: ramp subdivision). Candidates: switchbacks with
      N landings for a big rise, a spiral stairwell, a multi-level stair hall linking
      three Levels. Must keep the 3 u step-up and flush openings.
      Addendum (the user, same day): all stairs look the same; they should vary with the
      area. A cave's "stair" may just be a smooth (rough-walled, winding) ramp; a built
      fortress has dressed stone steps; a mine, timber-edged steps or a cut ramp; a ruin,
      broken or sloping steps. Pick the stair's form and finish from the corridor's wall
      style and Purpose (related: step 8's "stairs and bridges square in caves").
- [ ] **Every outdoor area gets a lava patch whatever its theme** — the user, 2026-11-22:
      outdoor areas always seem to have a lava section even where lava never fits the
      zone. Cause: `generators/wilderness/matrix.py` (~line 917) places a 1-2 cell interior
      lava hazard unconditionally whenever the interior has 9+ cells. Fix: make the hazard
      themed (lava only for volcanic/fire prompts; a bog, tar pit or none elsewhere) and
      off by default, keeping the matrix's Property 5 (no stranded pocket).
- [ ] **Lava rooms: the lava stands too high and has no pit to pool in** — the user,
      2026-11-22: some rooms show they're lava-flooded with the level far too high (as the
      water was before step 24); plan for lava-flooded rooms to have depth in the floor for
      the lava to pool into. Cause: `generators/semantics.py` `_add_room_region` (~line 886)
      gives every non-water kind (a forge's lava) a box over 76% of the room from the floor
      up to at least 16 u, higher than a player, with no surface and no hollow; step 24
      fixed only water (`FLOOD_DEPTH_H`). Plan: cut a pool or channels (slag channels) into
      the floor, set the lava region and a visible lava surface just under the walkable
      floor level, keep a walkable floor round it and every door, and teach the gate and
      decor that the pool is a hazard, not floor. Also check `ai/expand.py` `_add_regions`
      (planner-requested regions, the same raised box).
      Addendum (the user, same day): give the lava a how and why — where it came from
      and why it's in this room. A cave might have a hole in its wall or floor with lava
      leaking in from one point and running down to a pool; a forge's lava is channelled
      on purpose (troughs, a sluice from a vent). The pool's shape should follow its
      source: a flow from a seep or crack to the low point, not a square in the middle.
- [ ] **Outdoor dungeon entrance: always a narrow tunnel into a hill** — the user,
      2026-11-22: the way in is almost always in a hill and feels restricted; widen it,
      and consider other ways in. Cause: the Tunnel is one terrain cell wide, run between
      vertex columns `cross` and `cross + 1` (`generators/outdoor_dungeon.py` `Entrance`,
      ~line 555), from a room's wall out to the Apron. Widen: a Mouth several cells across
      that flares at the portal (stock cave mouths are wide). Other entries to consider:
      a sinkhole or open pit with a ramp down, a ravine or gully cut into the ground, a
      ruin or tower on the surface with stairs down, a cliff-face opening, a well or
      shaft. Keep the gate's entrance rule (the rules' entrance room nearest the way in)
      and the Apron's no-fall, no-see-through guarantees.
- [ ] **Elevation-on overwrites the semantic sink/raise** — with elevation on,
      `_assign_elevation` re-derives every `floor_z` and discards the content
      layer's `sink` bias (M0 fixed only the elevation-off path). Content-layer
      follow-up.
- [ ] **Shared Python env drifts from the pins** — the global interpreter had
      `fastapi 0.143.1` / `starlette 1.8.0` instead of the pinned `0.115.6` /
      `0.41.3`, and lacked `hypothesis` / `httpx`. The CORS override depends on
      starlette internals, so run `pip install -r requirements.txt`.

---

## Deliberately NOT doing (and why)

Recording these so they aren't re-proposed:

- **Cave mesh decimation** — quadric decimation collapses the flat walkable floor
  into a few steep triangles. Poly count is controlled via `voxel` size instead.
  (Kept as guidance for the M5 natural style; the cave mesh was removed in M0.)
- **Multi-key gating models (fragments / master key)** — the requested case was
  *independent* locks, which the N-separate-gates model already covers.
- **Baking doors into the `.ter`** — a door welded into the mesh is a door-shaped
  wall that can't open. Doors are runtime records (EQEmu `doors` table), produced
  by the SQL export, dropped into the open corridor gap.
- **Full Dormans mission-graph grammar** — EQ gates by depth/danger, not Zelda-style
  lock chains. We adopted only the solvability-invariant idea for gating.
- **Grid + rule-tile rooms (Labyrinth "Blueprints")** — grid-snapped rooms whose
  shape is chosen from the neighbour pattern read as modern roguelike (Isaac /
  Gungeon), the opposite of hand-crafted EQ sprawl. We already use the stronger
  non-grid choices (TinyKeep over Drunkard's-Walk+A\*). See `docs/RESEARCH.md`.

---

## Phase status

| Phase | Description | Status |
|-------|-------------|--------|
| **0** | Zone analyzer — extract style profiles from RoF2 install | ✅ Done |
| **1** | Core I/O — PFS reader/writer, TER/ZON binary serialisers | ✅ Done |
| **1b** | Zone inspector — rich terminal metrics + profile comparison | ✅ Done |
| **2** | Procedural geometry — rooms, corridors, lighting, regions | ✅ Done |
| **2.5** | Elevation — multi-level layout, ramp & staircase corridors | ✅ Done |
| **web** | Browser app — dropdown generate + first-person walk + overlays | ✅ Done |
| **organic** | Cave geometry — SDF + marching cubes | ✗ Removed in M0 (caves return as an M3 archetype + M5 natural style) |
| **organic+** | Walkable floors + natural features (stalactites/pillars) | ✗ Removed in M0 with the cave pipeline |
| **terrain** | Outdoor heightfield terrain — eroded, walkable rolling hills | ✅ Done |
| **textures** | Procedural seamless textures (no API) + AI provider drop-in | ✅ Done |
| **3** | Prompt-driven generation — rule planner (no API) + LLM drop-in | ✅ Done |
| **layout** | TinyKeep room-graph — scatter/separate/Delaunay/MST + loops | ✅ Done |
| **pacing** | Room roles & depth — entrance/hub/dead-end/climax, biased geometry & lighting | ✅ Done |
| **gating** | Lock-and-key suggestions (optional, keyed dungeons), solvability-guaranteed | ✅ Done |
| **content** | Theme-conforming rooms + suggestions (no prop placement) | ◑ Step 1 done; quality gate done (step 19); districts done (step 20); `cave` archetype → umbrella M3 |
| **refine** | Iterative chat loop + partial regeneration | ◑ Steps 16 and 18 done; add/remove room and region, verticality and topology edits not yet |
| **export** | EQEmu SQL export + in-engine validation (capstone) | ◑ Step 17 done (export, SQL, bundle); in-engine load not yet done |
| **M0** | Hygiene + PBT harness — the first umbrella milestone; later work is M1–M6 | ✅ Done |

---

## Completed-work detail

Narrative record of what each area delivered and the decisions baked into it.

### Phase 0 — Zone analyzer

Reads any `.eqg`/`.s3d` zone from a RoF2 install and extracts measurable style
metrics: bounding dimensions, polygon density, material/shader counts, light
density, region-type distribution, and whole-zone floor area. Profiles are built
from authentic **Classic–PoP** zones (the default target era), read via the WLD
reader, and stored in `styles/`.

| Theme | Reference zones | Ceiling (mean) | Edge median | Materials |
|-------|-----------------|----------------|-------------|-----------|
| `dungeon` | Befallen, Sol A/B, Najena, Sebilis, Chardok, Velketor, Paw, Guk | 303 u | **12.4 u** | 102 |
| `outdoor` | Greater Faydark, Karanas, Oasis, Feerrott, Burning Woods, E. Wastes | 1103 u | 75 u (wide) | 52 |
| `city` | Qeynos, Freeport, Felwithe, Rivervale, Cabilis, Neriak | 403 u | **11.2 u** | 117 |
| `cave` | Crushbone, Blackburrow, Runnyeye, Cazic-Thule, Kedge, Guk, Warrens | 474 u | **14.1 u** | 116 |

Interior themes cluster at ~11–14 u median triangle edge — the authentic
Classic–PoP resolution the generator targets (cave default `voxel=12` ≈ 12 u).

**Theme-accurate scale.** Profiles also record whole-zone footprint: outdoor
zones average **~94M u²** of floor vs **~2M u²** indoor — roughly **40× larger**.
`LayoutGenerator` derives room size from each theme's measured `floor_area`
divided across room count, so outdoor zones are correctly vast and dungeons
correctly tight. Ceiling heights track the measured per-theme means.

### Phase 1 — Core I/O

- **`core/pfs.py`** — full PFS read/write. EQ big-endian CRC32 (`poly
  0x04C11DB7`, null-terminated, case-sensitive; ref `EQEmu/zone-utilities
  src/common/pfs_crc.cpp`). Multi-chunk deflate (RoF2 name blocks 35KB+).
  Validated: 1340/1340 filenames resolve in `broodlands.eqg`.
- **`core/ter.py`** — TER/MOD terrain serialiser (`EQGT`); materials, v2/v3
  vertices, polygon flags.
- **`core/zon.py`** — ZON placement serialiser (`EQGZ`); models, object
  instances (EQ heading unit conversion), region volumes, point lights.
- **`core/eqg.py`** — high-level assembler: TER + ZON + DDS → `.eqg`, plus GLB
  export for browser preview.
- **`core/wld.py`** — Classic–PoP `.s3d`/WLD geometry reader (0x36 meshes).

### Phase 1b — Zone inspector

`analyzer/inspect.py` — rich terminal metrics vs. the style profile (geometry
table, per-metric ✓/⚠ vs profile range, materials, lights/regions, texture list,
ASCII bbox diagram) and a side-by-side `--compare` of two zones. Metric fixes:
UV scale uses median of 99th-pct-clipped values; ZON search tries any `.zon`;
`has_zon` flag added (many RoF2 dungeons use embedded MOD placement).

### Phase 2 / 2.5 — Procedural geometry + elevation

Box backend: hollow rooms + corridors with inward-facing walls, planar UVs,
material resolution. Elevation is a generator feature (EQG collision is
per-triangle via the `0x01` flag — confirmed in `azone/map.cpp::CompileEQG` —
no BSP needed). Corridors ramp between differing floor heights. Routing picks a
**straight** leg for collinear openings, a 3-segment **Z-corridor** when the two
rooms face each other on parallel walls (the common case), or an **L-bend** for
a genuine cross-axis pair — meeting both openings flush at each room's floor.
Elevation grade is capped to a walkable slope and the ramp mesh is subdivided so
it's climbable by the traversability agent.

### Organic caves + features (removed in M0)

*Historical. M0 deleted this backend because it rendered as disconnected
blobs in 3D despite passing tests. Its hard-won facts are kept in
`.kiro/steering/lessons-learned.md` as guidance for the M5 natural style.*

The `cave` theme used a density-field backend: solid rock → carve chambers
(irregular multi-lobe blobs) and tunnels (winding capsule chains) → FBM wall
noise → marching cubes → single watertight mesh. Floors stay walkable
(flat-bottomed domes, floor-tapered one-sided noise, re-intersected with the
floor plane after blending). Features (stalactites/stalagmites/pillars) grow
into the field before meshing so they fuse with the rock. Noise is fully
vectorised numpy (~27s → ~1s); features use localized SDFs (97s → 8s big caves).

### Outdoor terrain

`outdoor` theme: FBM hills → thermal erosion → walkable-gradient cap (≈100%
under 40°) → triangulated ground mesh with gradient normals.

### Textures

Provider abstraction: `ProceduralProvider` (default, no API — layered tileable
value noise, seamless, ~20ms) and `AIProvider` (optional, OpenAI/Stability, falls
back to procedural on any failure). Factory auto-selects, caches, honours
`EQ_S3D_TEXTURE_PROVIDER`. Diffuse-only for now (normal maps are a known gap).

### Web app

FastAPI backend (`server/app.py`, fresh random seed per call unless a seed is
pinned, serves GLB + `.zone.json` sidecar + front-end). Vite/TS/Three.js
first-person viewer (`web/`): WASD at EQ scale, pointer-lock look, a seed input
(blank = random, a number pins the zone) with a "⟳ reproduce" button,
toggleable overlays (wire/lights/regions/gates), top-down SVG map modal, live
metrics panel. Single-command dev launcher (`web/dev.mjs`). Seeds reproduce
deterministically across all themes — geometry is seeded from the user seed
(carried on `ZoneSpec.seed`), not a hash of the timestamped zone name. Since
M0 the server binds `127.0.0.1` with an explicit CORS origin list, the legacy
Flask viewer and `main.py preview` are gone, rooms show `room_N` labels in 3D
and on the map, and the side panel shows the server and web build commits
with a warning when either is stale.

### Prompt-driven generation

`RulePlanner` (default, keyword/heuristic, no API) and `LLMPlanner` (optional,
OpenAI/Anthropic, JSON output grounded in style profiles, falls back to rule).
`expand.plan_to_spec` drives the same `LayoutGenerator` the dropdowns use.

### Layout + pacing + gating

TinyKeep spatial layout (scatter → separate → Delaunay → MST + ~12% loop edges →
graph elevation → wall-to-wall corridors). Pacing analyses the graph for roles
(entrance/hub/climax/deadend) and depth, biasing geometry and lighting so the
progression is visible. Gating optionally places lock-and-key *suggestions* on
deep tree edges with keys reachable earlier (solvability guaranteed). Pacing and
gating ride in the sidecar — advisory metadata, never baked into geometry.

### M0 — Hygiene + PBT harness

Spec: `docs/pillars/P-9-engineering/slices/S-M0-hygiene/`. A Hypothesis property suite
(`tests/test_properties_*.py`, shared `strategies.py` / `pbt_helpers.py`; the
default profile is derandomised so runs repeat, and `--hypothesis-profile=thorough`
runs 5× the examples randomised) pins the invariants the generator relies on:
PFS and TER/ZON round-trips, layout connectivity and gating solvability, the
elevation grade cap, flush openings, ramp subdivision, seed determinism, the
validation gate's behaviour and the no-API defaults. Two root-cause fixes came
out of it: the elevation relax pass now also runs on themed dungeons with
elevation off, and the relax fixpoint converges tightly enough that loop edges
stay under the grade cap. One format limit was accepted: PFS keys files by a
32-bit CRC, so two names with the same CRC can't share an archive; real zones
use a fixed set of names, so the round-trip property excludes colliding sets.
The human pass found the traversability gate's adjacency test was unsound. It
was fixed, and room-id labels and a stale-code banner were added to the viewer.

---

## Design notes & rationale

### Geometric fidelity by era

Generated geometry should sit at the resolution the original artists worked at —
not smoother (reads too modern) nor coarser. Key metric: **median triangle edge
length** (world units), measured from real zones. Format boundary is **Gates of
Discord (2003)**: Classic → PoP ship as `.s3d`/WLD; GoD onward as `.eqg`.

| Era | Format | Median edge (u) | Median polys |
|-----|--------|-----------------|--------------|
| Classic (1999) | s3d | **13.1** | 22.6k |
| Kunark (2000) | s3d | **14.1** | 39.3k |
| Velious (2000) | s3d | 49.3 (big open zones) | 41.6k |
| Luclin (2001) | s3d | 8.0 (finer architecture) | 57.8k |
| PoP (2002) | s3d | **12.2** | 105k |
| GoD/OoW (2003–4) | eqg | 13.2 | 166k |
| DoN/DoDH (2005) | eqg | 5.8 | 148k |
| TBS/SoF (2007) | eqg | 15.8 | 50k |
| SoD/UF (2008–9) | eqg | 18.4 | 61k |
| HoT/VoA (2010–11) | eqg | 20.4 | 213k |
| RoF (2012) | eqg | 5.8 | 71k |

The iconic Classic/Kunark/PoP look clusters at ~12–14u median edge — the default
target (`voxel=12` ≈ 12u, confirmed). Fidelity didn't evolve monotonically; it
oscillated with art teams, tools, and zone type.

### Room-graph composition (TinyKeep + pacing + gating)

The room-graph is the zone's abstract floor-plan (rooms = nodes, corridors =
edges) that every backend realises into 3D. The naive random walk was replaced
with the TinyKeep spatial layout above, fixing overlap/tangle/linearity. Pacing
assigns roles + depth; gating adds optional lock-and-key suggestions. All three
geometry backends consume the layout unchanged.

### Doors are records, not geometry — openings must fit a door model

A functional EQ door is a separate record (EQEmu `doors` table) referencing an
animated door model, with position/heading/open-type/`keyitem`; the server drives
open-close and gatekeeping. Expected to be consistent across EQG and classic
s3d/WLD (both feed the EQEmu door system); the per-format door-model lookup needs
verifying against our readers before writing the export.

- **Never bake a door into the `.ter`** — it becomes a door-shaped wall that
  can't open. Corridors stay open gaps; a `GateSpec` becomes a real door only in
  the SQL export (`lock_x/y/z` → position, `corridor_id` → opening, key →
  `keyitem`).
- **The opening is the constraint** — a gated corridor's width/height must fit a
  standard EQ door. Follow-up: catalogue RoF2 doorway models + footprints by
  theme, then snap gated openings to a chosen door type and record its model name
  on the `GateSpec`.

### Cave = cavified dungeon layout (superseded in M0)

*Superseded: M0 deleted the cave pipeline. The idea below lives on in the
umbrella spec as the `cave` dungeon archetype (M3) and the natural geometry
style (M5), which reshapes a validated box layout under the same gate.*

The current cave backend re-derives its own spatial structure (chambers from
rooms, tunnels from corridors, with fragile endpoint-matching), and it keeps
rendering as disconnected blobs in 3D even though the connectivity tests pass —
the tests and the rendered result disagree, which means the backend is building
geometry our analysis doesn't faithfully capture. Rather than keep patching it,
the plan is to **rebuild the cave as a transform of the dungeon layout**:

1. Generate the layout with the **box/dungeon backend**, which already produces a
   correct, connected, navigable set of rooms + corridors that meet their
   openings. This is the single source of truth for connectivity.
2. **"Cavify"** that known-good geometry as a post-process: round box rooms into
   organic chambers, convert corridors into winding tunnels, roughen with noise —
   while preserving the connectivity that already works.

Connectivity is thus established once, in the backend that gets it right; the
cave becomes a styling pass over validated geometry instead of an independent
re-derivation. This should eliminate the disconnected-chamber class of bug by
construction. Open design question: whether to cavify at the mesh level (deform
the box mesh) or re-voxelise the box layout into an SDF and re-mesh — the latter
is closer to what we have and composes with the terrain-as-SDF idea below.

The `cave` theme no longer exists; cave prompts build a `dungeon`.

### Water and mixed-environment zones

- **Outdoor + water** — water plane at fixed Z, terrain sloped beneath it for a
  shoreline/lakebed, an `AWT_` region so the client treats it as swimmable.
  Terrain backend needs a water level + shoreline shaping.
- **Cave-mouth-in-hillside** — compose SDF cave + heightfield terrain into one
  TER. Strongest argument for unifying both onto a single density-field
  representation (terrain as an SDF too). The SDF cave backend was removed in
  M0; revisit with M5.

### Content / semantic layer — making rooms *interesting* (candidate for after Phase 4)

So far the generator solves **spatial structure**: where rooms are, how they
connect, that they're navigable and enclosed. It does almost nothing about
**content** — what makes a room a memorable *place* rather than an empty shell.
These are different problems and should stay separated.

**Two separate problems hiding under "interesting rooms":**

1. **Semantic content** — what a room *is* and *means*: a flooded crypt with an
   submerged altar, collapsed mine shaft, guard barracks, throne dais. Props,
   set dressing, encounter/spawn intent, loot, and a *theme* that ties rooms
   into a small narrative (barracks → prison → ritual chamber). Almost entirely
   missing today.
2. **Geometric uniqueness** — the room's shape being distinctive. We have a
   little (pacing biases size, caves vary) but it's shallow.

"Rooms as nodes that share themes" is problem #1, and it lives at the
**ZoneSpec / graph level, not the mesh level** — which decides where ML fits.

**Where a model helps — Version A (recommended):** a model (most likely the
existing `LLMPlanner`, extended) produces a *richer structured ZoneSpec* — per-
room semantic type + theme + intent ("flooded ritual chamber, floor -40, raised
altar platform, water region in the lower third, 4 braziers, boss on the dais").
Our deterministic pipeline already converts structured descriptions into
EQ-accurate, navigable, enclosed geometry. The model supplies *creativity and
semantics*; the pipeline keeps the hard-constraint guarantees. No training data
needed — it's a design/language task on a general model.

**Where a model does NOT help — Version B (avoid):** a model generates the
actual 3D *mesh* of a room and we "restyle" it to look EQ. 3D mesh style-transfer
isn't a drop-in solved thing; you'd get wrong-resolution, hole-ridden meshes you
must remesh/repair/retexture anyway, and there's no corpus to train a room-mesh
generator on. Repairing back to our guarantees throws away most of what the model
gave you.

**Key insight:** "convert generated rooms to the EQ look" assumes the look lives
in the geometry and must be transferred. But from our measurements the EQ look
lives mostly in **resolution, proportion, palette, and texture** — which the
style profiles and backends already enforce. So we don't need to restyle a mesh;
we need to feed richer *semantic intent* into a pipeline that already produces
the look. The model never needs to know what EQ looks like.

**Proposed layer (between layout and geometry):**
- Assign each room a **semantic type + theme**, coherent with neighbours, so the
  progression reads as a small story (graph-labelling on the pacing graph we have).
- Each room type carries **content rules** → expand into ZoneSpec elements
  (region volumes, lights, elevation/shape bias) and eventually MOD placements +
  EQEmu spawn/loot/door data via the same deterministic realization.
- The (LLM) planner proposes theme assignment + per-room intent from the prompt;
  deterministic rules realize it as valid, era-accurate geometry/placement.
- Lines up with the planned EQEmu SQL export — content and server-side data are
  the same layer.

**No-new-art first slice:** props/set-dressing need actual MOD models to place,
which we don't generate (generating EQ-authentic props is its own hard problem;
likely reference existing EQ object models, cf. the door-model note). So start
with the parts needing zero new art: semantic room themes, region volumes
(water/lava), lighting mood, per-theme elevation/shape bias, and spawn/encounter
intent carried as data for the SQL export.

### Should we train a bespoke model instead? (decision: no, for the core)

Recorded so the question has a durable answer. Training a from-scratch 3D-mesh
generator for zones is the wrong tool here:
- **Data regime** — only a few hundred real EQ zones exist, one narrow art
  style, no pretrained base to fine-tune. Far too little for 3D generation.
- **Hard constraints** — navigable floors, watertight enclosure, reachable
  rooms, solvable gating are discrete global pass/fail properties. Generative
  mesh models produce plausible-but-leaky output (holes, non-manifold edges,
  unreachable pockets — the exact bugs we fix deterministically). You'd bolt the
  repair passes back on anyway.
- **Controllability** — prompt-driven iteration ("make the entrance wider") is
  trivial with explicit parametric knobs, hard to steer in a mesh generator.
- **Format** — output still has to become valid `.ter`/`.zon`/PFS with
  per-triangle collision; the model doesn't help with the part we've solved.

Where ML *does* fit, in priority: (1) richer LLM planning / the semantic layer
above; (2) a lightweight learned "EQ-ness" critic that scores a generated zone
against real-zone feature distributions (discriminative, modest data) — only if
"does this *feel* like EQ?" becomes the bottleneck; (3) learned textures /
normal maps (the AI texture provider is already a drop-in slot). Keep the
procedural spine; push ML into planning/semantics and optionally textures.
