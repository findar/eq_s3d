# 1 — PFS entry reads

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-64-Req-1](../requirements.md#s-64-req-1). Read an entry's blocks without slicing the rest of the archive (offsets or
a memoryview); time a 20 MB stock `.eqg` read before and after.

## Done when
- [x] Every entry of five stock `.eqg` files (named) reads byte-identical before and after (a test over one); the times
      in the commit.
- [x] Quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 5558eb5 · quick ✔ 3574 passed; gate and full: lead batch; full ✔ 5183 passed (lead batch `8a267e0`)
