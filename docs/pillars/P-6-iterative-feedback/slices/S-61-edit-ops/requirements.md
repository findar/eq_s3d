# Requirements — S-61 More edit ops (roadmap step 61)

> **STATUS: roadmap step 61, ready.** Drafted 2026-11-30 at master `ce05e84` by the lead, on the user, 2026-11-30: "Keep on going".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-6 Iterative feedback](../../PLAN.md).

## Introduction

[P-6-1](../../OPEN.md#p-6-1): six edit ops answer "not yet supported". This step does the three that change a zone without adding or removing a room: `set_verticality`, `add_region`, `remove_region`. `set_topology` stays open: the plan has no topology control to set and the layout no loop control to obey (the lead, 2026-11-30; [archive](archive.md) decision 2). `add_room` and `remove_room` (and [P-6-5](../../OPEN.md#p-6-5), stale District `room_ids` after removing rooms) stay open too.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-61-req-1"></a>S-61-Req-1 | `set_verticality`, `add_region` and `remove_region` apply to the current zone through the rebuild | [P-6-Req-1](../../PLAN.md#p-6-req-1) |
| <a id="s-61-req-2"></a>S-61-Req-2 | Each changes only what it names; one that fails is not applied and says why | [P-6-Req-2](../../PLAN.md#p-6-req-2) |
