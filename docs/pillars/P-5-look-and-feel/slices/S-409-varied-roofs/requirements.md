# Requirements — S-409 Varied roofs (roadmap step 409)

> **STATUS: roadmap step 409, ready.** Drafted 2026-12-10 at master `3758e2c2` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 406 gave each race a roof profile, but the varied roofs fall short of stock's ceiling spread (gnoll 0.39, froglok 0.34, sarnak 0.28 against stock's 0.46, 0.51 and 0.69): about a third of froglok and sarnak rooms are built Box rooms with no Outline relief, and `MIN_HEAD_H` caps the fall in low rooms ([P-5-311](../../OPEN.md#p-5-311)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-409-req-1"></a>S-409-Req-1 | A race with a varied roof reaches its stock ceiling spread within step 406's tolerance: Box rooms of that race get a varied ceiling too, and low rooms vary their roof without dropping under the head room a player needs | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
