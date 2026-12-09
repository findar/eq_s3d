# 1 — The placement retry crash

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-66-Req-1](../requirements.md#s-66-req-1). Find where the retry gets infinity and fix that cause.

## Done when
- [x] Dragon 30-room moderate outdoor dungeons, seeds 1-40 (15 and 17 among them), all build and pass the gate (a test
      on 15 and 17); builds that didn't crash are byte-identical.
- [x] Quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 60 edits this file's Site points; touch only the retry.

## Result
✔ 931a79a · dragon 30 moderate seeds 1-40 all gated first try (38 byte-identical to base, 15 and 17 crashed there) · quick ✔ 3587 passed; full ✔ 5183 passed (lead batch `8a267e0`)
