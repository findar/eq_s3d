# Requirements — S-483 Accepted art packs, shown on the site (roadmap step 483)

> **STATUS: roadmap step 483, opened 2026-12-23.**
> Serves: Priority 3; G-1, G-5
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

The owner's art pipeline paints pictures from this project's theme briefs, and the ones he accepts are committed under [`packs/`](../../../../../packs). The first is [`packs/painted_all/`](../../../../../packs/painted_all/SOURCE.md): 49 pictures, a `pack.toml`, a `ledger.json` and a `SOURCE.md`. No build reads it. A build reads the fixture pack alone unless the setting `EQ_S3D_PACKS` names folders, and the GitHub Pages site has no environment to set.

Three things are wrong with that:

- **Nobody can see the accepted art in a zone.** The pictures were accepted from contact sheets. How they read on walls, floors and ceilings, side by side, has not been looked at.
- **A picture can go stale without a word.** Each picture answers what its theme's brief asked on the day it was accepted. When a theme's material changes afterwards (a colour, a recipe, a layout), the picture no longer fits, and nothing says so.
- **Nobody can say how far the art has got.** There is no count of which materials of each theme have an accepted picture and which are still drawn by the generator.

The approach: accepted packs are **shown through a setting, now**, and become the default only when re-architecture phase 4d ends. So this step adds a way to ask for a committed pack by name (in a link, on the page, on the server, on the command line), a test that fails when a theme changed under an accepted picture, and a page on the site that counts, for one zone of every dungeon theme, the materials the pack draws.

**No default build changes in this step.** A build draws a committed pack only when asked. Unasked, every pinned build keeps its bytes: each task that touches code a build runs proves it with the fast corpus.

This step opens while more than 10 looks wait ([`GOALS.md`](../../../../../GOALS.md#priority-3)). It is opened on the owner's decision, recorded in [`HANDOFF.md`](../../../../../HANDOFF.md) under "For the owner" until it is in `GOALS.md`. It adds one look and no more.

It needs no new slot and no new layout number in [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json): a pack's pictures fill slots the sheet already has, and the step adds no kind of texture part.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-483-req-1"></a>S-483-Req-1 | A build draws the texture art of a committed pack only when the pack is asked for by name. Unasked, the packs a build reads are what they were, and every pinned build keeps its bytes | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-483-req-2"></a>S-483-Req-2 | An asked pack holds from the spec onward, not only for the pictures: a wall whose pack picture shows courses takes its carved band and panel, as it will when the pack is the default | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-483-req-3"></a>S-483-Req-3 | One name asks the same way everywhere: the link key `pack`, a control on the page, the `/api/generate` field `pack` and the flag `--pack`. The names offered are read from the `packs/` folder. A name that is not offered is refused, naming it. The choice is saved with the request, a reroll or an edit keeps it, and the answer names it | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
| <a id="s-483-req-4"></a>S-483-Req-4 | It works on the GitHub Pages site, which has no server: the pack is in the bundle, a change under `packs/` deploys the site, and the deploy's smoke run proves a build asked for the pack draws its pictures | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
| <a id="s-483-req-5"></a>S-483-Req-5 | A test fails, naming the picture, when a committed pack's ledger no longer agrees with the code: a theme asks something else of the picture than the ledger recorded, no theme asks for it, its file is not the one accepted, or the ledger and the manifest name different pictures. It samples a fixed number of plans a theme, written once. A failure is cleared by changing the pack, never the test | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-483-req-6"></a>S-483-Req-6 | For one zone of every dungeon theme, at a pinned seed, the generator says how many of the zone's materials an asked pack draws and names the ones it does not. The themes come from `ai.themes.themes()`; the count equals the built zone's own record | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-483-req-7"></a>S-483-Req-7 | A page on the site shows that count as one row a theme, each with a link that builds the zone with the pack | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
| <a id="s-483-req-8"></a>S-483-Req-8 | How a painted zone reads on the site gets one look in [`docs/acceptance/LOOKS.md`](../../../../acceptance/LOOKS.md) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Held files

This step needs none of the files another step holds. Checked on 2026-12-23 against [`AGENTS.md`](../../../../../AGENTS.md), "The re-architecture":

- Phase 5's (`generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/`, `generators/shapes/`): not needed.
- [Step 484](../../../P-9-engineering/slices/S-484-theme-list/tasks.md)'s (`ai/schema.py`, `tests/test_add_theme.py`, `tests/test_theme_files.py`, `tests/test_theme_list.py`, `tests/conftest.py`, `scripts/rule_feature_survey.py`, `scripts/sweep_themed_navigability.py`): not needed. The setting is a field of the request, beside `textures`, not a field of the plan, so `ai/schema.py` stays as it is. The new tests build their own zones and add nothing to `tests/conftest.py`.
- The liquids steps ([419](../S-419-painted-lava/tasks.md), [421](../S-421-painted-liquids/requirements.md), [424](../S-424-liquid-test-zone/tasks.md)) and the liquid textures: not touched. The pack holds no liquid.

While this step runs, only its tasks edit: `generators/builder.py` (the pack folders), `server/app.py` (the request's fields), `main.py` (the generate flags), `web/src/address.ts`, `web/vite.config.ts`, `scripts/pages_smoke.py` and `.github/workflows/pages.yml`. `generators/builder.py`, `server/app.py` and `main.py` are busy files: each task's change there is small and named in its card.

The art session updates [`packs/painted_all/`](../../../../../packs/painted_all/SOURCE.md) while this step runs (52 pictures, after the tomb ceiling's colour lands). No task here edits a picture, the manifest or the ledger.
