# Requirements — S-122 Build speed (roadmap step 122)

> **STATUS: roadmap step 122, done 2026-12-02.** Drafted 2026-11-30 at master `29e7398a` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Two speed items: [P-9-37](../../OPEN.md#p-9-37) dense trees still add about 1.5 s at huge (coverage's pair building and inside-solids, per-tree placement Python); [P-9-9](../../OPEN.md#p-9-9) rough 30-room builds were about 32 s with the gate's seam test the slowest step: re-measure and cut.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-122-req-1"></a>S-122-Req-1 | Trees and rough builds cost less with identical output | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
