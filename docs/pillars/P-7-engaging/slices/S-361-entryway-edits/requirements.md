# Requirements — S-361 Entryway edits (roadmap step 361)

> **STATUS: roadmap step 361, done 2026-12-09.** Drafted 2026-12-08 at master `0e08928b` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

Step 346 added an entryway at the zone-in. Edits that move or resize the entrance room carry it along (resize does), but `add_room`'s median-run counts and the other edit tools don't know the entryway ([P-7-150](../../OPEN.md#p-7-150)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-361-req-1"></a>S-361-Req-1 | Every edit tool keeps the entryway joined to its entrance room and out of the counts it takes for ordinary rooms; an edit never leaves an entryway floating or cut off | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
