# 1 — Covered texture

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-281-Req-1](../requirements.md#s-281-req-1). Build step 278's covered texture: `covered(built, natural, cover, seed)` paints a natural picture over a built one through a seeded mask (dirt drifted onto tile, broken tiles), named `<set>_floor_covered_<ground>`, kind built; and give `wild_rim` a rock picture ([P-5-136](../../../OPEN.md#p-5-136)). Credit any pack picture as the library does.

## Done when
- [x] `covered` makes a tileable picture for every built floor set against dirt and rubble (a test: tileable edges, kind built, seeded and repeatable); `wild_rim` draws a rock picture (a test); the library and texture tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 278's design (follow-up 1); [docs/LESSONS.md](../../../../../LESSONS.md), the blend rule.

## Result
✔ 702962a8 · quick ✔ 4785 passed; gate and full: lead batch; full ✔ 6561 passed (lead batch `f69282ff`)
