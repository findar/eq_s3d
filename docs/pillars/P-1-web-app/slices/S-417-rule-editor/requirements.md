# Requirements — S-417 Rule editor (roadmap step 417)

> **STATUS: roadmap step 417, ready.** Drafted 2026-12-11 at master `eca8de67` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-1 Web app and controls](../../PLAN.md).

## Introduction

The recipes and rules that drive a build live in TOML files under [`rules/`](../../../../../rules) (room recipes in `rules/rooms/layouts.toml`, decor, doors, walls, shapes, sites, topology). Each loader already checks its file strictly on load and names the allowed values when a key or type is wrong (for example `load_layouts` in [`generators/room_layouts.py`](../../../../../generators/room_layouts.py), `ruleset.py`'s checker in [`generators/topology/`](../../../../../generators/topology)), but those allowed lists live only in code, so writing a recipe means reading the loader. The user, 2026-12-11: "one thing that would be nice tool wise is a simple ui to generate those with types that aligns with what we have. this is not a high priority but if it would improve reliability or development we should try and prioritize it appropriately".

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-417-req-1"></a>S-417-Req-1 | A rule file can be written in the browser from typed choices: every field, room type, kind, race, theme and condition offered comes from the same allowed list its loader checks, so the editor and the loader never disagree; a file is checked by its own loader before it is saved, and the page can build a zone with the edited file to preview it | [P-1-Req-2](../../PLAN.md#p-1-req-2) |
