# Requirements — S-56 Generate speed (roadmap step 56)

> **STATUS: roadmap step 56, done 2026-11-30.** Drafted 2026-11-30 at master `a685ca5` by the lead, on the user, 2026-11-30: "Ok continue doing work".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Three speed items: [P-9-19](../../OPEN.md#p-9-19) with decor off, writing the map files (`_write_map_artifacts`) is 57% of generate time; [P-9-24](../../OPEN.md#p-9-24) TER readers outside the gate still build per-vertex objects (~0.25 s on a giant outdoor dungeon); [P-9-25](../../OPEN.md#p-9-25) an outdoor dungeon's gate checks the Props a second time (od6 37.6 s against a no-cut base of 26.3 s).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-56-req-1"></a>S-56-Req-1 | Writing the map files costs a small share of a decor-off generate; the files are unchanged | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
| <a id="s-56-req-2"></a>S-56-Req-2 | No reader of a parsed TER builds per-vertex objects; an outdoor dungeon's gate checks its Props once | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
