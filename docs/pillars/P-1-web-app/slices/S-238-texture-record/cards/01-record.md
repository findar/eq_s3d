# 1 — Record the draw

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-238-Req-1](../requirements.md#s-238-req-1). Name in the build's answer and readout the mode that drew it (the env override shown when it won), and save the CLI's choice beside its sidecar.

## Done when
- [x] A build under the env override reads the drawn mode in the readout; a CLI build records its choice; `tests/test_texture_control.py` in full; `cd web; npx vite build`.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 229's archive has the answer field and the readout row.

## Result
✔ 521cc6c0 · test_texture_control 17 passed; quick ✔ 4373 passed; gate and full: lead batch; full ✔ 6119 passed (lead batch `2c4d21f8`)
