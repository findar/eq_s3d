# P-9 Engineering — decisions

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

Umbrella decision numbers link to the umbrella design's
[Decisions Made in This Revision](../../umbrella/design.md#decisions-made-in-this-revision).

## Umbrella decisions

| # | Decision | In short |
|---|---|---|
| [1](../../umbrella/design.md#decisions-made-in-this-revision) | Scope: the umbrella designs and builds the full target system | Replaced the "retroactive baseline" framing with pillars and milestones; the milestone delivery plan was later replaced by the numbered roadmap steps |
| [13](../../umbrella/design.md#decisions-made-in-this-revision) | Security hardening for sessions | Bind to loopback only, a tighter CORS list, an optional access token when not on loopback, session caps. The session parts lapsed with [umbrella decision 37](../../umbrella/design.md#decisions-made-in-this-revision) |

## Slice decisions

| Slice | Where |
|---|---|
| [M0](slices/S-M0-hygiene/tasks.md) | [`zone-generator-m0-hygiene/tasks.md`](slices/S-M0-hygiene/tasks.md), [`design.md`](slices/S-M0-hygiene/design.md) |
| [Step 28](slices/S-28-test-speed/tasks.md) | [`test-speed/archive.md`](slices/S-28-test-speed/archive.md) |
| Docs | [`project-docs/archive.md`](slices/S-project-docs/archive.md) ([project-docs decision 1](slices/S-project-docs/archive.md#decisions): the pillars; decision 2: the ID scheme) |

## Settled (don't relitigate)

- Tracker writes are single-writer and unconditional, solo or parallel.
- Don't push agent branches; push `master` after integration.
- Never start long-running processes from a blocking shell call.
- Don't add tests for their own sake; prefer fixing a root cause over loosening a test.
- Commit messages avoid the words the commit hook blocks ([lessons-learned](../../LESSONS.md#environment--tooling-windows--powershell)).
- The walk check (`analyzer/traverse.py`) stays one file. The re-architecture leaves it whole (["Not in this plan"](../../REARCHITECTURE.md#not-in-this-plan)), and the step 347 review's proposal to split it was turned down (2026-12-24, [step 347 decision 4](slices/S-347-design-review/archive.md#decisions)).
