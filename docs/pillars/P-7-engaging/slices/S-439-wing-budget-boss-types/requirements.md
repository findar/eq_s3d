# Requirements — S-439 Wing budget and boss types (roadmap step 439)

> **STATUS: roadmap step 439, done 2026-12-17.** Drafted 2026-12-16 at master `9387f897` by the lead.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

Two gaps step 436's wing layers left in the graph layer. A wing layer drawn first in a stage takes rooms from the base set's side rules: a fortress's garrison wing takes 4 of the Side rooms stage's 5-9 rooms, so the base side rules lose about a quarter of their draws, the loop rule a third, and a great hall shows in 32 of 900 grown giant fortresses against 110 before ([P-7-186](../../OPEN.md#p-7-186)). And nothing stops a [[purpose]] entry from naming a boss room type for a room that isn't the deep one, which is how the treasury wing made dead-end vaults and broke step 62's one boss type per District ([P-7-187](../../OPEN.md#p-7-187)). The approach: give a wing its own share of the room budget on top of the stage's, so the base rules keep their draws; and have the rule loader refuse a purpose entry that gives a climax type to any kind but the deep one.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-439-req-1"></a>S-439-Req-1 | A wing doesn't crowd out the base rooms: a stage that grows a wing keeps its base rules' draws (side rooms, loops, a great hall) about where they were before wings | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-439-req-2"></a>S-439-Req-2 | The rule loader refuses a [[purpose]] entry that names a climax (boss) room type for a kind other than the deep one, with an error that names the entry | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
