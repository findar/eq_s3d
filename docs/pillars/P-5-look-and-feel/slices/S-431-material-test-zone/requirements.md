# Requirements — S-431 Material test zone (roadmap step 431)

> **STATUS: roadmap step 431, ready.** Drafted 2026-12-12 at master `efc16ec7` by the lead, on the user, 2026-12-12: "liquids test is good, we probably will need one for also testing how other textures we add look and feel".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The user, 2026-12-12, on step 424's liquid test zone: "liquids test is good, we probably will need one for also testing how other textures we add look and feel". Today a material (a wall, floor, ceiling or doorway texture, from `generators/textures/library.py` and the theme rules in `rules/`) shows only where some seed and theme happens to use it, so judging a new texture means hunting for a build. Step 424 will build the liquid zone; this step builds the harness both share.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-431-req-1"></a>S-431-Req-1 | `scripts/material_test_zone.py` builds one walkable zone that shows every wall, floor, ceiling and doorway material the rules and texture library hold: a small room per theme (or per material set), each material on a wall, a floor patch and a ceiling at real scale, signed with its name, joined by a walkable path | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-431-req-2"></a>S-431-Req-2 | It exports the client files (`.eqg`, SQL, maps, `INSTALL.txt`) and a GLB the browser opens; a material added to the rules or library shows up with no code change, and a filter (`--theme`, `--material`) builds just a part | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-431-req-3"></a>S-431-Req-3 | The harness takes more kinds later: step 424's liquids plug in as basins and falls without rewriting it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
