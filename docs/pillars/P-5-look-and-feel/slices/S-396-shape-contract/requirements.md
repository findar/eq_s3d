# Requirements — S-396 Shape contract (roadmap step 396)

> **STATUS: roadmap step 396, done 2026-12-10.** Drafted 2026-12-08 at master `984ba57d` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Stage A of step 394's shape path ([design, "Answers so far"](../S-394-race-homes/design.md#answers-so-far-2026-12-09); the user, 2026-12-09: "I want to ensure that lots of novel shapes work well", then "ok go with that"). Before any new shape exists, one contract says what every room Outline must hold, and a property test runs it over today's five shapes (blob, long, cut, ell, cross) in all three complexes (voronoi, grid, facet), over Box sizes, race heights and door sets. New shapes (stages B-D) are done when they pass it, not when they pass a look. This step changes no geometry: it writes the contract and the test, and files what today's shapes fail.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-396-req-1"></a>S-396-Req-1 | One contract for a room's Outline, checked by a property test over today's shapes, complexes, Box sizes, race heights and door sets: walkable floor, every door reaches the main floor, no lip beside a door, no sliver, narrowest floor at least corridor width plus clearance, floor at least its fill share of the Box | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
