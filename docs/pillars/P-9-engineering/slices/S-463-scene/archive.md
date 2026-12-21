# Archive — S-463 The scene at the build's edge

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Phase 3 is step 463.** Expected merges: 7, one per working task; at 14 the phase stops and reports.
2. **The gate moves before the preview** (tasks 6 and 5, the plan's steps 6 and 5): the preview waits for phase 4 and the gate doesn't.
3. **Textures are kept once, on the scene, by name** (the file's, less `.dds`), and materials name them. Materials share pictures, and a build packs some no material uses. A flip loop's frame list is on its texture for the same reason, not on the material as the plan says; the exporter writes the `.txt` from it.
4. **`Model.kind` is neutral** (`world`, `tree`, `structure`, `prop`, `ladder`, `door`), because more than one reader needs it. Until phase 4b a `prop` is always a copied stock model.
5. **A blend's weight is `Mesh.blend`, not the second UV.** `uv2` is for a real second set, which no build has. The TER's other half (`sv`) is not always `1 - su`, so it is the hint `blend_rest`.
6. **The exporter does without its hints:** a scene made elsewhere gets its names, shaders and properties from the neutral fields. `extras["eq"]`'s keys are listed in the `scene` package's docstring.
7. **The lights are handed to `to_scene`,** since `builder.entry_light` and `fill_lights` make them and `generators` can't import `app`. Regions, Gates and POIs it reads from the spec.
8. **There is no separate spawn marker:** a zone's safe point is where a player arrives.
9. **An exporter is `export(scene, spec, out) -> files`** (the `exporters` package's docstring). `out` is an `OutputRoot`, not a path: `exporters` can't import `core.paths`, and every write must be checked. `files` lists the paths written, the main one first. An exporter's own options are keywords with defaults.
10. **`BuildResult.scene` is the scene the archive was written from,** set on every build, positions still 64-bit. The pipeline hands on the same result, so an accepted build's `result.scene` is there after its files have moved.
11. **`ZoneBuilder.build` has no list of exporters.** It always writes the archive, because the gates read it, and the preview when `write_glb` asks. Any other export is called on the accepted build's `result.scene`, so a rejected Draw is never exported.
12. **`_build_zon` stays until tasks 5 and 6:** the sidecar takes its lights and regions, and the outdoor gate (`wilderness/build.py`, `_gate_zon`) works its placements out with it. The archive's ZON is the exporter's.
13. **The glTF is `<name>.glb` in a folder of its own** (`<build dir>/gltf/`), because the browser preview beside the archive has that name. `main.py generate --gltf` writes it from the accepted build's `result.scene`. Its two modules are in `scripts/parts.toml`, and the flag needs a line in `tests/test_hygiene.py`'s list of allowed options; task 4's `Owns` left out both files.
14. **An EverQuest unit is 0.3048 m** (`METRES_PER_UNIT`): the walk gate's player is 6 units tall, 1.83 m. (x, y, z) becomes (x, z, -y), a turn and not a mirror; texture v is the same way in both.
15. **Collision is one node, `collision-colonly`,** checked against Godot's manual and its 4.5 importer. Stock Props' triangles are left out of it with the Props.
16. **A blend's weight is `COLOR_0`'s alpha, with white in its colour.** In the colour it would darken the picture in every viewer. The scene's one grey over a whole blended mesh (128 of 255) is EverQuest's neutral, so it is not written as a tint.
17. **Light strength is 5 candela for each metre of radius,** times the colour's brightness. No engine has EverQuest's even falloff, so this is judged by eye in rooms of both sizes, and Godot reads candela as energy over distance squared from 4.5 on (before that it falls with the distance alone, so 4.4 shows it far too bright).
18. **Painted water with no alpha of its own goes out at the preview's 180 of 255.** `Texture` holds 255 for it, which is what the archive ships.
19. **A model with no placement (a door) is a mesh no node uses.** The validator notes it, as it does a loop's later frames and a blend's second picture: information, not a warning.
20. **`analyzer/shipped.py` is the scene as it ships,** and the gate and the maps read only that. Values are narrowed to 32 bits, and a mesh is read by a `TerFile`'s column names, so the same checks take a scene or a mesh the generator is still working on.
21. **A path still works, by one way in:** `analyzer.traverse.scene_of` loads an archive through `exporters.eq.read.read_scene`. An archive holds no markers, so the bowl gate then takes the Sites' points from the spec.
22. **The bowl gate judges the objects that ship.** It used to place its trees, Sites and Props again from the TER, so a fault in the archive's own went unseen (planted: a ring of trees round Spawn). `_gate_zon` is gone, and `_build_zon` has one user left, the preview (this replaces that part of decision 12). A failing bowl names a Site's Props as the build does, not counted from 0.
23. **An outdoor dungeon's room Props are told from its Sites' by place:** within 8 u of a room or corridor's box. Both are `prop`. Over 12 dense builds, room Props stand at most 4.9 u from a box and Site Props at least 30 u.
24. **A kept shell is checked against the mesh.** Its key is the TER's bytes, not the scene's, so `Shell.is_of` compares the solid triangles before the gate takes it. A partial rebuild is no slower.
25. **The format gate still reads the archive,** since the archive is what it checks: `result.eqg_path` in `generators/pipeline.py` is for that and for moving the file.
26. **The open ground's gate is `analyzer/bowl_gate.py`.** The old names in `wilderness/build.py`, `outdoor_dungeon.py` and `analyzer/traverse.py` forward to their new homes until task 7.

## Follow-ups

## Notes

- Batch over tasks 1 to 4 and 6 and all of step 464, at `18fb8735`: gate 889 passed, 10 xfailed; full 8227 passed, 1 failed. The failure is `test_y7_recipe_textures_add_at_most_2s` (3.12 s added, limit 2), run while another worker was timing builds: every build in it was slow alike. Alone it passes, and four quiet runs of its two builds, before the phase and after, add 1.58 to 1.69 s either way.
