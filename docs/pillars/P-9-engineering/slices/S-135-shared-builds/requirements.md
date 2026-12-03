# Requirements — S-135 Shared builds (roadmap step 135)

> **STATUS: roadmap step 135, done 2026-12-03.** Drafted 2026-12-02 at master `b67e041` by the lead, on the user, 2026-12-02: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

The user, 2026-12-02: "when we build tests do we evaluate what tests can reuse the same generated resource ?  I am concerned that we generate entirely new resources to test against unnecessarily". Step 28 measured repeated builds at about 2 % of the full run (2026-11-25); about 100 steps of tests have landed since, many building their own pinned zone.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-135-req-1"></a>S-135-Req-1 | A zone two tests build the same way is built once per run, with every test's result unchanged | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
| <a id="s-135-req-2"></a>S-135-Req-2 | A new test reuses a shared build where one fits | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
