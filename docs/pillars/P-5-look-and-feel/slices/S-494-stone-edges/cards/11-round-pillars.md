# 11 — Rock runs on round a pillar

Index entry: [`tasks.md`](../tasks.md) task 11. Same branch as [S-500 task 15](../../S-500-misfits/cards/15-floors-pools-rubble.md), after it.

## Goal
[S-494-Req-6](../requirements.md#s-494-req-6). The picture of raw rock, earth or ice runs on round a pillar, a block or a platform with no break.

## What there is
`_add_solid` in [`generators/mesh/features.py`](../../../../../../generators/mesh/features.py) starts the picture again at every corner that turns more than 10 degrees, where the world puts it (`_start_run`). That is right for laid stone: a side's bricks line up with any wall on its plane. On a many-sided rock column each narrow face shows the same piece, so the same dark hollow stands side by side in rows all the way up. Judges marked it in 13 of [144 pictures](../../../../../acceptance/RESULTS-2026-12-26-faults.md).

A trial was looked at in five of those places (warren, sanctum, ice keep, lava forge): the rows and the hard upright lines are gone. It decided inside `_add_solid`, by the side's material, and so changed a platform's steps and a sunken floor's steps as well: the arithmetic is right, the place isn't.

## Done when
- [x] Where the side's recipe is natural (`recipes.NATURAL`), the run goes on round the whole outline, starting at its sharpest corner, and is drawn a little wider or narrower so that a whole number of pictures goes round. An outline shorter than 0.7 of a picture keeps its scale and breaks at that one corner. Laid stone stays exactly as it is.
- [x] `_add_solid` is told, by a plain argument that is off by default; `_add_features` works it out from the room's wall (`resolve(room.wall_material)`) for what stands in a room (pillars, blocks, platforms). The steps of a sunken floor, a platform's steps, islands, footbridges and door frames don't ask for it: [task 3](03-sides.md) laid a sunken floor's steps by the world on purpose.
- [x] A new test in [`tests/test_feature_mesh.py`](../../../../../../tests/test_feature_mesh.py), on hand-made outlines: round a rock column the picture is unbroken at every corner, the last one too, up and along; a brick one starts anew at each corner as before; a rock one whose outline is under 0.7 of a picture breaks at one corner only. It goes through `_add_features`, so on master it fails on the picture and not on a missing argument.
- [x] One `Behaviour:` commit. No corner of the mesh moves: the corpus differs in the picture's place on natural pillars, blocks and platforms only, and the commit body says so with the counts. The pins that moved are recorded again; `python scripts/check_commits.py master..HEAD` is clean.
- [x] Before and after pictures of a warren's round pillar and an ice keep's, looked at and described in the commit body (seeds 1594440929 and 956732421).

## Pitfalls
- Give the test's hand-made wall a natural name (`cave_wall`) and `texel_density=24.1`, as a build does. That file's own rooms have a wall with no recipe and no density: a picture is 100 u wide there, so an 18 u pillar's outline is half a picture and rightly breaks once.
- `u` grows to a viewer's right, and the run is laid from `pts[k]` to `pts[k + 1]`: keep that, or every face is mirrored.
- Only the picture's width is fitted. Its height stays the world's, so a pillar's picture is level with the walls'.
- [`tests/test_wall_texel.py`](../../../../../../tests/test_wall_texel.py) wants upright faces of a wall's material at that material's scale. A fitted run is up to a third off it: let off the natural solids by where they stand, not by a looser limit for all. Its builds are slow, so the quick tier doesn't show it.

## Result

✔ 10f1de86 · recorded 0d4f9185 · quick 6876 passed, 2 pins mended after it and passing alone; gate and full: lead batch
