# Requirements — S-57 Room tools (roadmap step 57)

> **STATUS: roadmap step 57, ready.** Drafted 2026-11-30 at master `a685ca5` by the lead, on the user, 2026-11-30: "Ok continue doing work".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md), [P-9 Engineering](../../../P-9-engineering/PLAN.md).

## Introduction

Tools for looking at one room or zone: [P-5-43](../../OPEN.md#p-5-43) `stage.py decor_stage` skips the build's cut drops and decor seeds; [P-5-29](../../OPEN.md#p-5-29) `scripts/decor_room.py` ignores Districts and the room view route takes one zone-wide `decor_layers`; [P-5-30](../../OPEN.md#p-5-30) Sites aren't in the room view; [P-7-51](../../../P-7-engaging/OPEN.md#p-7-51) the `draw-sites` schematic ignores `instead`; [P-9-13](../../../P-9-engineering/OPEN.md#p-9-13) the inspector has no side-elevation view.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-57-req-1"></a>S-57-Req-1 | A staged or viewed room shows what the build places there: its District's decor, its cut drops, its Sites | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
| <a id="s-57-req-2"></a>S-57-Req-2 | The schematic and inspector tools draw what's built: stand-ins, and a side view | [P-9-Req-8](../../../P-9-engineering/PLAN.md#p-9-req-8) |
