# 1 — The check that sees out

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-489-Req-1](../requirements.md#s-489-req-1) and [S-489-Req-2](../requirements.md#s-489-req-2): a new module, `analyzer/closed.py`, says where a player in a built dungeon can see out of it. It is a port of a working prototype, `closed2.py` and the `places` and `groups` functions of `run2.py` in `F:\Dev Projects\eq_s3d-scratch\evaldraw\`, by the method in [`design.md`](../design.md#the-check). Same method, same numbers, same answers; written so the next person can read it: one thing a function, whole words for names, a docstring on each, and the design's table of numbers as named constants with their reasons.

## Done when
- [ ] `analyzer/closed.py` has `closed_report(scene, spec, shell) -> ClosedReport`. `scene` is what a build makes, `spec` its ZoneSpec, `shell` the walk gate's (`analyzer.traverse.validate(scene, spec=spec, check_corridors=True).shell`: `shell.surface` and `shell.reachable`). `ClosedReport` has `gaps` (a list of `Gap`: `place`, the nearest room's or corridor's id; `at`; `size`, its longest side in u; `seen_from`; `materials`), `see_out` (the rooms and corridors whose ball of looks leaves the zone, each with one look), `cracks`, `seconds`, and `closed` (no gap and nothing in `see_out`). `str(gap)` is one plain line a log can hold.
- [ ] Faces left out: a material whose `surface` is `HIDDEN` or `SEE_THROUGH` ([`scene/types.py`](../../../../../../scene/types.py)), and one whose name starts with `liquid`. It reads the mesh through [`analyzer/shipped.py`](../../../../../../analyzer/shipped.py) `ShippedMesh`, so it sees what a player gets.
- [ ] Same answers: a scratch script runs it on the 24 saved builds (`evaldraw\base\` and `evaldraw\fixed\`; `analyzer.traverse.scene_of(path)` reads an archive, the spec is the `.spec.json` beside it) and compares each zone's count of gaps and of `see_out` with `ref_base.txt` and `ref_fixed.txt`. They are the same in every zone, or the commit body names each difference and shows which answer is right.
- [ ] Speed, one zone at a time with nothing else heavy running: every saved build in at most 3 s and at least ten of the twelve `base` ones in at most 1.5 s. If a cave can't make it, say what its time goes to and stop there; task 4 needs the number, not a shortcut that sees less.
- [ ] `tests/test_closed.py`, on boxes made by hand in the test (no build), one test each: a closed room with a door and a closed passage beyond it has no gap; without its roof, without one wall, with a 6 x 6 u hole in its floor, with its walls turned outwards, and with one triangle missing over the door, it is not closed and `place` or `at` says where. No false alarm: an edge split on one side only, a floor that runs on 4 u behind a wall, a thin wall drawn on both sides, a pool of `liquid_water` over a floor. A 0.06 u crack is in `cracks` and in nothing else.
- [ ] One test on a real build that the suite already makes and that the check calls closed today (say which, and why it is closed): taking the roof faces of one room out of the mesh makes that room fail by name.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_closed.py -q -n 0 --durations=5` passes in under 40 s.
- [ ] `analyzer.closed` is in `[parts.validate]` of `scripts/parts.toml`, and `python scripts/check_parts.py` passes with no new recorded violation.
- [ ] Nothing else uses the module yet: no build changes. The commit's subject starts `S-489:`.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Don't edit or delete anything in `evaldraw\`: later tasks and the lead read it. Write your own scratch under `F:\Dev Projects\eq_s3d-scratch\s489\` and delete it at the end.
- Don't loosen a number to make a zone pass. A false alarm is a thing to explain: every one met so far had a cause in how the zone is built (walls drawn on both sides, floors behind rough walls, standing places inside a wall).
- No loop in Python over faces, edges or looks where numpy can do it ([`docs/LESSONS.md`](../../../../../LESSONS.md#performance), "Performance"). Caves have the most rims.
- Work out the order of a triangle's corners from the mesh itself (counter-clockwise from the front), not from its stored normals.
- It must give the same answer every time: no random numbers.
- Don't edit `analyzer/traverse.py`.

## Result

✔ 1e49ab40 · quick ✔ 6198 passed; gate and full: lead batch
