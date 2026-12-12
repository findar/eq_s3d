# Requirements — S-424 Liquid test zone and liquid rules (roadmap step 424)

> **STATUS: roadmap step 424, queued until step 421 closes.** Drafted 2026-12-11 at master `89c194fb` by the lead, on the user, 2026-12-11: "it would be nice to have a test zone for all of the liquids once that is in place, so consider what we would need to do that as well as how we can incorporate rules for each new liquid type".
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

Step 421 ([painted liquids](../S-421-painted-liquids/requirements.md)) paints 23 liquids, each with a pool and a fall form. Each liquid's look is a Python spec in `generators/textures/painters/liquids.py`, and which liquid a zone gets is two Python tables in `generators/liquid_looks.py`. The geometry knows only water, slime and lava. Adding a liquid means editing three Python files, and seeing one means finding a seed and theme that uses it. This step makes a liquid one rule entry, and builds one zone that shows every liquid the rules hold.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-424-req-1"></a>S-424-Req-1 | Every liquid is a rule entry in `rules/liquids/`: its look (ramp, web, timings, effects, clarity), what it does to a player (its region: swim, damage, none), and where it appears (themes, zone types). The painter and the zone picker read the rules, a new liquid is one entry, and a bad entry fails with a message naming it (the [step 417](../../../P-1-web-app/slices/S-417-rule-editor/tasks.md) rule editor shows it) | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-424-req-2"></a>S-424-Req-2 | `scripts/liquid_test_zone.py` builds one zone with every liquid the rules hold: a basin and a fall per liquid, each signed with its name, joined by a walkable path. It exports the client files (`.eqg`, SQL, maps, `INSTALL.txt`) and a GLB the browser opens. A liquid added to the rules shows up in the zone with no code change | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
