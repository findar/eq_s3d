# Requirements — S-68 Speed and flakes (roadmap step 68)

> **STATUS: roadmap step 68, done 2026-12-01.** Drafted 2026-11-30 at master `d39b762` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Three engineering items: [P-9-28](../../OPEN.md#p-9-28) outdoor graph Draws 15% slower since step 38's landings (worst 26 to 95 s at seed 1019623287); [P-9-29](../../OPEN.md#p-9-29) `analyzer/zonelist.py` copies each archive's tail; [P-9-30](../../OPEN.md#p-9-30) `test_two_rebuilds_at_once_take_two_numbers` may time out under load.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-68-req-1"></a>S-68-Req-1 | Outdoor graph Draws take no longer than before step 38's landings, with the same plans where no landing moved a Site | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-68-req-2"></a>S-68-Req-2 | The zone list reads names in place, and no test depends on machine load | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
