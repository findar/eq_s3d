# Requirements — S-492 Test runs that mean something (roadmap step 492)

> **STATUS: done 2026-12-30 (roadmap step 492, opened 2026-12-25).**
> Serves: Priority 0; G-2, G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

A red test run rarely means a fault, so red runs get explained away, and a real fault can hide among them. Measured on 2026-12-24, from the runs' own output:

- All 42 full runs since 2026-12-16 ended with a failure.
- The last 35 held the machine for 43 hours in one week. 34 of them left 320 failures to read: 190 were records nobody had renewed, 34 a time limit, 17 a fault in the test, 11 memory, 26 never explained, and 42 a real fault in the generator, 23 of those just two faults failing again and again.
- A full run alone found five real faults. One was plain to see: giant fortresses that lost rooms.
- One real fault was written off as a busy machine, because it "passed alone" ([P-5-421](../../../P-5-look-and-feel/OPEN.md#p-5-421)). The random-draw tests draw other values when run alone: the library adds the constants of whatever modules the process has loaded. So "passes alone" clears nothing there.
- Slices were closed on such runs after the failures passed alone, which the rules don't allow.
- GitHub's machines, free for a public repository, run only the quick tier: 2,435 `slow` and `gate` tests and the corpus never run there.
- The corpus records whatever a build gives. One case is there for a one-way drop it no longer has, another for a refusal by the walk gate that no longer happens, and nothing noticed.

The approach: what depends on the machine's speed runs apart and alone; a random-draw test draws the same values in every run; every run is written down with its commit; the whole suite runs on GitHub every night in parts; and a corpus case fails when it loses what it is there for.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-492-req-1"></a>S-492-Req-1 | No test that can fail because the machine is busy runs beside others. Each still runs, alone, in the tier it belongs to | [P-9-Req-8](../../PLAN.md#p-9-req-8) |
| <a id="s-492-req-2"></a>S-492-Req-2 | A tier is one command. It leaves one line saying the commit, the tier, the counts, the failures, and whether the checkout changed while it ran | [P-9-Req-8](../../PLAN.md#p-9-req-8) |
| <a id="s-492-req-3"></a>S-492-Req-3 | The full suite and the fast corpus run on GitHub every night and when the lead asks, in parts, with one verdict that can be read without signing in | [P-9-Req-10](../../PLAN.md#p-9-req-10) |
| <a id="s-492-req-4"></a>S-492-Req-4 | Each corpus case says what it is there for, and recording it or checking it fails when the build doesn't hold that. A build its gates refuse is recorded only where the case says so | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-492-req-5"></a>S-492-Req-5 | A random-draw test draws the same values whatever else its process has loaded, so a failure in a full run is the same failure alone | [P-9-Req-8](../../PLAN.md#p-9-req-8) |
| <a id="s-492-req-6"></a>S-492-Req-6 | Runs get the machine in the order they asked. Two runs of at most four processes share it; a larger one has it alone | [P-9-Req-8](../../PLAN.md#p-9-req-8) |

## Not in this step

- Fewer tests, or a looser limit on any of them.
- The tests that need an EverQuest install on GitHub: they skip there and are listed, and the lead runs those here.
- The room fixtures (`scripts/record_rooms.py`): they already say what they must cover.

## Held files

None.
