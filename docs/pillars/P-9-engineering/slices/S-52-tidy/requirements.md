# Requirements — S-52 Terrain read and doc tidy (roadmap step 52)

> **STATUS: roadmap step 52, done 2026-11-30.** Drafted 2026-11-30 at master `a6fb799` by the lead, on the user, 2026-11-30: "continue on, let's aim to get as much done as possible".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Three engineering items: [P-9-17](../../OPEN.md#p-9-17) `core/ter.py` makes a Python object per vertex (~0.7 s of a giant outdoor-dungeon generate); [P-9-6](../../OPEN.md#p-9-6) stale "no `slow` marker" comments in `tests/test_properties_layout.py`; [P-9-14](../../OPEN.md#p-9-14) ZG-Req-33 (the `cave` Purpose) is cited but never written in the umbrella requirements.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-52-req-1"></a>S-52-Req-1 | Terrain files are read with whole-array numpy, not a Python object per vertex; every reader round-trips as before | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
| <a id="s-52-req-2"></a>S-52-Req-2 | Test comments say what the tiers are now | [P-9-Req-8](../../PLAN.md#p-9-req-8) |
| <a id="s-52-req-3"></a>S-52-Req-3 | ZG-Req-33 is written in the umbrella requirements and its traceability table | [P-5-Req-4](../../../P-5-look-and-feel/PLAN.md#p-5-req-4) |
