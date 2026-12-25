# Requirements — S-490 True trackers (roadmap step 490)

> **STATUS: roadmap step 490, opened 2026-12-25.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

The trackers say things that aren't so, and a worker who trusts them wastes a session. Checked against the code on 2026-12-24, on master `901adad1`:

- [`scripts/task_status.py`](../../../../../scripts/task_status.py) called 8 agent tasks READY. One could be started. Of the others, three were closes for the lead, two waited on a held file (said only in the card's prose), one was already done, one was being worked on, and one belonged to another session.
- It read `Depends: step 421 closed` as "task 421", so that task can never be ready.
- [`OPEN.md`](../../../../../OPEN.md) called 42 items in flight. 38 of them named only steps that are finished, and several of those are fixed.
- [`ROADMAP.md`](../../../../../ROADMAP.md) "In flight" named 41 steps. 35 were done, and six live ones were missing.

The approach: the tool reads what an entry says and shows only what can be started, its check fails on a row that can't be true, and the rows are settled once, by hand, against the code.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-490-req-1"></a>S-490-Req-1 | A task shown as READY can be started by a worker who has only its card. A task for the lead, one that waits on something outside its slice, and one whose files are held are each shown as that | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-490-req-2"></a>S-490-Req-2 | The check fails when an item or a roadmap line is "in flight" on steps that have no open task, and when a `Depends` names nothing that exists | [P-9-Req-11](../../PLAN.md#p-9-req-11) |
| <a id="s-490-req-3"></a>S-490-Req-3 | Every item called in flight today is settled against the code: fixed, still open, or in flight under a live step | [P-9-Req-11](../../PLAN.md#p-9-req-11) |

## Not in this step

- New trackers, or a different format for the old ones.
- Rewriting closed slices' files. Only slices with open tasks are checked for what their entries say.
- [`GOALS.md`](../../../../../GOALS.md): the owner's.

## Held files

None.
