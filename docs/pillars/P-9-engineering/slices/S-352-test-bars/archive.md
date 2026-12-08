# Archive — S-352 Test bars

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The three loosened bars back: the ground blend's three-layer check (a quad that gives way fades between its corners' two layers; hard vertices seed 224 9 to 0, 31337 5 to 0), the floor wrap judged on the art, seed-free (`EDGE_JOINT` gone), the room corpus 5.47 to 4.69 MB under its 5.0 MB budget | `159c83cf`, `fbfb8f8f`, `94f8f0c2` |

## Decisions

1. **Test bars is step 352** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Ground blend bar restored, and the hard line it found fixed** (task 1, `159c83cf`): a shared edge's vertex may show two textures only where the gentle ground quads round it hold or show three layers. It caught `settle_blend` laying a quad that gave way (step 345) plain when its corners showed two layers, a hard cut on the corners it did not take (seed 224: 9 such vertices, 31337: 5; now 0). Such a quad now fades between the two (`GroundBlend.shown`, `order`).
3. **The floor wrap is judged on the art, seed-free** (task 1, `fbfb8f8f`): `EDGE_JOINT` is gone. The pack picture's wrap must step no more than its biggest row (<= 1.0). The varied floor must too, except where the art's own joint lies on the edge (`_art_joint`), because there the wrap is one of its joint rows. That is only floor_tiles_blue_small_damaged along y, 1 of 24 picture-axes.
4. **A mask that is exactly the floor's cells is written once** (task 1, `94f8f0c2`): `room_context` writes such a Spine or reached mask as `"floor"`, and still reads the row form. Corpus 5.47 to 4.69 MB, budget back to 5.0. The entryway's context was not duplicated: a dragon's passage is 63 u wide and about 1170 u long.
5. **Widened Owns** (task 1): the wild and outdoor dungeon TER goldens (`tests/test_layout_engine.py`, `tests/test_site_builds.py`, `tests/test_material_names.py`), as step 345's decision 5. The 24 room recordings were rewritten by load and save.

## Follow-ups

1. **The varied blue small tiles' edge joint is unbounded by the test.** Where the art's joint lies on the edge, the varied floor's wrap is checked only through the art, so a tone-driven break there would pass. A bound from the variety's own tone range (`variety._tone`) would close it.
2. Not looked at in 3D: the few ground quads that now fade where they were plain (seed 224: 4, 31337: 2).
