# Requirements — S-398 Shape templates (roadmap step 398)

> **STATUS: roadmap step 398, done 2026-12-10.** Drafted 2026-12-08 at master `58f115ca` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Stage B of step 394's shape path ([design, "Answers so far"](../S-394-race-homes/design.md#answers-so-far-2026-12-09); the user, 2026-12-09: "I want to ensure that lots of novel shapes work well", then "ok go with that"). Today a shape is code: `outline._score` orders the Cells by a per-shape formula (`if shape == "cut"`, `"cross"`, `"long"`, `"ell"`, else a circle) and a facet room cuts its corners by `FACET_CUTS`. Every new shape would add a branch there and in what reads it. This step makes a shape data: a template in the rules, a union of simple parts in the Box's own coordinates with minimum widths in H, whose distance field orders the Cells (voronoi, grid) and whose outline cuts the facet room. Today's five become five templates that draw what they draw now; step 396's contract holds them. New shapes (stage D) and picking them by room type (stage C) come later.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-398-req-1"></a>S-398-Req-1 | A room shape is a template in the rules (a union of parts: rectangles, ellipses, capsules, in the Box's unit coordinates, each with a minimum width in H), read and checked like the other rule files; the Outline's Cell order and the facet room's cuts come from the template, not a per-shape branch | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-398-req-2"></a>S-398-Req-2 | Today's five shapes as templates draw the rooms they draw now: room fixtures and goldens unchanged or every move named and small; step 396's contract finds no new breach and no more draws breaching than before | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
