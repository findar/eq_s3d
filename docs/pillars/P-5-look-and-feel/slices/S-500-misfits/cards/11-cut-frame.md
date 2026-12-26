# 11 — A stone frame is cut from its wall

Index entry: [`tasks.md`](../tasks.md) task 11. Second on task 6's branch.

## Goal
[S-500-Req-4](../requirements.md#s-500-req-4)'s frames, as the owner picked them: blocks in the wall's own colour ([decisions 9 and 11](../archive.md#decisions)).

## How it is today
- A frame across a passage (`Transition.form` `frame`) takes one of three stock pictures, listed by theme in [`rules/doors/themes.toml`](../../../../../../rules/doors/themes.toml) `[doorways]`: "the first no wall draws, so a doorway never matches its wall". So a forge's is blue-grey in brown rock.
- In 240 plans there were 59: 23 of timber (mine, city, fortress), 29 of stone in rock (20 of them in the lava forge) and 7 of stone in a laid wall.
- A laid wall's own doorways already take the wall's stone (`<set>_doorframe_wall`, `factory._frame_from_wall`). Those are strips, laid otherwise: leave them.

## Done when
- [x] **The rule.** `[doorways]` has a new word, `cut`: blocks in the colour of the wall the frame stands in. The seven themes that list a stone picture first (temple, corrupted sanctum, tomb, wizard's lair, sunken ruin, lava forge, ice keep) are `["cut"]`. The themes that frame in timber keep their lists. The comment over the table says it as it is now. `load_doorways` takes `cut` beside the pack's pictures.
- [x] **The name.** `doorway_material` takes the wall the frame stands in, and for `cut` gives `doorway_<that wall's set>_wall` (`doorway_lava_wall`, `doorway_goblin_tomb_rock_wall`), with the wall's colour and shader. `finish_transitions` passes the passage's wall at the end the frame is nearer to: `Transition.wall_material` where that is the "to" end and it is set, else the corridor's.
- [x] **The picture.** Beside `_frame_from_wall`: the blocks' light and shade in one colour, so that the picture's mean is the mean of the wall's picture (`wall_picture`), and each joint a darker shade of the same stone. `recoloured` and `shade_joints` in [`candidates/colours.py`](../candidates/colours.py) are what the owner saw. The blocks are the build's painted `doorway_floor_stone_trimsheet_wall` where a pack has it. Else they are our own: `resolve` gives `doorway_<set>_wall` a `dressed_stone` recipe (block 64 by 32, bevel 2, relief 0.3, jitter 0.2, grain 0.6). Not where what stands between `doorway_` and `_wall` is one of the library's pictures: those keep the stand-in `resolve` gives today, or the brief's entry for `doorway_floor_stone_trimsheet_wall` changes and its ledger entry goes stale. `pack_source` names the pack the blocks come from, as it does for a carved tile: without that the sidecar says `pack` and not which one. A pack that names `doorway_<set>_wall` itself wins, as for any material.
- [x] **Tests.** In `tests/test_transition_rules.py`: a forge's frames are `doorway_lava_wall`, a sunken ruin's in its laid wall `doorway_water_wall`, a fortress's timber; a frame between a rock passage and a laid one takes the wall at its own end. `test_a_kept_frame_never_wears_a_walls_picture` there is slow, so the quick tier doesn't run it: it holds the old rule for a tomb and a forge too, so write it to the new one and run it by name. In `tests/test_theme_colours.py`: for every theme whose frames are `cut`, and each wall it can stand in, the frame's mean colour is within 3 of the wall's (Lab), drawn with the painted pack and with none. Both fail on master.
- [x] **What else names these pictures.**
  - `brief.widen` and `brief.collect`: a cut frame is painted by nobody, so the artist's brief asks for the one picture they are all coloured from, `doorway_floor_stone_trimsheet_wall`, exactly as it does today: its ledger entry stays fresh.
  - `doorway_floor_stone_sand_trimsheet_wall` is asked for by no theme any more: it comes out of `packs/painted_all/` (picture, `[textures]` line, ledger entry, SOURCE.md's count). `python scripts/pack_ledger.py packs/painted_all` finds nothing stale or unasked.
  - `material_zone.py`'s doorways show `cut` in the shared set's wall. `texture_gallery.py` says a cut frame has its wall's colour; run it again.
  - `styles/texture_sheet.json`: the doorway sheet's "what".
- [x] Before and after pictures of a frame in the forge, the sunken ruin, the tomb and the ice keep, from both sides, looked at beside `output/picks/colours_frames.png` (row c). The lead looked: forge seed 3, ruin 6, tomb 5, ice keep 1 and wizard's lair 7.
- [x] One `Behaviour:` commit: only pictures and material names move in the corpus, no triangle. `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The frame's scale is the zone's race's, as today (`builder.material_density`).
- Two materials of one picture are fine; two pictures of one name are not. The texture cache's key must hold the wall's picture, or a server that builds twice hands one build the other's frame.
- [Step 494's tasks 4 and 8](../../S-494-stone-edges/tasks.md) edit `matched.py` and `factory.py` too: not at the same time.

## Result

✔ 44549a11 (the work: 97fd0001, b75bc84f) · quick ✔ 6696 passed, 1 failed: `tests/test_texture_control.py` held a stone frame to "library"; mended, its file 17 passed. The slow files that read the change: 337 passed; gate and full: lead batch
