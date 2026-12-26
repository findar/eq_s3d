# 4 — Carvings shown whole

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-494-Req-4](../requirements.md#s-494-req-4), its first half, by [the design](../design.md#4-a-carving-that-loses-its-side). [Task 8](08-bond.md) is the other half.

## Done when
- [x] One function says which part of a matched tile's picture is its carving: the brief's place when a pack painted that tile, the wall's own when we carve it (`factory._matched_tile`). The brief (`brief.carving`) and the mesh (`_set_walls`) both read it. For a painted tile the mesh asks for the place of the material the picture was painted for (`pack_found(name).named.material` in `factory.py`), never of the wall's own name: a goblin temple and a gnoll tomb wear the plain temple's and the plain tomb's panel, and their own bricks would put the carving 26 and 51 px off. Keep the answer by material and colour: drawing that wall takes 0.1 s, and a zone asks once a room. `factory.matched_layout` stays as it is: it says where the painted wall's own joints are, and `tests/test_pack_setting.py` holds it.
- [x] A piece keeps its place and its size on the wall (`matched.layout` of the wall as painted), and its four corners take the four corners of the carving. The two sizes differ a little, so the picture is stretched a little: by a few hundredths at most, and the commit body says how much for each set. A frieze's rows go the same way; its run along the wall doesn't change.
- [x] `tests/test_matched_walls.py`: for every panel and frieze picture in every pack under [`packs/`](../../../../../../packs), the part the mesh shows is the part the brief names, to one pixel; and so on a race's wall and a ruined one that wear the same picture (a goblin temple, a gnoll tomb, a ruined tomb). It fails on master for the wizard's lair and the tomb.
- [x] `panelpic.py` by [the measuring kit](../design.md#6-measuring) shows the yellow box round the whole carving for the fortress, the temple, the tomb and the wizard's lair. Look at the picture. The random tomb has no panel: build one that has (`--pack painted_all`), put it in place of your copy of that zone, and give its seed in the commit body.
- [x] The twelve random zones, built with the change by [the measuring kit](../design.md#6-measuring), all pass the walk gate.
- [x] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/heavy.py run -- python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [x] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The recipes draw a wall in a colour, and the joints are found by brightness: draw the brief's wall in the colour the brief used, or the place may differ by a pixel.
- A build in placeholder pictures must keep the painted build's geometry (`matched_layout`'s docstring): only texture coordinates change here.

## Result

✔ 03728b19 · quick: 6603 passed, 1 failed (a byte pin, recorded after; its file then passed); gate and full: lead batch
