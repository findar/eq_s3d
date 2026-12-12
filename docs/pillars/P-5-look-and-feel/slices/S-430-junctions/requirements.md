# Requirements — S-430 Corridor junctions (roadmap step 430)

> **STATUS: roadmap step 430, ready.** Drafted 2026-12-12 at master `efe0263d` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 422 cut the links the conflict pass drops from 239 to 213 over seeds 1-160, and 47 of those left are a link that would cross another corridor ([P-5-349](../../OPEN.md#p-5-349)). The box builder has no corridor-to-corridor joint, so the conflict pass (`generators/layout.py`) drops the link and the graph loses a loop. Hand-made dungeons join passages at T and cross junctions all the time.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-430-req-1"></a>S-430-Req-1 | A link that would cross another corridor on the same Level is built as a junction (a T or a cross where the two passages meet), not dropped, when the two corridors' floors meet within a step at the crossing | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-430-req-2"></a>S-430-Req-2 | A junction is walkable through every arm, shares one floor and one roof, and reads as a hand-cut crossing: no slivers, no doubled walls, no wall standing across a passage | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
