# 3 — The counts

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-498-Req-5](../requirements.md#s-498-req-5): the measuring scripts behind [the first look's table of real faults](../../../../../acceptance/RESULTS-2026-12-25-blind.md#faults-that-are-real), as one module.

They are in `F:\Dev Projects\eq_s3d-scratch\evaldraw\faults\` (read, don't change), each with the output it gave as `out_<name>.txt`.

## Done when
- [ ] `analyzer/look_faults.py` counts, for one built zone and its spec: rooms with a bent laid floor or roof (`bent.py`), doorway floors in a wall's picture (`sills2.py`), doorways in laid walls with no frame (`frames.py`), breaks in the picture between upright faces of a cut (`lining.py`), laid roofs that would fit whole panels and don't start on a wall (`ceilfit.py`), carved panels that lose a side (`panels.py`), natural walls under a roof of another rock (`roofcol.py`), and boulders with upright sides and a flat top (`boulders.py`).
- [ ] `python scripts/blind_look.py count --name <run>` prints one row a theme and a total, over the zones that run built, in under 90 s.
- [ ] On the zones of the first look (`F:\Dev Projects\eq_s3d-scratch\evaldraw\base\`) every count equals the one in the `out_*.txt` files; any that doesn't is explained in the commit body.
- [ ] Lint exits 0; `python scripts/check_parts.py` passes. Quick tier under the lock.

## Pitfalls
- This is a count for people to read, not a gate: it refuses no build. The rules that must hold have their own tests in steps 489, 493 and 494.
- The scripts were written in a hurry: say what a number means in its function's docstring.

## Result
