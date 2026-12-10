# 1 — Measure and propose

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-390-Req-1](../requirements.md#s-390-req-1). Measure our room graphs over a sweep (classic and graph layouts, each topology, raced and District builds): rooms, loops, dead ends, longest path from the entrance, branching, Levels and how often the way changes Level, District crossings, drops and returns. Measure the same of stock Classic to PoP dungeons from what can be read: their maps (`maps/*.txt` in the RoF2 install) and the zones' meshes, or a careful hand count from maps for a few named zones (Befallen, Lower Guk, Sol A, Najena, Mistmoore, Crushbone, Kedge, Sebilis), saying which. Then write `design.md`: what stock does that ours doesn't, what ours does that stock doesn't, and a ranked list of proposals (size, risk, what each changes), placing step 372's room types among them, plus the open questions for the user.

## Done when
- [x] `design.md` holds the measures (ours and stock, with how each was got), the differences, the ranked proposals and the open questions; `python scripts/check_links.py` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [`docs/RESEARCH.md`](../../../../../RESEARCH.md) "What real EQ dungeons actually are" and "In-client EQ map files"; step 347's design review for the format; step 372's design.

## Result
✔ 56da6557 · quick ✔ 5226 passed; gate and full: lead batch; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
