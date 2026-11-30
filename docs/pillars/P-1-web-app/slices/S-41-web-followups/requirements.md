# Requirements — S-41 Web follow-ups (roadmap step 41)

> **STATUS: roadmap step 41, done 2026-11-29.** Drafted 2026-11-29 at master `700654e` by the lead, one of three slices run in
> parallel sessions beside step 38. The user: "can we run multiple sessions at once to tackle these issues in parallel?  i want to maximize as much as possible". Task index: [`tasks.md`](tasks.md) (card format). Decisions:
> [`archive.md`](archive.md). Pillars: [P-1 Web app](../../PLAN.md).

## Introduction

Page-side items: [P-1-1](../../OPEN.md#p-1-1) (stale banner), [P-1-2](../../OPEN.md#p-1-2) (Controls cover the view), [P-1-4](../../OPEN.md#p-1-4) (hard-coded selects), [P-1-11](../../OPEN.md#p-1-11) (District numbering, raw Purposes), [P-1-18](../../OPEN.md#p-1-18) (no Element select) and [P-1-19](../../OPEN.md#p-1-19) (the planner's "bare").

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-41-req-1"></a>S-41-Req-1 | The stale-code banner fires only when the server's source changed, never covers the Controls, and can be dismissed | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
| <a id="s-41-req-2"></a>S-41-Req-2 | The Controls' lists come from the server (`/api/controls`), include an Element select, and never cover the 3D view | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
| <a id="s-41-req-3"></a>S-41-Req-3 | Districts and Purposes read the same on the page and in warnings, in plain words; "bare" means no decor | [P-1-Req-1](../../PLAN.md#p-1-req-1) |
