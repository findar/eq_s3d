# Requirements — S-415 Every hub hall a hub (roadmap step 415)

> **STATUS: roadmap step 415, done 2026-12-11.** Drafted 2026-12-11 at master `ff29ba11` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 411's topology rules grow a raced zone's great hall as a hub, but in about one zone in ten the hall still has one or two links (the rule found no room to grow), or another huge room is drawn bigger than the hub ([P-5-324](../../OPEN.md#p-5-324)). The rules are in [`rules/topology/`](../../../../../rules/topology/) and the rewriter in [`generators/topology/`](../../../../../generators/topology/).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-415-req-1"></a>S-415-Req-1 | A raced zone's great hall is its hub in nearly every zone: at least three links in 19 zones of 20, and no other room drawn bigger than it, with link fidelity and the walk gate no worse | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
