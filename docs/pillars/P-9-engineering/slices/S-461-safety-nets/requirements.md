# Requirements — S-461 Safety nets (roadmap step 461)

> **STATUS: roadmap step 461, done 2026-12-21.** Opened 2026-12-21 at master `f67a3870` by the lead.
> Serves: Priority 0; G-2, G-4
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

[Phase 1](../../../../REARCHITECTURE.md#phase-1-safety-nets) of the re-architecture. Later phases move code without changing what it builds. This step makes the proofs they rest on: a recorded set of builds, a map of which module belongs to which part, a commit check and checks that run on every push. No generator code moves here.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-461-req-1"></a>S-461-Req-1 | `scripts/equiv.py record` and `check` prove that a set of pinned builds comes out the same, entry by entry; the fast list runs in 5 minutes or less in one process | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-461-req-2"></a>S-461-Req-2 | Every module of `core`, `generators`, `analyzer`, `ai` and `server` has a named part, and a checker fails on an import that breaks the part table and isn't on the recorded list | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-461-req-3"></a>S-461-Req-3 | A commit that changes `tests/fixtures/equiv/` without a `Behaviour:` subject is rejected, by a hook and over a commit range | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-461-req-4"></a>S-461-Req-4 | The first-attempt gate pass rate and generate time per zone type are measured again | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-461-req-5"></a>S-461-Req-5 | The quick tier, the import checker, a linter and a type check on `core` run on every push with no EverQuest install | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
