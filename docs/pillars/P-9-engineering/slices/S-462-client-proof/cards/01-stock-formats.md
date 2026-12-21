# 1 — The format gate compares with stock

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-462-Req-1](../requirements.md#s-462-req-1). Measure the versions and pixel formats stock `.eqg` files use, keep them as a table in the check, and compare every ZON, TER, MOD and DDS in the archive.

## Done when
- [ ] A test writes a build's ZON as version 2 and `check_eqg` fails it.
- [ ] The formats we write now pass, each named with a count of the stock files that use it (in the commit body).
- [ ] quick tier ✔; gate and full: lead batch.

## Pitfalls
- If a format we write is used by no stock file, stop and report: changing it is a separate `Behaviour:` commit.
- "Some stock file uses it" is not enough: in a sample of 129 stock archives, 28 ZONs were version 1 and one was version 2, the version that hid every object in the client. Version 2 always fails.
- Read the install only; never write there.

## Result
✔ `a944f9fb` · quick ✔ 6132 passed (7 failed, the same 7 on master `649e251c`); gate and full: lead batch
