# Requirements — S-353 Label speed (roadmap step 353)

> **STATUS: roadmap step 353, done 2026-12-08.** Drafted 2026-12-08 at master `df5af516` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

Step 346 (entryways) slowed builds: raced seeds 2001-2010 went from 96 s to 173 s summed, plain seeds 1-40 from 86 s to 121 s. One cause is known: the Map's District label search (`mapview._free_spot`) took 17 s on raced seed 2003, as the entryway crowds District 1's label and the 1 px search walks a 444-point outline ([P-7-152](../../OPEN.md#p-7-152)). The P-1 north star: keep the web loop snappy.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-353-req-1"></a>S-353-Req-1 | Entryway builds cost no more than the entryway's own geometry: the Map's label search is fast whatever crowds it | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
