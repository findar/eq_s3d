# Requirements — S-264 Door rows (roadmap step 264)

> **STATUS: roadmap step 264, done 2026-12-05.** Drafted 2026-12-05 at master `a00a752e` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-3 RoF2 and EQEmu](../../PLAN.md).

## Introduction

Door cuts (step 263) left [P-3-20](../../OPEN.md#p-3-20): the SQL door rows (`sqlexport.corridor_openings`) still centre a doorway on the route leg's line, not on the built line's crossing step 263 cuts, so a door row can stand up to 7.5 u off its opening (warren dragon seed 139951793 corr_1).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-264-req-1"></a>S-264-Req-1 | Every SQL door row stands centred in the opening the mesh cuts | [P-3-Req-3](../../PLAN.md#p-3-req-3) |
