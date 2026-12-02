# Requirements — S-113 Draw speed (roadmap step 113)

> **STATUS: roadmap step 113, done 2026-12-02.** Drafted 2026-11-30 at master `6805d998` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Two speed items: [P-9-36](../../OPEN.md#p-9-36) the dense trees still add 1.25 s at huge (Footprint clips 0.55 s, placement 0.3 s one draw at a time, the GLB node 0.25 s); [P-9-31](../../OPEN.md#p-9-31) a rough room still draws about 8 ms slower in the coarse and fine floor samples.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-113-req-1"></a>S-113-Req-1 | Trees and rough rooms cost less with identical output | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
