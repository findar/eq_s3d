# Requirements — S-416 Unraced clashes moved, not dropped (roadmap step 416)

> **STATUS: roadmap step 416, done 2026-12-11.** Drafted 2026-12-11 at master `3c1c2fbc` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Steps 413 and 414 let a raced zone's conflict pass (`_resolve_conflicts` in [`generators/layout.py`](../../../../../generators/layout.py)) move a clashing link's doors, detour it, or move both links of a pair before dropping one. Unraced zones keep the old drop-or-swap rule. Turned on for them, the moves cut their conflict drops 332 to 89 over seeds 1-160 (cave fidelity .9444 to .9691), but 22 quick-tier tests pinned on unraced clashes and the `fortress_classic` room fixture move ([P-5-333](../../OPEN.md#p-5-333)). Lead ruling, 2026-12-11: facing rooms keep their straight corridor; a door move comes before a U-route, which is only for a clash no straight or moved route clears.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-416-req-1"></a>S-416-Req-1 | Unraced zones keep far more of their planned links: the conflict pass moves their clashing links as it does a raced zone's, facing rooms keep a straight corridor where one fits, and every test that moves is re-pinned with proof or shown a real change | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
