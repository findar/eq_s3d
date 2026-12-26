# 11 — The picked rail

Index entry: [`tasks.md`](../tasks.md) task 11.

## Goal
[S-497-Req-6](../requirements.md#s-497-req-6). The picks ([`archive.md`](../archive.md#decisions), decisions 6 and 7): **a low stone wall under a coping where the floor is laid, posts and beams of timber where it is natural ground**. The shapes are `low_wall` and `timber` in [`candidates/rails.py`](../candidates/rails.py), with the small functions they call. They were tried on the 25 stairwell and 12 bridge rails of the twelve random zones, slopes 0.00 to 0.66, with no fault: `--check` there says what a fault is. Take the two over, tidied; the other three stay behind.

## Done when
- [ ] **What it is cut from**, in a new small file, `generators/stonework.py`, that knows nothing of rails, altars or themes. `stone_of(floor, wall, frame="")` takes material names and answers a kind and a material name. It goes by the recipes' families (`textures.recipes.resolve(...).family`), in this order:
  1. a floor of `cave_rock` or `ice`: hewn, from the floor's picture;
  2. a floor of `earth`: hewn from the wall's picture where the wall is natural too (`recipes.NATURAL`: rock, earth or ice); else as a laid floor;
  3. a laid floor: dressed. The room's own door frame where it is laid stone; else the wall's set's (`tomb_rock_wall` gives `tomb_doorframe_wall`), else the floor's set's, where the recipes have one; else, in a room walled in ice, hewn from the wall; else `fortress_doorframe_wall`.

  A table test over the twelve themes, a race among them, holds every line of it, and an `earth` floor under an `earth` wall: the clay warren the owner picked is one, once [step 496's task 3](../../S-496-theme-materials/tasks.md) is in, and a block in a burrow is hewn from its clay.
- [ ] A rail over a laid floor is the low wall in that dressed stone (a passage walled in ice takes the fortress's); over natural ground it is timber, `doorway_wall_wood_trimsheet_wall`. The plan names the material: a second function in that file adds to `spec.materials` what the zone's rails need, and nothing when there is none. It is called right after each of the three calls of `apply_features` (`ai/expand.py`, `generators/edits.py`, `generators/resize.py`). In a saved zone from before, which names none, the rail wears its wall's material.
- [ ] A stairwell's rail and a bridge's are built by the same functions in `generators/mesh/bridges.py`. Every part is a closed solid, and every size grows with the race as today's rails do.
- [ ] **On a bridge** the rail stands outside the deck, so the deck keeps its width, and the wall's inner face stands on the deck's edge: the candidate left a slit 0.2 wide there. The bridge rails stay as high as they are.
- [ ] What stops a player is what stopped one before. The clear panel over a well stays. A timber rail on a bridge gets one too (`RAIL_CLEAR`, from the deck to the rail's top), since its gaps let a foot through. The walk gate passes on the twelve random zones.
- [ ] No rail wears its wall's picture, in any theme, raced or not.
- [ ] `tests/test_rails.py` (new), on a well and on a bridge, over a laid floor and over rock: the material, the picture laid along each part and not by the world, no open edge, no slit at the deck's edge. It fails on master.
- [ ] The plank's place in its picture (`PLANK_ALONG`, `PLANK_ACROSS`), and any other layout number, is in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] Before and after pictures, looked at and described in the commit body: a wizard's lair stairwell, a tomb's bridge, and the warren's bridge at seed 1718275279 (`corr_16` over `room_6`), each from the candidate sheet's places. The timber once more in our own generated texture (`texture_mode("procedural")`).
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; its body says which cases moved and why. `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- [Step 489](../../../../P-2-traversable/slices/S-489-closed-rooms/cards/03-feet.md) closed the undersides of a stair rail's posts in `_rail_posts`: today's posts go, so check that its tests still hold on the new ones.
- `_well_walls` is handed one wall material and works out the rail inside: it needs the rail's own from `generators/mesh/passage/stair.py`, which knows the passage.
- `wall_styles._apply_look` drops door frames no room has. It runs before the plan names the rail's stone, so leave that order.
- The low wall's body goes down to the lowest tread under each stretch, or it hangs over the well's edge.

## Result
