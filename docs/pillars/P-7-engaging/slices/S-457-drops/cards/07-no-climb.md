# 7 — A drop never climbs to its lip

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-457-Req-2](../requirements.md#s-457-req-2). A drop's height may run up to the floors' difference plus the corridor's grade (`layout._drop_fits`: `hi = d0 + cap`), so the corridor climbs from the upper room to the lip and falls back past where it started. On the map check of 457.2 (linear, seed 5), two of the three drops join rooms on one floor (`corr_10`, `corr_12`: 0.0 u apart, 8.4 u drops): a short ramp up, then a fall to the same height, which reads as a trick, not a fall. Over seeds 0-39 at 16 rooms, 59 of 68 `linear` drops and 13 of 14 plain ones have a floor gap under their drop.

Make every drop fall: the corridor runs level or down from the upper room to the lip, and the fall is at least the floor gap's share of the drop it was given. Either fit only where the floors already part by the drop, or let the drop lower its lower room (inside `_assign_elevation`/`_relax_elevation`'s grade bounds), so the share of dropping links stays near what it is. Say in the commit which, and why.

## Done when
- [ ] A new check in `tests/test_graph_drops.py`: over seeds 0-39 at 16 and 30 rooms, plain and `linear`, no drop corridor rises above its upper room's floor (count 0); `python -m pytest tests/test_drops.py tests/test_graph_drops.py -q` green, but for the other session's known no-tag delve and tomb.
- [ ] The share of dropping links per base set before and after in the commit body; `linear` stays within 0.08 to 0.14 at 16 and 30 rooms (task 2's band).
- [ ] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md): "Bound elevation by the corridor run". Bar raiser as task 2.
- Look 457's seeds and rooms will move: re-point them in the running look list ([`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md), step 457), first seed upward from the old one that has the case.

## Result
✔ ce40bd12 · test_drops + test_graph_drops 59 passed, 10 xfailed (2 known: no-tag delve, tomb) · linear 0.112 / 0.097, climbs 0 · quick ✔ 6135 passed; gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
