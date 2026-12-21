# 2 — The equivalence corpus

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-461-Req-1](../requirements.md#s-461-req-1). Build it as [the plan](../../../../../REARCHITECTURE.md#1-the-equivalence-corpus) says: time the candidates, build each fast case three times and compare, fix or leave out what isn't stable, choose the lists, record. Start from `scripts/material_snapshot.py` and `tests/test_build_order.py`.

## Done when
- [x] `python scripts/equiv.py check --fast` passes twice in a row, in 5 minutes or less each, and prints its time against the recorded one.
- [x] `python scripts/heavy.py run -- python scripts/equiv.py check` (the full list) passes.
- [x] A test changes one recorded hash and `check` names the case and the entry; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Two `.eqg` writes differ in their footer: hash entries, not the file ([LESSONS](../../../../../LESSONS.md)).
- The process-wide importer and shell caches must not make a case depend on the order it runs in: check a case alone against the same case in the list.
- Put builds under a temp folder on F:, not in `output/`.
- The three client builds of [step 462](../../S-462-client-proof/tasks.md) are full-list cases; use its seeds.

## Result
✔ 0b0d13c9 · quick ✔ 6162 passed (7 failed, all already failing on master); gate and full: lead batch
