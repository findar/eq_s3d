# 15 — Steps of cut stone, posts of upright planks

Index entry: [`tasks.md`](../tasks.md) task 15. After [task 14](14-rim.md), on its branch.

## Goal
[S-497-Req-9](../requirements.md#s-497-req-9). The front of a step, and a post of timber, wear a picture that fits them.

## What there is
- **Step fronts** are 2 u slices of the wall's picture: brick cut at another height on every step, and in rock or ice the steps melt into the wall behind them. Judges marked that in 10 of [144 pictures](../../../../../acceptance/RESULTS-2026-12-26-faults.md) ("two white blades stuck on a flat wall", "the upper steps melt into the wall behind"). They are laid in four places: `_stair_riser` in [`generators/mesh/stairs.py`](../../../../../../generators/mesh/stairs.py) for planned stairs, `_add_spiral_stair` beside it, `_add_stepped_corridor` in [`generators/mesh/passage/straight.py`](../../../../../../generators/mesh/passage/straight.py) (only for a hand-picked count of steps or a cramped stair: no plan makes one today), and `_add_sunken_steps` in [`generators/mesh/features.py`](../../../../../../generators/mesh/features.py). A platform's steps have theirs from [task 12](12-platform.md).
- **Timber frames.** The picture of a timber doorway is level planks. `_add_opening` in [`generators/mesh/passage/opening.py`](../../../../../../generators/mesh/passage/opening.py) lays it on the posts as on the beam, so each post is a stack of short plank ends. All three timber frames of the twelve dungeons (two in the war city, one in the fortress) have it, 4 pictures marked.

## Done when
- [ ] Over a laid floor a step's front is one course of whole cut stones, as high as the step, as a platform's step fronts are (`generators/shapes/courses.py`, new in [task 10](10-block.md)). The material is `dressed_of`'s ([task 11](11-rail.md)). Where that answers nothing (natural ground: a cave, the lava forge, the clay warren) the front wears the floor's picture, so it can be told from the wall behind.
- [ ] The plan names the material as it does for a rail, only where a zone has such steps. Where a spec doesn't hold the stone a front asks for, the front keeps the wall's.
- [ ] The four places share one function that lays a step's front.
- [ ] A stair's side walls, treads, lid and shape stay as they are (the spiral's lid is [step 493's task 7](../../S-493-roofs-match-walls/cards/07-roof-picture.md)'s, in before you). The corpus differs in step fronts, in the posts of timber frames and in the materials added, and the commit body says so with the counts.
- [ ] A sunken floor's top step still meets the rim beside it: its front and the pit's side were laid alike on purpose ([S-494 task 3](../../S-494-stone-edges/cards/03-sides.md)), and its test in [`tests/test_floor_cuts.py`](../../../../../../tests/test_floor_cuts.py) is rewritten for what is wanted now: whole stones on the front, the side unbroken. `test_a_cuts_sides_are_stone_with_one_break_in_their_picture` there wants no upright face in a cut to wear a floor's picture, steps included: it leaves out their fronts where the ground is natural. Its hand-made room's materials (`floor`, `wall`) have no recipe, and a front there keeps the wall's.
- [ ] A timber frame's posts wear the planks upright, along their length, at the picture's own scale, a plank starting at the post's corner; its beam stays as it is. Stone frames don't change. Tell timber by the frame's name (`t.material`): its recipe falls back to dressed stone.
- [ ] `tests/test_step_fronts.py` (new): on the fortress at seed 1451208788 (three towers, a spiral, three sunken floors, a timber frame) and on a hand-made corridor with `steps=6` (as `tests/test_generators.py` makes one), no step's front wears its wall's picture, and on a laid floor each shows whole stones; a timber post's picture runs along it. It fails on master.
- [ ] Two `Behaviour:` commits, the corpus and pins recorded again with each; `python scripts/check_commits.py master..HEAD` is clean. One quick tier for this branch's two tasks; gate and full: lead batch.
- [ ] Before and after pictures, looked at and described in the commit bodies: the ice keep's stairs (seed 956732421), the fortress's sunken floor and spiral (1451208788) and a war city's timber frame (928760302).

## Pitfalls
- A stair passage's mesh code knows three material numbers, not names. [Task 11](11-rail.md) hands the rail's down as a field of `PassageContext`: hand the step's down the same way. `_add_planned_stair` (`generators/mesh/passage/stair.py`) is the last that holds `passage`: it passes only the three numbers on to the flights, the lanes and the spiral, and `_add_stepped_corridor` gets no passage at all. Give each one more argument, None by default.
- The planner lays every tower once more to measure its well (`well_gaps` in `generators/shapes/flights.py`): a `MeshBuilder` with no materials, material number 0 and no passage. A front that reads the scale with `mb._uv_scale[mat]` stops it with a KeyError, and most dungeons with it: read it with `.get`, and take a missing passage or material as "the wall's".
- Lay the stones as the picked steps do (`quad_of` in [`candidates/blocks.py`](../candidates/blocks.py)): one band of the frame's picture over the riser's height, whole stones along it, each drawn out to about 2.6 u, one quad a riser, so no triangle is added. Read the stone's size from the recipe (`params["frame"]`: `band`, `along`), never a number: a fortress's stone is 51 dots by 85, a tomb's 85 by 85, a temple's 43 by 85, a wizard's lair's 28 by 51.
- A sunken step is a block from the bed to its top: lay the stones on the top riser's height only, since the rest stands behind the next step. The flight is 14 u wide in the middle of its side, so its two ends show: they keep the wall's picture, as the pit's sides do.
- A post runs up behind the beam: from the beam's underside to the ceiling, 2 u, their faces lie on the same planes. Turn the post's picture and the two flicker there, so end the posts at the beam's underside.
- A riser between two wedges of a spiral is wider at its outer end; the picture's run goes by the distance along it.
- [`tests/test_wall_texel.py`](../../../../../../tests/test_wall_texel.py) wants upright faces of a wall's material at that material's scale; a front in the floor's picture must hold the floor's.
- The walk gate and decor read a tread by its up-facing face. Nothing here moves one.

## Result
