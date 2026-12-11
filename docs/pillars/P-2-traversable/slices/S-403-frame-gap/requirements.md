# Requirements — S-403 Frame gap (roadmap step 403)

> **STATUS: roadmap step 403, done 2026-12-10.** Drafted 2026-12-08 at master `bdf80ab7` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-2 Traversable](../../PLAN.md).

## Introduction

Seven of 200 home-theme draws (seeds 1-20, moderate, 12 rooms; four before step 401) fail the walk gate once with "no floor through the frame" ([P-2-129](../../OPEN.md#p-2-129), [P-2-128](../../OPEN.md#p-2-128)). A room's Outline vertices are rounded to `PLACES` and a Transition's to 3 decimals, while the corridor's end floor is cut at the exact wall plane, so a gap of about 3e-4 u opens where the gate samples (ogre 9 corr_8: room floor edge -274.87399, corridor -274.87433). The pipeline retries such a draw, so each costs a whole extra attempt. Step 401 tried rounding the corridor's cut to match and broke about 50 exact-plane floor joins, so the fix is at the rounding's source.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-403-req-1"></a>S-403-Req-1 | A room's floor edge, its doorway's Transition and its corridor's end floor meet on the same plane to the bit at every door, so no draw fails the walk gate with "no floor through the frame" | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
