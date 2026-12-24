# P-4 True-layout artifacts — plan

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

## Goal

The maps match the walls the player walks along. Alongside the 3D view, the page offers a
top-down map traced from the real mesh and an EverQuest in-client map file, both viewable and
downloadable with every other build file.

## Scope

- Outline extraction from the built TER ([`generators/mapgeom.py`](../../../generators/mapgeom.py)).
- The in-client map files `maps/<name>.txt` and layers `_1`..`_3` (`generators/eqmap.py`).
- The SVG map with its annotations and layers ([`generators/mapview.py`](../../../generators/mapview.py)).
- The Files panel and download routes ([`web/src/artifacts.ts`](../../../web/src/artifacts.ts), [`server/app.py`](../../../server/app.py) build-file routes).
- Map overlays the page draws on top (Socket markers, edit tints).

## Non-goals

- What the map says about pacing or Districts as design (P-7 owns those; this pillar draws them).
- Proving the map in the client's map window: that waits on an Export loaded in the client (P-3,
  [umbrella decision 21](../../umbrella/design.md#decisions-made-in-this-revision), part c).

## Requirements

| ID | Requirement | Parent | Status now |
|---|---|---|---|
| <a id="p-4-req-1"></a>P-4-Req-1 | The map outline is traced from the built mesh | [ZG-Req-12](../../umbrella/requirements.md#requirement-12-mesh-derived-outline) | Built ([step 1b](slices/S-1b-true-layout-artifacts/tasks.md)): floor faces signed so a ceiling never counts, the floor's edge found by exact interval coverage, wall and ledge classes |
| <a id="p-4-req-2"></a>P-4-Req-2 | An EverQuest in-client map file | [ZG-Req-13](../../umbrella/requirements.md#requirement-13-everquest-in-client-map-file) | Built ([step 1b](slices/S-1b-true-layout-artifacts/tasks.md)): a convention tested against stock maps (negate and swap), a writer and a parser (all 143 stock maps parse), up to 4 depth bands as layers. Not yet seen in the client |
| <a id="p-4-req-3"></a>P-4-Req-3 | The true-layout map and every build file are in the browser | [ZG-Req-14](../../umbrella/requirements.md#requirement-14-true-layout-map-and-artifacts-in-the-web_app) | Built ([step 1b](slices/S-1b-true-layout-artifacts/tasks.md)): the Files panel (SVG, 2× PNG, `.txt`, `.eqg`, bundle). [Step 31](../P-7-engaging/slices/S-31-district-races/tasks.md) added layers to show and hide, and an EQ-map view |

## Traceability

Which slices served each requirement. (Kept by hand; generating it from the slices is [P-9-20](../P-9-engineering/OPEN.md#p-9-20).)

| Requirement | Served by |
|---|---|
| [P-4-Req-1](#p-4-req-1) | [step 1b](slices/S-1b-true-layout-artifacts/tasks.md); step [9](../P-7-engaging/slices/S-9-room-layouts/tasks.md) and [10](../P-7-engaging/slices/S-10-wilderness-pois/tasks.md) fixes (face order) |
| [P-4-Req-2](#p-4-req-2) | [step 1b](slices/S-1b-true-layout-artifacts/tasks.md), [step 7](../P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) (a band per stacked Level) |
| [P-4-Req-3](#p-4-req-3) | [step 1b](slices/S-1b-true-layout-artifacts/tasks.md), [step 13](../P-7-engaging/slices/S-13-site-sockets/tasks.md) (the SVG frame), [step 18](../P-6-iterative-feedback/slices/S-18-edits/tasks.md) (edit tint), [step 31](../P-7-engaging/slices/S-31-district-races/tasks.md) (layers) |

## Slices

| Step | Spec | Status | Commits | What it did |
|---|---|---|---|---|
| Top-down map (pre-spec, [ROADMAP](../P-9-engineering/history/ROADMAP-2026-11-28.md#done)) | — | done | (before specs) | Spec-derived schematic SVG and web modal |
| 1b | [`zone-generator-m2-true-layout-artifacts`](slices/S-1b-true-layout-artifacts/tasks.md) | done 2026-10-31 | 35 | Outline from the mesh, EQ map files, outline layer, artifact routes, Files panel |
| 45 | [`S-45-map-labels`](slices/S-45-map-labels/tasks.md) | done 2026-12-23 | 7 | Plain District names on the map, hulls and labels clear, layers without an outline ([P-1-21](../P-1-web-app/OPEN.md#p-1-21), [P-4-2](OPEN.md#p-4-2), [P-4-3](OPEN.md#p-4-3)) |
| 67 | [`S-67-map-names`](slices/S-67-map-names/tasks.md) | done 2026-12-09 | 5 | Labels apart, plain words from one rule, hulls clipped, layers after a failed trace ([P-4-2](OPEN.md#p-4-2), [P-4-3](OPEN.md#p-4-3), [P-4-6](OPEN.md#p-4-6), P-1-21, P-1-23) |
| 78 | [`S-78-district-map`](slices/S-78-district-map/tasks.md) | done 2026-12-09 | 5 | Stacked and wrapping Districts; seed 403's band (P-4-2, P-4-4, P-4-7) |
| 152 | [`S-152-labels-apart`](slices/S-152-labels-apart/tasks.md) | done 2026-12-03 | 2 | No two map labels overlap (P-4-6) |
| 155 | [`S-155-room-labels`](slices/S-155-room-labels/tasks.md) | done 2026-12-03 | 2 | A room's labels don't overlap (P-4-9) |
| 160 | [`S-160-depth-numbers`](slices/S-160-depth-numbers/tasks.md) | done 2026-12-03 | 2 | Depth numbers keep apart (P-4-10) |
| 164 | [`S-164-stacked-districts`](slices/S-164-stacked-districts/tasks.md) | done 2026-12-03 | 2 | A stacked spot goes to the upper District (P-4-7) |
| 170 | [`S-170-failed-trace`](slices/S-170-failed-trace/tasks.md) | done 2026-12-03 | 2 | Layers on a failed trace (P-4-3) |
| 174 | [`S-174-district-hulls`](slices/S-174-district-hulls/tasks.md) | done 2026-12-03 | 2 | District regions apart, labels off the legend (P-4-2) |
| 303 | [`S-303-small-region-labels`](slices/S-303-small-region-labels/tasks.md) | done 2026-12-06 | 2 | District labels fit small regions |
| 309 | [`S-309-district-labels-fit`](slices/S-309-district-labels-fit/tasks.md) | done 2026-12-07 | 2 | The last District labels on their regions (P-4-13) |
| 375 | [`S-375-map-key`](slices/S-375-map-key/tasks.md) | done 2026-12-23 | 1 merge | The Map's key stays clear of rooms and names the Districts (67 look) |
| 378 | [`S-378-district-fill`](slices/S-378-district-fill/tasks.md) | done 2026-12-23 | 2 merges | Rooms on the Map filled by District colour (P-4-17) |

Also served by: [step 7](../P-7-engaging/slices/S-7-dungeon-verticality/tasks.md) (a map band per stacked Level; P-7), [step 13](../P-7-engaging/slices/S-13-site-sockets/tasks.md) (the SVG carries its frame
for Socket markers; P-7), [step 18](../P-6-iterative-feedback/slices/S-18-edits/tasks.md) (edit tint overlay; P-6), [step 31](../P-7-engaging/slices/S-31-district-races/tasks.md) (map layers, EQ-map view;
P-7). [Step 32](../P-7-engaging/slices/S-32-races-followups/tasks.md) task 3 (the map's return marks from the layout) is in flight.

This pillar has been quiet since [step 1b](slices/S-1b-true-layout-artifacts/tasks.md): one slice, and map work since then rode inside other
pillars' steps.
