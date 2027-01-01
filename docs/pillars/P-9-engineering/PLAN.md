# P-9 Engineering — plan

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

## Goal

The project stays fast to change and safe to run: tests that answer in minutes, builds that
reproduce, a local server that exposes nothing, agents that can work side by side without
clobbering each other, and docs a newcomer can follow.

## Scope

- Tests and their tiers ([`tests/`](../../../tests), [`pytest.ini`](../../../pytest.ini), [`tests/conftest.py`](../../../tests/conftest.py)), sweeps (`scripts/sweep_*.py`).
- Performance of builds and of the suite.
- Reproducibility, output confinement and server safety ([`core/paths.py`](../../../core/paths.py), [`server/app.py`](../../../server/app.py)).
- Agent workflow: worktrees, card-format specs, [`scripts/task_status.py`](../../../scripts/task_status.py), the single-writer
  tracker rule, commit trailers.
- Docs: this pillar tree, [`docs/ARCHITECTURE.md`](../../ARCHITECTURE.md), [`OPEN.md`](../../../OPEN.md), [`ROADMAP.md`](../../../ROADMAP.md), and the always-on rules in [`AGENTS.md`](../../../AGENTS.md) and [`docs/LESSONS.md`](../../LESSONS.md).

## Non-goals

- Product features: every other pillar.

## Requirements

The umbrella's cross-cutting requirements (they bind every pillar), then drafts with proposed
parents, listed in the [pillar README](../README.md#proposed-product-requirements).

| ID | Requirement | Parent | Status now |
|---|---|---|---|
| <a id="p-9-req-1"></a>P-9-Req-1 | A pinned seed reproduces its build; otherwise each generate gets a fresh seed | [ZG-Req-26](../../umbrella/requirements.md#requirement-26-determinism-and-fresh-seed-randomness) | Built: a pinned seed reproduces (apart from the archive footer's timestamp). A zone used to build differently after another zone in the same process; `6781622` fixed it |
| <a id="p-9-req-2"></a>P-9-Req-2 | Advisory data stays out of geometry and collision | [ZG-Req-27](../../umbrella/requirements.md#requirement-27-advisory-data-stays-out-of-geometry-and-collision) | Built ([Property 5](../../umbrella/design.md#property-5-advisory-isolation)): pacing, Gates and POIs ride in the sidecar |
| <a id="p-9-req-3"></a>P-9-Req-3 | No API is required by default | [ZG-Req-28](../../umbrella/requirements.md#requirement-28-no-api-required-by-default) | Built: nothing calls an outside service since [step 464](slices/S-464-no-prompt/tasks.md) |
| <a id="p-9-req-4"></a>P-9-Req-4 | Time budgets | [ZG-Req-29](../../umbrella/requirements.md#requirement-29-time-budgets) | Built: timeouts per zone type, 8 attempts, a 240 s budget. Slow outdoor-dungeon Draws fixed by [step 35](../P-7-engaging/slices/S-35-outdoor-area/tasks.md) ([P-9-8](OPEN.md#p-9-8)): a giant 30-room generate 26–33 s |
| <a id="p-9-req-5"></a>P-9-Req-5 | The local server exposes nothing beyond this machine | [ZG-Req-30](../../umbrella/requirements.md#requirement-30-local-server-security-and-session-limits) | Built: it binds to loopback only, with an explicit CORS list (which web origins may call it), and checks path segments with `fullmatch`. The session limits went with the Session store ([umbrella decision 37](../../umbrella/design.md#decisions-made-in-this-revision)) |
| <a id="p-9-req-6"></a>P-9-Req-6 | Writes stay inside the output folder | [ZG-Req-31](../../umbrella/requirements.md#requirement-31-file-system-confinement) | Built: every write goes through `OutputRoot`; the EQ install is refused as an output |
| <a id="p-9-req-7"></a>P-9-Req-7 | The settled design constraints bind the system | [ZG-Req-32](../../umbrella/requirements.md#requirement-32-settled-design-constraints) | Standing: each pillar's `DECISIONS.md` "Settled" list |
| <a id="p-9-req-8"></a>P-9-Req-8 | Test tiers: quick on every edit, full once at a task's close, gate after geometry, layout or gate changes | proposed: [ZG-Req-38](../README.md#zg-req-38) | Built ([step 28](slices/S-28-test-speed/tasks.md)); one command a tier, and the full run on GitHub every night ([step 492](slices/S-492-honest-runs/tasks.md)) |
| <a id="p-9-req-9"></a>P-9-Req-9 | Heavy runs (full, gate, sweeps) are serialised across agents by a lock for the whole machine | proposed: [ZG-Req-39](../README.md#zg-req-39) | Built: `scripts/heavy.py` ([project-docs task 5](slices/S-project-docs/cards/05-tooling.md)), with two places and a queue ([step 492](slices/S-492-honest-runs/tasks.md)) |
| <a id="p-9-req-10"></a>P-9-Req-10 | Continuous integration, releases, and migration of saved builds across format changes | proposed: [ZG-Req-40](../README.md#zg-req-40) | In part. Every push is proved on GitHub: the import, commit and lint checks and the quick tier ([step 461](slices/S-461-safety-nets/tasks.md)), and an installed copy against the checkout ([step 491](slices/S-491-first-install/tasks.md)). The whole suite runs there every night ([step 492](slices/S-492-honest-runs/tasks.md)). Releases and the migration of saved builds are not built ([P-9-1](OPEN.md#p-9-1)) |
| <a id="p-9-req-11"></a>P-9-Req-11 | A slice closes only when its pillar's `DESIGN.md` describes the new behaviour and its follow-ups are in its `OPEN.md` | proposed: [ZG-Req-41](../README.md#zg-req-41) | Met for the lists: `task_status.py --check` finds a follow-up no `OPEN.md` lists and a row in flight under finished steps, and a test holds it at no problem ([step 490](slices/S-490-true-trackers/tasks.md)). That a `DESIGN.md` says how the system works now is the close's own reading |
| <a id="p-9-req-12"></a>P-9-Req-12 | A failure dashboard over `output/validation_failures.jsonl` and sweep results | proposed: [ZG-Req-42](../README.md#zg-req-42) | Not built ([P-9-2](OPEN.md#p-9-2)) |

## Traceability

Which slices served each requirement. (Kept by hand; generating it from the slices is [P-9-20](OPEN.md#p-9-20).)

| Requirement | Served by |
|---|---|
| [P-9-Req-1](#p-9-req-1) | [M0](slices/S-M0-hygiene/tasks.md) (properties), [step 12](../P-8-world/slices/S-12-world-sockets/tasks.md) (stage seeds), [step 32](../P-7-engaging/slices/S-32-races-followups/tasks.md) (the build-order fix) |
| [P-9-Req-2](#p-9-req-2) | [M0](slices/S-M0-hygiene/tasks.md) ([Property 5](../../umbrella/design.md#property-5-advisory-isolation)) |
| [P-9-Req-3](#p-9-req-3) | pre-spec Phase 3, [step 18](../P-6-iterative-feedback/slices/S-18-edits/tasks.md) (rule edit interpreter) |
| [P-9-Req-4](#p-9-req-4) | [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) (budgets), [step 19](../P-7-engaging/slices/S-19-quality/tasks.md) (Draws) |
| [P-9-Req-5](#p-9-req-5) | [M0](slices/S-M0-hygiene/tasks.md) (loopback and CORS), [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 6 |
| [P-9-Req-6](#p-9-req-6) | [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 6 |
| [P-9-Req-7](#p-9-req-7) | every slice |
| [P-9-Req-8](#p-9-req-8) | [step 28](slices/S-28-test-speed/tasks.md), [step 492](slices/S-492-honest-runs/tasks.md) |
| [P-9-Req-9](#p-9-req-9) | [project-docs](slices/S-project-docs/tasks.md) (task 5), [step 492](slices/S-492-honest-runs/tasks.md) (task 7) |
| [P-9-Req-10](#p-9-req-10) | [step 461](slices/S-461-safety-nets/tasks.md) (the push run), [step 492](slices/S-492-honest-runs/tasks.md) (the night run), [step 491](slices/S-491-first-install/tasks.md) (the package and its proof), [step 495](slices/S-495-licence/tasks.md) (the licence and the notices), [step 499](slices/S-499-opens-in-both/tasks.md) (an export opens in Godot) |
| [P-9-Req-11](#p-9-req-11) | project-docs, [step 490](slices/S-490-true-trackers/tasks.md) |
| [P-9-Req-12](#p-9-req-12) | none |

## Slices

| Step | Spec | Status | Commits | What it did |
|---|---|---|---|---|
| [M0](slices/S-M0-hygiene/tasks.md) | [`zone-generator-m0-hygiene`](slices/S-M0-hygiene/tasks.md) | done 2026-10-21 | 99 | The Hypothesis property suite; the cave pipeline and the old Flask viewer deleted; loopback bind and CORS; the gate made sound; agents pointed at spec `tasks.md` files |
| 28 | [`test-speed`](slices/S-28-test-speed/tasks.md) | done 2026-11-25 | 15 | The suite in tiers; the `gate` marker and the `quick` profile; the full run cut from 3308 s to 1323 s |
| project-docs | [`project-docs`](slices/S-project-docs/tasks.md) | done 2026-11-28 | 12 | Pillars, [`docs/ARCHITECTURE.md`](../../ARCHITECTURE.md), [`OPEN.md`](../../../OPEN.md); slices under their pillars, a one-page roadmap, acceptance per slice, [`AGENTS.md`](../../../AGENTS.md) and [`docs/LESSONS.md`](../../LESSONS.md), `task_status.py --check`, [`scripts/heavy.py`](../../../scripts/heavy.py), [`scripts/check_links.py`](../../../scripts/check_links.py); no `.kiro/` |
| 49 | [`S-49-decor-cost`](slices/S-49-decor-cost/tasks.md) | done 2026-11-30 | 4 | The decor cut check shares the gate's floor; `decor_stage` settles rooms ([P-9-23](OPEN.md#p-9-23), [P-5-28](../P-5-look-and-feel/OPEN.md#p-5-28)) |
| 52 | [`S-52-tidy`](slices/S-52-tidy/tasks.md) | done 2026-11-30 | 5 | Terrain read with numpy; stale comments; ZG-Req-33 written ([P-9-6](OPEN.md#p-9-6), [P-9-14](OPEN.md#p-9-14), [P-9-17](OPEN.md#p-9-17)) |
| 56 | [`S-56-generate-speed`](slices/S-56-generate-speed/tasks.md) | done 2026-11-30 | 6 | Map files faster; TER readers on arrays; outdoor gates check Props once ([P-9-19](OPEN.md#p-9-19), [P-9-24](OPEN.md#p-9-24), [P-9-25](OPEN.md#p-9-25)) |
| 64 | [`S-64-test-hygiene`](slices/S-64-test-hygiene/tasks.md) | done 2026-12-01 | 3 | PFS entry reads; order and thorough failures ([P-9-26](OPEN.md#p-9-26), [P-9-27](OPEN.md#p-9-27), P-1-17, P-1-26) |
| 68 | [`S-68-speed-flakes`](slices/S-68-speed-flakes/tasks.md) | done 2026-12-01 | 4 | Outdoor Draws after landings, the zone list, a load-bound test (P-9-28, P-9-29, P-9-30) |
| 81 | [`S-81-split-sweeps`](slices/S-81-split-sweeps/tasks.md) | done 2026-12-01 | 3 | Split the sweeps; survey region types (P-9-5, P-9-22) |
| 88 | [`S-88-speed-tidy`](slices/S-88-speed-tidy/tasks.md) | done 2026-12-01 | 3 | Finger pass speed; surveys and slow tests (P-9-31, P-9-32, P-9-33) |
| 95 | [`S-95-steady-tests`](slices/S-95-steady-tests/tasks.md) | done 2026-12-01 | 3 | Load-free timing; thorough failures (P-9-34, P-9-35, P-2-8) |
| 96 | [`S-96-cheaper-trees`](slices/S-96-cheaper-trees/tasks.md) | done 2026-12-02 | 5 | Cheaper trees (P-9-35) |
| 113 | [`S-113-draw-speed`](slices/S-113-draw-speed/tasks.md) | done 2026-12-02 | 3 | Trees; rough rooms (P-9-31, P-9-36) |
| 122 | [`S-122-build-speed`](slices/S-122-build-speed/tasks.md) | done 2026-12-02 | 3 | Trees; rough 30 rooms (P-9-9, P-9-37) |
| 127 | [`S-127-gate-speed`](slices/S-127-gate-speed/tasks.md) | done 2026-12-02 | 3 | Corridor continuity; trees (P-9-38, P-9-39) |
| 132 | [`S-132-adjacency-speed`](slices/S-132-adjacency-speed/tasks.md) | done 2026-12-02 | 2 | The rough gate's adjacency and walk surface (P-9-40) |
| 135 | [`S-135-shared-builds`](slices/S-135-shared-builds/tasks.md) | done 2026-12-03 | 3 | Tests build a shared zone once (the user's question) |
| 138 | [`S-138-outline-speed`](slices/S-138-outline-speed/tasks.md) | done 2026-12-03 | 2 | The rough gate's outline checks (P-9-42) |
| 141 | [`S-141-site-band-split`](slices/S-141-site-band-split/tasks.md) | done 2026-12-03 | 2 | Split the full run's longest test (P-9-43) |
| 144 | [`S-144-shaft-test-split`](slices/S-144-shaft-test-split/tasks.md) | done 2026-12-03 | 2 | Split the full run's longest test (P-9-45) |
| 147 | [`S-147-timing-flake`](slices/S-147-timing-flake/tasks.md) | done 2026-12-03 | 2 | A texture cost test steady under load (P-9-46) |
| 153 | [`S-153-continuity-speed`](slices/S-153-continuity-speed/tasks.md) | done 2026-12-03 | 2 | The rough gate's corridor continuity faster (P-9-44) |
| 154 | [`S-154-judge-cost`](slices/S-154-judge-cost/tasks.md) | done 2026-12-03 | 2 | The breach judge cached (P-9-48) |
| 157 | [`S-157-walk-surface-speed`](slices/S-157-walk-surface-speed/tasks.md) | done 2026-12-03 | 2 | The rough gate's walk surface faster (P-9-49) |
| 158 | [`S-158-spiral-speed`](slices/S-158-spiral-speed/tasks.md) | done 2026-12-03 | 2 | Stair clearance checks vectorised (P-9-50) |
| 159 | [`S-159-conflicts-speed`](slices/S-159-conflicts-speed/tasks.md) | done 2026-12-03 | 2 | The rough gate's corridor conflicts faster (P-9-51) |
| 162 | [`S-162-seat-speed`](slices/S-162-seat-speed/tasks.md) | done 2026-12-03 | 2 | Seating intruders faster (P-9-52) |
| 163 | [`S-163-outline-speed-2`](slices/S-163-outline-speed-2/tasks.md) | done 2026-12-03 | 2 | The rough gate's outline checks faster (P-9-53) |
| 168 | [`S-168-room-layout-speed`](slices/S-168-room-layout-speed/tasks.md) | done 2026-12-03 | 2 | Room layouts faster (P-9-54) |
| 172 | [`S-172-separate-speed`](slices/S-172-separate-speed/tasks.md) | done 2026-12-03 | 2 | Separating rooms faster (P-9-56) |
| 176 | [`S-176-tree-cost`](slices/S-176-tree-cost/tasks.md) | done 2026-12-03 | 2 | Dense trees cheaper (P-9-41) |
| 179 | [`S-179-seat-speed-2`](slices/S-179-seat-speed-2/tasks.md) | done 2026-12-04 | 2 | Seating intruders faster (P-9-57) |
| 183 | [`S-183-shaft-sweep`](slices/S-183-shaft-sweep/tasks.md) | done 2026-12-04 | 2 | Shaft tests alone (P-9-47) |
| 186 | [`S-186-outline-speed-3`](slices/S-186-outline-speed-3/tasks.md) | done 2026-12-04 | 2 | Outline checks faster (P-9-55) |
| 188 | [`S-188-tree-cost-2`](slices/S-188-tree-cost-2/tasks.md) | done 2026-12-04 | 2 | Dense trees cheaper again (P-9-58) |
| 195 | [`S-195-shaft-config`](slices/S-195-shaft-config/tasks.md) | done 2026-12-04 | 2 | The slow shaft config (P-9-60) |
| 199 | [`S-199-outdoor-layouts`](slices/S-199-outdoor-layouts/tasks.md) | done 2026-12-04 | 2 | Outdoor dungeons lay out once (P-9-63) |
| 204 | [`S-204-outline-speed-4`](slices/S-204-outline-speed-4/tasks.md) | done 2026-12-04 | 2 | Rough gate checks cheaper (P-9-61) |
| 205 | [`S-205-tree-cost-3`](slices/S-205-tree-cost-3/tasks.md) | done 2026-12-04 | 2 | Dense trees by row spans (P-9-62) |
| 211 | [`S-211-tree-tests`](slices/S-211-tree-tests/tasks.md) | done 2026-12-04 | 2 | Dense trees tested per tree (P-9-65) |
| 212 | [`S-212-room-faces`](slices/S-212-room-faces/tasks.md) | done 2026-12-04 | 2 | A room's faces found once (P-9-64) |
| 215 | [`S-215-batched-contains`](slices/S-215-batched-contains/tasks.md) | done 2026-12-04 | 2 | Room containment in one call (P-9-67) |
| 221 | [`S-221-feature-check`](slices/S-221-feature-check/tasks.md) | done 2026-12-04 | 2 | A cheaper feature check, same verdicts |
| 222 | [`S-222-dense-trees`](slices/S-222-dense-trees/tasks.md) | done 2026-12-04 | 2 | Cheaper footprint checks for dense trees |
| 230 | [`S-230-grid-contains`](slices/S-230-grid-contains/tasks.md) | done 2026-12-04 | 2 | Containment for a grid by row spans |
| 234 | [`S-234-grid-clear`](slices/S-234-grid-clear/tasks.md) | done 2026-12-05 | 2 | A cheaper grid clear for the feature check |
| 235 | [`S-235-tree-coverage`](slices/S-235-tree-coverage/tasks.md) | done 2026-12-05 | 2 | Cheaper tree coverage and a cached opening probe |
| 237 | [`S-237-convex-spans`](slices/S-237-convex-spans/tasks.md) | done 2026-12-05 | 2 | A convex Cell's row span read once |
| 244 | [`S-244-grid-batch`](slices/S-244-grid-batch/tasks.md) | done 2026-12-05 | 2 | Every feature room's grid read in one call |
| 347 | [`S-347-design-review`](slices/S-347-design-review/tasks.md) | done 2026-12-23 | 4 | Review the design and generation; ranked improvements and splits |
| 352 | [`S-352-test-bars`](slices/S-352-test-bars/tasks.md) | done 2026-12-08 | 2 | Tighten the three tests loosened in the 2026-12-08 batch |
| 362 | [`S-362-plan-speed`](slices/S-362-plan-speed/tasks.md) | done 2026-12-09 | 2 | Raced plans become specs in seconds (P-9-82) |
| 376 | [`S-376-seat-count`](slices/S-376-seat-count/tasks.md) | done 2026-12-09 | 2 | The intruder seat counts without drawing pits (P-9-84) |
| 379 | [`S-379-route-reuse`](slices/S-379-route-reuse/tasks.md) | done 2026-12-09 | 2 | The seat count plans each route once (P-9-85) |
| 405 | [`S-405-room-corpus-size`](slices/S-405-room-corpus-size/tasks.md) | done 2026-12-10 | 2 | Compact height grids: the room corpus well under its 5.0 MB budget (P-9-88) |
| 437 | [`S-437-one-look-list`](slices/S-437-one-look-list/tasks.md) | done 2026-12-25 | 2 | One running look list; decisions as problem and approach, no quotes |
| 460 | [`S-460-rearch-decisions`](slices/S-460-rearch-decisions/tasks.md) | done 2026-12-21 | 2 | Re-architecture phase 0: decisions, branches settled, replaced looks dropped |
| 461 | [`S-461-safety-nets`](slices/S-461-safety-nets/tasks.md) | done 2026-12-21 | 21 | Re-architecture phase 1: the equivalence corpus, the part map, the commit check, checks on push |
| 462 | [`S-462-client-proof`](slices/S-462-client-proof/tasks.md) | done 2026-12-21 | 1 | Re-architecture phase 2: three exports loaded in the RoF2 client |
| 463 | [`S-463-scene`](slices/S-463-scene/tasks.md) | done 2026-12-21 | 8 | Re-architecture phase 3: a neutral scene at the build's edge, with an EverQuest and a glTF export written from it |
| 464 | [`S-464-no-prompt`](slices/S-464-no-prompt/tasks.md) | done 2026-12-21 | 10 | Re-architecture phase 4: zones come from controls only; the planners, the text edits and the AI textures go |
| 465 | [`S-465-packs`](slices/S-465-packs/tasks.md) | done 2026-12-21 | 4 | Re-architecture phase 4b: Props come from asset packs; the EverQuest prop and door import goes |
| 466 | [`S-466-texture-packs`](slices/S-466-texture-packs/tasks.md) | done 2026-12-21 | 5 | Re-architecture phase 4c: texture art from packs; the Kenney library becomes the first pack |
| 467 | [`S-467-mesh-families`](slices/S-467-mesh-families/tasks.md) | done 2026-12-22 | 1 merge | Re-architecture phase 5 step 1: MeshBuilder's methods move to one module per family under generators/mesh/ |
| 468 | [`S-468-shapes`](slices/S-468-shapes/tasks.md) | done 2026-12-22 | 1 merge | Re-architecture phase 5 step 2: the planners other parts call as a library move to generators/shapes/ (the shapes part); one passage classifier for the Sidecar and the maps |
| 469 | [`S-469-theme-brief`](slices/S-469-theme-brief/tasks.md) | done 2026-12-22 | 1 merge | Re-architecture phase 4d step 1: the theme brief writes brief.json and props.json (format 1); the Prop art style as data in styles/art_style.json; a tomb fixture |
| 470 | [`S-470-build-context`](slices/S-470-build-context/tasks.md) | done 2026-12-22 | 1 merge | Re-architecture phase 5 step 3: what a build keeps besides its mesh moves to a BuildContext on the builder (mb.ctx), and a corridor's values to a PassageContext passed down the funnel as `passage`; scripts/check_context.py proves no reader is left |
| 471 | [`S-471-passage-parts`](slices/S-471-passage-parts/tasks.md) | done 2026-12-22 | — | Re-architecture phase 5 step 4: each passage part (body, per-leg, per-end and between-passage modifier) in its own module under `generators/mesh/passage/`, the funnel in `route.py` calling them in today's order; `mesh/corridors.py` and `mesh/openings.py` go; `scripts/check_passage.py` proves it. One merge; phase 5 then stops for phase 4d. |
| 472 | [`S-472-brief-layouts`](slices/S-472-brief-layouts/tasks.md) | done 2026-12-22 | 1 merge | Re-architecture phase 4d, added to step 1: the theme brief writes each material's plain layout picture (`layouts/`, `layout_file`) and each slot's own words (`words`); format 1 stays; no build changes |
| 473 | [`S-473-brief-structure`](slices/S-473-brief-structure/tasks.md) | done 2026-12-22 | 1 merge | Re-architecture phase 4d, added to step 1: the theme brief gives each pieced texture's structure as numbers (`structure/<material>.npz`: the piece, the offset in it and the distance to its edge for every pixel), geometry only, so an art tool can draw joints itself; format 1 stays; no build changes |
| 474 | [`S-474-brief-structure-more`](slices/S-474-brief-structure-more/tasks.md) | done 2026-12-22 | 1 merge | Re-architecture phase 4d, added to step 1: the brief's structure files also cover a barrel or corbelled vault, cobbles and paving of irregular stones; no build changes |
| 475 | [`S-475-stock-fidelity`](slices/S-475-stock-fidelity/tasks.md) | done 2026-12-22 | 1 merge | Re-architecture phase 4d, added to step 1: the style profiles and the theme brief give how many colours a stock texture uses and how big its finest detail is, so an art tool need not guess; advice only; no build changes |
| 476 | [`S-476-add-theme-test`](slices/S-476-add-theme-test/tasks.md) | done 2026-12-23 | 1 merge | Re-architecture phase 4d step 2: the "add one theme" test, written before the work: one made-up theme file in a temporary folder, a zone built with it in a fresh process, a strict expected failure until step 6; the walls it meets are the list of work for steps 3 to 6; no build changes |
| 477 | [`S-477-theme-files`](slices/S-477-theme-files/tasks.md) | done 2026-12-23 | 1 merge | Re-architecture phase 4d step 3: one file per theme, `rules/themes/<name>.toml`, with its colours, words and recipe rows, read by one loader in the `model` part; the palette tables in `semantics.py` are built from the files and the theme rows leave the recipe file; values unchanged, no build changes |
| 478 | [`S-478-theme-flags`](slices/S-478-theme-flags/tasks.md) | done 2026-12-23 | 1 merge | Re-architecture phase 4d step 4: a name test becomes a flag: a theme's liquids, flags (islands, lava, slimy sumps, torch light, dug, digging races), style profile, ladder wood, the Purposes it sits beside and against, and its own floor pools move into `rules/themes/<name>.toml`; the Python tables keep their names and are built from the files; values unchanged, no build changes |
| 479 | [`S-479-brief-structure-mouldings`](slices/S-479-brief-structure-mouldings/tasks.md) | done 2026-12-23 | 1 merge | Re-architecture phase 4d step 1, fourth addition: the theme brief gives a ribbed or coffered vault a structure (its pieces, and where its ribs or rails and bosses are); no build changes |
| 480 | [`S-480-brief-structure-shapes`](slices/S-480-brief-structure-shapes/tasks.md) | done 2026-12-24 | 1 merge | Re-architecture phase 4d step 1, fifth addition: the theme brief gives bone walls and two trims a structure (pieces, the placeholder's relief, and for bones which pixels are skull, bone or socket); the painters' shape code is split out byte for byte; no build changes |
| 481 | [`S-481-theme-defaults`](slices/S-481-theme-defaults/tasks.md) | done 2026-12-23 | 1 merge | Re-architecture phase 4d step 5: a default for a theme with no row: `rules/rooms/purposes.toml` names its default theme, a theme with a file and no purposes table is built with the default's room types under its own name (`semantics.ARCHETYPES` gains it when the module loads), and a check lists which themes lean on which table's default; the other tables keyed by theme already have a default or skip; no build changes |
| 484 | [`S-484-theme-list`](slices/S-484-theme-list/tasks.md) | done 2026-12-23 | 1 merge | Re-architecture phase 4d step 6: the list of themes comes from the theme files: `VALID_DUNGEON_THEMES` in `ai/schema.py` is built from `rules/themes/` and the folders `EQ_S3D_THEMES` names, in each file's `place` order, so every reader (the plan, the rule-file checks, the rule editor, the command line, the server's listing that fills the web page's list, on Pages too) offers a theme that is one new file; the "add one theme" test loses its mark; the shipped list is the same 12 names in the same order, no build changes |
| 485 | [`S-485-theme-checks`](slices/S-485-theme-checks/tasks.md) | done 2026-12-24 | 1 merge | Re-architecture phase 4d step 7: checks that keep themes in their files: `python scripts/check_parts.py` fails on a string constant that is a shipped theme's name in a product module or `main.py`, the names taken from the theme files' names, with a recorded list in `scripts/parts.toml` for the ten constants that are another thing's name (a style profile `cave`, a room type `warren`, words a person types), each with its count and what it is; a test holds every theme to every colour role and every surface to a recipe, the 15 that take the fallback pinned; a test holds the world mesh the same with and without a pack of texture sheets; no name is left to move and no build changes |
| 486 | [`S-486-brief-theme-files`](slices/S-486-brief-theme-files/tasks.md) | done 2026-12-24 | 1 merge | Re-architecture phase 4d step 8, the phase's last: the theme brief reads a theme's colours, words and where they hold from its file through `ai/themes.py`, not from the palette tables of `generators/semantics.py`, and the tomb brief comes out value for value; the brief also names every look a role its sampled rooms asked for can pick (the tomb's fourth bone wall) and the theme's doorway frame, each marked drawn or not; no build changes; its close closed phase 4d |
| 490 | [`S-490-true-trackers`](slices/S-490-true-trackers/tasks.md) | done 2026-12-26 | 1 merge | `task_status.py` shows as READY only what a worker can start, its check fails on a row in flight under finished steps, and every such row is settled against the code |
| 491 | [`S-491-first-install`](slices/S-491-first-install/tasks.md) | done 2026-12-26 | 2 merges | Re-architecture phase 7, first piece: `pip install` of a checkout gives an `eq-s3d` command that builds and exports glTF with no EverQuest install, proved on GitHub |
| 492 | [`S-492-honest-runs`](slices/S-492-honest-runs/tasks.md) | done 2026-12-30 | 9 merges | Tests that time the machine run alone, a tier is one command that leaves a line with its commit, the full suite runs on GitHub every night in parts, and a corpus case fails when it loses what it is there for |
| 495 | [`S-495-licence`](slices/S-495-licence/tasks.md) | done 2026-12-26 | 1 merge | One licence, the owner's choice, with its whole text; no code that follows a GPL program; the licence, the credits and other people's notices travel with the package and the site |
| 499 | [`S-499-opens-in-both`](slices/S-499-opens-in-both/tasks.md) | done 2026-12-31 | — | A script builds one dungeon a theme, opens each in Godot and walks it; the owner walks three levels in the RoF2 client that hold between them all a dungeon export can hold |

Also served by: [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 6 (output confinement; P-2), [step 12](../P-8-world/slices/S-12-world-sockets/tasks.md) ([`scripts/stage.py`](../../../scripts/stage.py); P-8), and
the worktree tooling and card format, which landed as integration commits outside any slice.
