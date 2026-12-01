# Requirements — S-93 Outdoor edits (roadmap step 93)

> **STATUS: roadmap step 93, ready.** Drafted 2026-11-30 at master `54ca9d8` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-6 Iterative feedback](../../PLAN.md).

## Introduction

Edit gaps: [P-6-11](../../OPEN.md#p-6-11) outdoor dungeons refuse `set_topology`; [P-6-14](../../OPEN.md#p-6-14) outdoor zones refuse room edits; [P-6-15](../../OPEN.md#p-6-15) depths and drop labels go stale after a removal.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-93-req-1"></a>S-93-Req-1 | `set_topology`, `add_room` and `remove_room` apply to an outdoor dungeon's rooms | [P-6-Req-1](../../PLAN.md#p-6-req-1) |
| <a id="s-93-req-2"></a>S-93-Req-2 | After a removal every room's depth and every drop label is true | [P-6-Req-1](../../PLAN.md#p-6-req-1) |
