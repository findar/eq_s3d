# Requirements — S-362 Plan speed (roadmap step 362)

> **STATUS: roadmap step 362, done 2026-12-09.** Drafted 2026-12-08 at master `4a8e44b3` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Step 353 sped up the Map's label search and found the next largest build stage: `plan_to_spec` takes 11-47 s on raced seeds 2001, 2002 and 2005, before step 346 and after ([P-9-82](../../OPEN.md#p-9-82)). Builds under about five minutes are acceptable, but the web loop should stay snappy.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-362-req-1"></a>S-362-Req-1 | A raced (intrusion) plan becomes a ZoneSpec in a few seconds on any seed, with the same spec as before | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
