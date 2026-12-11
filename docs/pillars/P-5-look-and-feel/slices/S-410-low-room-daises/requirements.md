# Requirements — S-410 Low room daises (roadmap step 410)

> **STATUS: roadmap step 410, ready.** Drafted 2026-12-10 at master `3758e2c2` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 407 laid full-size daises against a room's own wall, but low rooms (15 to 18 u) lose theirs: `_local_drop` and `_local_lift` read 16 u round the dais's box, so a dais beside a wall reads the wall's own ceiling fall as too little head room ([P-5-313](../../OPEN.md#p-5-313)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-410-req-1"></a>S-410-Req-1 | A low room's dais against a wall is judged by the head room over the dais itself, not the wall's ceiling fall beside it; low rooms keep a dais as often as taller rooms of the same style, and every dais keeps a player's head room | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
