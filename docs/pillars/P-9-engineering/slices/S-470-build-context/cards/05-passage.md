# 5 — The passage context, passed down the funnel

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
`add_corridor` makes one `PassageContext` per corridor where it sets `_opening`, `_doors`, `_mouths`, `_mouths_done`, `_shaft_wall` and `_cuts` today, and passes it as `passage` to `_emit_route`; the 11 functions that read those values, or call one that does, take `passage` and pass it on; nothing sets or reads the six on the builder any more ([the context](../design.md#the-context); [S-470-Req-1](../requirements.md#s-470-req-1) to [S-470-Req-4](../requirements.md#s-470-req-4)). Runs in a worktree forked from the step branch after task 1: `./scripts/new-worktree.ps1 -Branch agent/s470-passage -BaseBranch agent/s470`.

## Done when
- [x] Commit (a), `Move:`: `add_corridor` builds `passage = PassageContext(opening=..., doors=doors, mouths=self._corridor_mouths(cor, spec), mouths_done=set(), shaft_wall=self._bridged_wall(cor, spec), cuts=self._junction_cuts(cor, spec))` where the six were set, in that order, then sets the six old names from its fields (the same objects) and keeps today's resets; each of the 11 functions in [the context](../design.md#the-context)'s table gains a last parameter `passage=None`, and each of the 27 calls passes `passage=passage`; every reader still reads the old names.
- [x] Commit (b), `Move:` (one or several): each reader starts `if passage is None: passage = NO_PASSAGE` and reads `passage.<field>` where it read the attribute with `getattr` (geometry 1321, 1353, 1377; corridors 303, 328, 348, 510, 514, 578, 610; openings 452, 458; bridges 72), `NO_PASSAGE` imported at the module's top (`from .context import NO_PASSAGE`).
- [x] Commit (c), `Move:`: the old sets and resets go from `add_corridor` (1063 to 1074, 1086 to 1089, 1099); its close and flare loops read `passage.mouths` and `passage.mouths_done`.
- [x] `python scripts/check_context.py passage` exits 0: no old name read or set, the 11 functions take `passage`, every one of the 27 calls passes it.
- [x] `python scripts/check_mesh.py` exits 0, 16 methods staying; `python -c "import generators.geometry"` and `python -c "import generators.outdoor_dungeon"` succeed in a fresh process.
- [x] `python scripts/equiv.py check --fast` passes before each commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting the move once into smaller `Move:` commits doesn't find it, stop and report to the lead; never re-record.
- [x] `python -m pytest tests/test_wall_texel.py tests/test_winding_mesh.py tests/test_rough_corridors.py tests/test_wind_route_mesh.py tests/test_transition_mesh.py tests/test_bridges.py -q -n 0` passes (legs on a fresh builder, and corridors that read each of the six).
- [x] `python scripts/check_commits.py agent/s470..HEAD` finds no bad commit; `git diff agent/s470 --stat` shows only `geometry.py` and `mesh/corridors.py`, `openings.py`, `bridges.py`, `stairs.py`, each inside the functions the index names.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Material order** ([what can change the bytes](../design.md#what-can-change-the-bytes), case 1): `_corridor_mouths` and `_bridged_wall` register materials as they run. Build the context where the six were set, with its keyword arguments in today's order, before the `_emit_route(...)` call (whose `_seam` and `_shaft_water` arguments register more). A moved call renumbers every material.
- **The no-corridor callers** (case 3): the outdoor dungeon's throat, `well_gaps`, the survey and the two leg tests pass no `passage`; `NO_PASSAGE` gives them exactly the old defaults. Don't make `passage` required.
- **A missed hop** (case 4) shows only in builds that reach it: a dug ramp's or a cramped stair's straight leg reads the doors through `_add_planned_stair`, a Bridge's shaft walls read `shaft_wall` through `_add_bridge_leg`. The check's call rule is the proof; don't silence it with a default.
- Between (a) and (c) the old names and `passage`'s fields must be one object: `self._mouths_done = passage.mouths_done`, never `set(passage.mouths_done)`.
- `_add_leg` calls itself for a leg split at a junction: both calls pass `passage`.
- Calls into `shafts.build_shaft`, `ladders.build_well`, `ladders.build_leg` and the stair's pit, spiral and flight builders pass nothing: none reads a passage value. Their signatures don't change.
- Tasks 2 and 3 edit other functions of `openings.py` and `corridors.py`, and task 4 other lines of `geometry.py` (`_shaft_water`) and `stairs.py` (the well part of `_add_planned_stair`), at the same time; stay inside the functions named.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ d0d348f6 · 5846 passed; gate and full: lead batch
