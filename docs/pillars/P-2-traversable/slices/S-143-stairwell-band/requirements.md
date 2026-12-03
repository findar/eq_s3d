# Requirements — S-143 Stairwell band (roadmap step 143)

> **STATUS: roadmap step 143, done 2026-12-03.** Drafted 2026-12-03 at master `739a4cf` by the lead, on the user, 2026-12-03: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-2 Traversable](../../PLAN.md).

## Introduction

Column count (step 136) found: `LayoutGenerator._stairwell_clear` reuses `zlo`/`zhi` inside its loop over corridors, so a water column's check against its own legs uses the previous corridor's height band, not its own.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-143-req-1"></a>S-143-Req-1 | A water column's stairwell is checked against its own legs at its own height band | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
