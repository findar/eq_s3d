# Requirements — S-414 Clashing pairs moved together (roadmap step 414)

> **STATUS: roadmap step 414, ready.** Drafted 2026-12-11 at master `ff29ba11` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 413 lets the conflict pass (`_resolve_conflicts` in [`generators/layout.py`](../../../../../generators/layout.py)) move one link's doors or detour it before dropping it, in raced zones only. It still drops 205 links over seeds 1-160: mostly a stair in the way, a link that would cross another corridor to reach its room, or a tree edge swapped for a stand-in ([P-5-326](../../OPEN.md#p-5-326)); unraced zones keep the old drop-or-swap rule ([P-5-327](../../OPEN.md#p-5-327)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-414-req-1"></a>S-414-Req-1 | A clash keeps both of its links far more often: the conflict pass also moves both corridors of a clashing pair together (or moves a stair's route) before dropping one, and unraced zones take the same moves as raced ones, so dropped links fall well under step 413's 205 and every zone keeps more of its planned graph | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
