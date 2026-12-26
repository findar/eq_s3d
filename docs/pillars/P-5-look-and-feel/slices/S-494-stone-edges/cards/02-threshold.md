# 2 — A threshold, not a strip of wall

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-494-Req-2](../requirements.md#s-494-req-2), by [the design](../design.md#2-a-strip-of-wall-across-a-doorways-floor).

## Done when
- [x] A sill is laid in the doorway frame's own material, from its head strip, and only at a door that has such a frame. `_lay_door_sills` reads it from `mb.ctx.reveals[(cor.id, end)]`, which `_surround_doors` fills for each stone frame it lays (material, strips, where the head's run starts and how long it is; rooms are built before corridors). No entry there, or no `head` in its strips: no sill, and the floor is not cut. `sill_material` and `register_sill` have no use left and go.
- [x] The strip lies with its stones' length across the opening, its joints straight under the head's: `u = (along - elo) / run`, as the head's own. It is one strip deep: the head strip's own height, `(y1 - y0) / 256 / mb._uv_scale[frame]`, which is 8.0 u for the dressed stone sets and 4.8 u for the wizard's lair's brick. That depth replaces the constant `DOOR_SILL_DEPTH`. Where the straight run out of the door is shorter, part of the strip shows, never two.
- [x] `tests/test_covered_floors.py`: the sill tests hold with the new material and depth; a new one finds no level face at a doorway in a wall's picture (a name that ends in `_wall` and not in `_doorframe_wall`), over the zones that file already builds.
- [x] No sill opens an edge. Two temples of 10 rooms have one that does (found on 2026-12-25 on master `6cc01463`, before [step 489's task 2](../../../../P-2-traversable/slices/S-489-closed-rooms/tasks.md)): seeds 242886349 (corr_5) and 242886391 (corr_2), 6 more edges with a face on one side only than without sills, by that test file's `_one_faced_edges`. Say what they give on your branch before and after. Where one still does, the cause is fixed here, and that seed joins the test.
- [x] `sills2.py` by [the measuring kit](../design.md#6-measuring) finds 0 doorway floors in a wall picture over the twelve random zones, from 116.
- [x] The texture sheet's text for the door frame says that its head strip also paves the threshold: the painter reads it. `python -m pytest tests/test_texture_sheet.py -q -n 0` passes.
- [x] Before and after pictures of three doorways (a fortress, a temple, a wizard's lair), looked at, and described in the commit body. If the head strip reads worse on the floor than no sill at all, stop and say so.
- [x] The twelve random zones, built with the change by [the measuring kit](../design.md#6-measuring), all pass the walk gate.
- [x] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/heavy.py run -- python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [x] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The mesh lays today's sill on the room's floor grid (`_grid_polys`). The strip has its own mapping, above, so it doesn't go through that.
- Which end of the strip lies at the wall is for you to look at: the head's foot has a lip.
- The walk gate and `analyzer.floor_seams` read a floor's material: check what they make of the frame's.
- Step 301's cut must not open an edge: its [decision 4](../../S-301-door-sill/archive.md#decisions) says how it once did.

## Result

✔ e1a040f5 · quick: 11 pins moved and recorded, rerun green; gate and full: lead batch
