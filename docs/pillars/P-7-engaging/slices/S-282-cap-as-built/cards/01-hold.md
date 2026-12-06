# 1 — Hold the cap

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-282-Req-1](../requirements.md#s-282-req-1). Hold step 279's cap on the finished zone: a reroute takes the first clear route within the cap (as `_stair_in_cap` does), and a stair whose climb grows after the floors move is judged on its final climb; then retry step 276's patch (`s279_cap2_plus_patch.patch` in the lead's scratchpad) toward [P-7-112](../../../OPEN.md#p-7-112).

## Done when
- [x] Raced graph moderate 12 and 16, seeds 2001-2030: built breach stairs over the cap 6 to 0 (each named), breaches laid no fewer than 145 (every change named); with the patch, `test_district_races` goblin lengths hold or the patch stays out; the layout, breach and district race tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 279's archive; step 276's archive.

## Result
✔ 86955de8 · quick ✔ 4773 passed; layout-importing files in full ✔ 1939 passed; gate and full: lead batch; full ✔ 6561 passed (lead batch `f69282ff`)
