# Requirements — S-458 Stock-sized dungeons (roadmap step 458)

> **STATUS: roadmap step 458, done 2026-12-23.** Drafted 2026-12-18 at master `cf256b68` by the lead.
> Serves: Priority 1; G-1, G-3
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

[Step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 5. Stock dungeons run
20 to 30 rooms and up to 77; ours cap at 30 and default to 5 (the page) or 5 to 14 (the rule
planner's sizes). The owner's answer ([step 390 decision 3](../S-390-layout-review/archive.md#decisions),
its answer 1): raise the cap past 30, after a timing run. The timing run is done
([design](design.md#the-timing-run)): every zone type builds and passes the walk gate at 60 rooms,
the slowest in under two minutes, so the cap goes to 60.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-458-req-1"></a>S-458-Req-1 | A zone takes 1 to 60 rooms by every way in: the controls, the CLI's `--rooms`, a prompt's number, the LLM planner's schema and the page ([design](design.md#the-cap)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-458-req-2"></a>S-458-Req-2 | The quality meter bounds zones of 31 to 60 rooms by bands drawn from the generator's own Draws, as it does below 31 ([design](design.md#quality-bands-past-30)) | [P-7-Req-4](../../PLAN.md#p-7-req-4) |
| <a id="s-458-req-3"></a>S-458-Req-3 | A dungeon left to its defaults is stock-sized: the rule planner's sizes draw about 16 (medium), 24 (large) and 40 (huge) rooms, and the page starts at 16 ([design](design.md#stock-sized-defaults)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
