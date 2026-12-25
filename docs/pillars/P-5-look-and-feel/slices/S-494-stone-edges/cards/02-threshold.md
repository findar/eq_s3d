# 2 — A threshold, not a strip of wall

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-494-Req-2](../requirements.md#s-494-req-2), by [the design](../design.md#2-a-strip-of-wall-across-a-doorways-floor).

## Done when
- [ ] `sill_material` answers the doorway frame's material (`room.door_surround`) when its picture has a head strip, and None otherwise. What it no longer needs goes, `register_sill`'s second use with it.
- [ ] The strip lies with its stones' length across the opening, one strip deep (8 u), its joints level with the head stones over the door. A deeper or shallower cut shows part of the strip, never two.
- [ ] A doorway with no frame has no sill, and its floor is not cut.
- [ ] `tests/test_covered_floors.py`: the sill tests hold with the new material; a new one finds no level face at a doorway in a wall's picture, over the zones that file already builds.
- [ ] `sills2.py` (copy it with `lib.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\faults\`) finds 0 doorway floors in a wall picture over the twelve random zones, from 116.
- [ ] The texture sheet's text for the door frame says that its head strip also paves the threshold: the painter reads it. `python -m pytest tests/test_texture_sheet.py -q -n 0` passes.
- [ ] Before and after pictures of three doorways (a fortress, a temple, a wizard's lair), looked at, and described in the commit body. If the head strip reads worse on the floor than no sill at all, stop and say so.
- [ ] The twelve random zones, built with the change by a copy of `build.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\`, all pass the walk gate.
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The mesh lays a sill on the room's floor grid (`_grid_polys`). The strip needs its own mapping: read how `_surround_doors` lays the head.
- The walk gate and `analyzer.floor_seams` read a floor's material: a sill in a `_wall` picture passes today, so check what they make of the frame's.
- Step 301's cut must not open an edge: its [decision 4](../../S-301-door-sill/archive.md#decisions) says how it once did.

## Result
