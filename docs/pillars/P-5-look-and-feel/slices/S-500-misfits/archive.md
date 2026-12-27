# Archive — S-500 Covers, frames, peaks and colours that don't fit

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `0f2cfce6` | A collapsed gallery's floor stays clean: no painted earth round each fallen rock |
| 2 | `83648215` | A door's frame stands at the room that wants the door |
| 3 | `cf55019b` | No lone peak in a floor and no cone from a roof |
| 6 | `1cb4967a`, `09085807`, `4a8cc6d5`, `e262d818`, `70202b4e`, merged in `a9e16053` | The four picked floors, drawn by our own painters in the picked colours: a temple's ochre sandstone, a sunken ruin's dark wet slate, a lava forge's packed ash, an ice keep's packed snow over rock; and a temple's pools are lake water. Five painted floors left the pack |
| 10 | `ae7f7381` (merge) | Nine rocks painted again, solid rock for four themes, nine pictures with their joints mended |
| 11 | `97fd0001`, `b75bc84f`, `44549a11`, merged in `7011ffea` | A passage's stone frame is cut from the wall it stands in, in seven themes. One painted frame left the pack |
| 14 | `273e5370`, merged in `4120beea` | The laid, carved and bone pictures as quiet as the real game's, and an ice keep of soft folds with a roof of its own |
| 15 | `bd6c0459`, `2b76727a`, `496d5078`, `84c40723`, merged in `b07763cd` | Raw rock stands on rock floors in the tomb, the ice keep and the wizard's lair; a dungeon's unpainted pools are laid as large as the painted ones; fallen rock in a brick room is rock; a flooded room keeps its dungeon's stone |
| 16 | `e857f233`, `bdacc8b8`, merged in `b07763cd` | A lava fall comes out of a kinked crack in the rock, puddles and drips into the pool, where it was a flat orange strip; a crack in the floor shows the lava in it from across the room |
| 17 | `b98df54e`, `a0524afc`, `fa02f597`, merged in `8813fa8b` and `fdff20fa` | The last five floors, the ruin's water, an ice wall, the ruin's roof and nine special liquids, all painted; 13 pictures mended |

Tasks 1 to 3 merged in `b976d916`, with [step 497](../S-497-picked-shapes/tasks.md)'s task 13.

## Decisions

1. Opening (2026-12-25): a collapsed gallery loses its painted earth altogether. A smaller patch of loose stones was thought of and dropped: a floor's picture is laid by the world, so nothing painted in it can lie beside a rock, and real stones are decor, which comes last.
2. Opening: joints are mended in the pictures the owner accepted, not painted anew, so the stones the owner chose stay.
3. 2026-12-25, after an independent check of the five causes and the fixes tried: task 2's fix keeps the old place where the wanted end can't take a frame (as first written it lost 2 frames of 45); task 3 measures a peak against the plane through its neighbours, not their mean (which would have bent 1145 of 1176 plain ramps), and covers roofs, at twice the floor's limit.
4. 2026-12-25: the wizard's lair keeps its colours. They are the furthest apart of all in numbers, and a judge of the first look named them. But the two judges who saw ten pictures of it beside real dungeons never marked them, and scored it as they did the real ones. The ice keep's rock floor takes its place on the sheets.
5. The owner, 2026-12-25 ([P-5-418](../../OPEN.md#p-5-418)): the rock of the fortress, temple, tomb and wizard's lair is painted as solid rock, picked from five; until then those surfaces draw our own generated rock, and today's pictures of set stones are kept for walls that are built.
6. 2026-12-25: what the art pipeline can do without the colour picks is split off as task 10 and goes first. The rock is painted again at today's size. A larger repeat (42 units, as real caves have) was weighed and left: it would move every build with rock walls and blur them close up, and the mark is what shows.
7. Picked by the owner, 2026-12-25: worn rock (number 2) for all four themes, and all eighteen other pictures of task 10. Task 9 is dropped: the painted rock comes before anything would have drawn our own.
8. Sheets (task 4): a picked floor or frame is a colour and a kind; the pictures in [`candidates/colours.py`](candidates/colours.py) are stand-ins for task 7 to paint. Temple c and d, and timber or sandstone frames on the sunken ruin, are further in hue from their wall than task 6's test allows: a pick of one needs that rule settled first.
9. Picked by the owner, 2026-12-25: the temple's floor is ochre sandstone slabs, the sunken ruin's dark wet slate, the ice keep's rock floor packed snow over rock and the lava forge's packed ash (each letter a of its sheet); a door's stone frame is blocks in the wall's own colour (c); the temple's pools are lake water, blue (a). The white marble and the yellow holy water, both earlier choices of the owner's, give way.
10. 2026-12-25: a build draws the picks itself, so task 7 (paint them) is dropped. The sheets' floors came from our own painters, and the frame was the pack's grey blocks, coloured: tried in memory, two floors come out as on their sheet, two nearly, and the frame exactly. What the next blind look marks is painted then.
11. 2026-12-25: the frame's rule goes for every stone frame, not only those in rock: 7 of 36 stand in a laid wall, in another stone's colour too. Timber frames stay timber.
12. 2026-12-25: a ruined or an abandoned part takes its theme's floor through [step 501's task 1](../S-501-painted-default/cards/01-default.md); today it falls back to set stones, whatever the theme's floor is.
13. 2026-12-25: the ice keep's roof gets a picture of its own (tasks 12 to 14), found by the art session while it looked at step 493's roofs with the new rock. The other themes' roofs keep their wall's rock: only the ice's marks run one way.
14. 2026-12-25: the five roofs were judged good by the owner, and the ice wall beside them too high in fidelity. So the wall is painted again with them, quiet and at a player's scale, in five pairs of one ice.
15. 2026-12-25: the same is measured for laid stone. The owner had said on 2026-12-22 that the painted rock was perhaps too high in fidelity; that was put right and then undone the same day, on twelve pictures from Befallen and Sebilis. Weighed by area over 25 dungeons, the real middle is far lower, and Befallen is among the three strongest. The owner picks the strength from a sheet; nothing is painted again for it.
16. Picked by the owner, 2026-12-25: soft folds that ran down and froze (d) for the ice keep's walls and roof, and the real game's own middle strength (c, a contrast of 7.4 where today's is 11.6) for laid, carved and bone walls. The art session would have stopped one step stronger (b), for crisper joints.
17. 2026-12-25 (task 3): the lone-point rule holds for every roof, race roofs too. It blunts the sharpest cone of a gnoll room (`room_2` of the warren roofs' test: share below 0.85 of peak 0.261 to 0.244, mean 0.353 to 0.335), so that test's least share is 0.24; and on a plain slope it raises a room's low corner on a long edge to 3 u past its furthest neighbour. Measured, not promised: 2 of 360 cases in the test, at most 0.59 u; 169 of 17,280 over 40 rooms and 24 directions, at most 1.42 u; the worst all at grade 0.45.
18. 2026-12-25 (task 14): the refitted pictures keep a fine detail of at most 3.0, where the real middle is 3.4. Held at 3.4 while the contrast came down, the edges of the stones looked embossed; with the two free of each other, skulls lost their round shade and were only outlines. So detail may keep at most 1.3 times the share that the broad light keeps.
19. 2026-12-25 (task 14): softening a wall holds its joints: the darkest fifth of its pixels stay the same ones. The mesh places a carved panel by them, and a first softened `fortress_wall` moved every shield half a brick, off its own carving.
20. 2026-12-26 (task 15): nobody has painted a tomb's rock floor, so when its rock rooms lose their marble, the picture of their rock wall stands in, until the owner picks a floor from five.
21. 2026-12-26 ([task 16](cards/16-lava-cause.md)): a lava fall stays where it was, and changes its shape: out of a crack in the rock, down in a widening flow, over the ledge. A lip of rock over it was tried and dropped: solid, it left a gap the walk check finds, and drawn it was not to be seen.
22. 2026-12-26 (task 15): the iron city's tanks hold dark water. The blue fountain water was the generator's own choice for a city, made before the city was iron.
23. 2026-12-26 (task 15): whether a theme's floor is too fine to lie under raw rock or ice is said by its file (`rock_ground`), not read from the recipe's family: the picked sanctum and temple floors are `polished` and are rough slabs.
24. 2026-12-26: the four floors our own code draws are painted after all, against decision 10, and with them a rock floor for the tomb and the ruin's water ([task 17](cards/17-last-pictures.md)). The owner wants the dungeons' textures right before anything new is begun, and new dungeon art made in their own pipeline.
25. Picked by the owner, 2026-12-26: temple floor d (rust-stained slabs), ruin floor c (slate under silt), forge floor b (ash and soot), ice keep floor a (snow over thin rock), tomb rock floor b (worn bedrock), blue water a, which the temple shares, and ice wall b (short soft folds); the thirteen mended pictures are taken.
26. 2026-12-26: the black crack cut square at the edge of `lava_wall` stays, by the owner's choice, though it could be mended. A later look for faults sets it aside.
27. 2026-12-26: the sunken ruin gets a new roof, which decision by default had left brown because nobody had picked one.
28. 2026-12-26 (task 17): the temple asks for `sea_water` by name, where decision 9 gave it a lake's. A pack's `liquid_lake_water` is also what a wilderness and an outdoor dungeon ask for, and nobody picked a new lake for them.
29. 2026-12-26: the ruin's new roof is dressed stone in the walls' colour (a of five). The other special liquids are painted too, picked from five each; blood, bog mud and acid follow their theme, so an outdoor sanctum, an outdoor warren and a mine city show them as well.
30. Picked 2026-12-26, one of five each: icy water b, swamp water b, blood a, acid a, mana a, void b, ectoplasm a, mithril a, bog mud a made half green. Tar a and venom d are picked too but not in the pack: no plan asks for them. All six falls accepted.

## Follow-ups

## Notes

- The painted liquids (2026-12-26) take the installed package and the page's first download from 28 to 38 MB. The files can't be packed much smaller without loss (4% as PNG). If the page should start faster, its liquids' later pictures and the prop pack (11 MB, used only with decorations) can be fetched when a zone asks for them.

- In one of the twelve zones, the tomb, the rock's picture jumps at a level line where a bridge's shaft meets the wall of `room_14`, twice. `_add_bridge_span` ([`mesh/passage/bridge.py`](../../../../../generators/mesh/passage/bridge.py)) could take where the picture runs from `ctx.plane_runs`. No judge saw it.
- A frame is still hung at the wrong end in two cases task 2 leaves: a link between races of two sizes, and a passage that ends in a drop at the end that wants the door.
