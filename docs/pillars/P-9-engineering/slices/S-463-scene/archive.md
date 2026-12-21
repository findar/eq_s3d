# Archive — S-463 The scene at the build's edge

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1, 2 | `scene/`: meshes, materials, textures, models, instances, lights, volumes and markers, saved and loaded; `generators/to_scene.py` makes one from a build, and `exporters/eq` writes its archive byte for byte | 71d8f80f |
| 3 | A build writes its archive through `exporters/eq`, from the scene alone | 8e0d84b1 |
| 4 | `exporters/gltf`: a glTF 2.0 scene for engines (Y up, metres, collision, lights, volumes, markers), `main.py generate --gltf` | 0c37843e |
| 6 | The walk gate and the map files read the scene (`analyzer/shipped.py`, `analyzer/bowl_gate.py`) | 3c6d5d02 |
| 5 | The browser preview and the sidecar are written from the scene (`exporters/gltf/preview.py`, `sidecar.py`) | 43e14146 |
| 7 | `core/eqg.py` and the builder's old packing and preview code are gone | d7f9ac22 |
| 9 | The fresh check; its two holes in the gate fixed (decisions 24 and 33) | 67ae1ce8, be7737b7 |
| 8 | The owner walked a mine in Godot, with the small project in `godot/` | — |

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
24. **A kept shell is checked against the mesh.** Its key is the TER's bytes, not the scene's, so `Shell.is_of` compares the two before the gate takes it: every vertex, every triangle's corners, whether it is solid, and its material's name (`mesh_print`). Comparing the solid triangles alone hid a one-way wall that shipped as a plain one (the phase check's hole 1). A partial rebuild is no slower.
25. **The format gate still reads the archive,** since the archive is what it checks: `result.eqg_path` in `generators/pipeline.py` is for that and for moving the file.
26. **The open ground's gate is `analyzer/bowl_gate.py`.** The old names in `wilderness/build.py`, `outdoor_dungeon.py` and `analyzer/traverse.py` forward to their new homes until task 7.
27. **The preview is `exporters/gltf/preview.py` and the sidecar `exporters/gltf/sidecar.py`,** both written from the scene. The bytes held, so nothing was re-recorded. The preview still goes through trimesh: writing it with `glb.py` would move every byte for nothing a viewer shows.
28. **What the preview is told:** each of our materials' base colour and which are pixel art. Water, what is never drawn and the glow's strength are its own constants, by material name. Everything else it reads from the scene: a Prop's or ladder's colour is its picture's mean, and what glows is `Material.glows`.
29. **A material with no picture is shown in its base colour, else grey,** no longer in a hue of its own. No build has one: every corpus record's warnings are free of `texture_preview_fallback`, and a picture that can't be decoded now stops `to_scene`.
30. **What task 5 left for task 7,** none of it called by a build:
    - `core/eqg.py`: `EqgZone.write_glb`, `write_sidecar` and their helpers and `PREVIEW_*` names. One test calls them, `test_without_textures_the_glb_has_no_images`, and goes with them.
    - `core/eqg.py`: the rest of `EqgZone` (packing). Callers: `scripts/ladder_test_zone.py`, `tests/test_prop_import.py`.
    - `core/eqg.py`: `dds_to_rgb`, `dds_alpha` and `blend_textures` need a new home first. Callers: `texture_manifest` in `generators/builder.py`, and eight test files.
    - `generators/builder.py`: `_vegetation_meshes`, `_sites_mesh`, `_extra_meshes`, `DecorBuild.mesh`, `LadderBuild.mesh`, `_drawn_colour`, `_material_color_map`. No callers.
    - `generators/builder.py`: `_build_zon` (`tests/test_properties_core.py`) and `_REGION_PREFIX` (`tests/test_wilderness_water.py`). The import of `core.zon` stays until `_lights` makes something other than a `ZonLight`.
31. **The readers of our own DDS files are in `generators/textures/dds.py`,** beside its writer: `dds_to_rgb`, `dds_alpha` and `blend_textures`. `core/eqg.py` is gone, and everything in decision 30 with it.
32. **A build's lights are `scene.Light` from where they are made,** and `to_scene` takes them as they are, so the builder no longer imports `core.zon`. It still imports `core.ter`, as the generators do until phase 5.
33. **The scene's Site points are held to the plan's.** The open ground's gate judges the points the scene ships, and fails when one the plan has is missing (the phase check's hole 2). An archive read back holds no points, so there the plan's are judged.

## Follow-ups

## Notes

- Batch over tasks 1 to 4 and 6 and all of step 464, at `18fb8735`: gate 889 passed, 10 xfailed; full 8227 passed, 1 failed. The failure is `test_y7_recipe_textures_add_at_most_2s` (3.12 s added, limit 2), run while another worker was timing builds: every build in it was slow alike. Alone it passes, and four quiet runs of its two builds, before the phase and after, add 1.58 to 1.69 s either way.

- Batch over the gate fixes, at `2c6acec9`: fast corpus 38 of 38 the same (197 s against 195 s recorded, the machine quiet); gate 889 passed, 10 xfailed; full 8227 passed, 2 failed. Both failures are timing under a loaded machine and pass alone: `test_y7_recipe_textures_add_at_most_2s` (P-9-46 again) and `test_edit_interpreter::test_any_target_gives_valid_ops_and_never_raises`, one example over Hypothesis's 200 ms deadline (366 ms, then 0.7 ms on its retry; three runs alone pass).

### The phase check (task 9), at `7f808db7`

A fresh session's own runs. "Old" is the code at `rearch-phase-3-start`, "new" is `7f808db7`. **One check failed there (hole 1). It holds since the fix, `2c6acec9`, which the same session checked again ([below](#the-fixes-checked-again)); every other row is as found at `7f808db7`.**

| Clause | Command or method | Result |
|---|---|---|
| Corpus unchanged (S-463-Req-2, S-463-Req-4) | `python scripts/heavy.py run -- python scripts/equiv.py check` | Holds: 57 of 57 the same, 261 s of builds against 266 s recorded, nothing re-recorded |
| Records untouched since phase 1 | `git diff rearch-phase-3-start..master -- tests/fixtures/equiv`; `git log` of the folder | Holds: only step 464's `server_dungeon` changed (request, answer fields, seconds), in `303a6289`, a `Behaviour:`. `rearch-phase-1-done` is the same commit as the phase's start |
| Commit rules | `python scripts/check_commits.py rearch-phase-3-start..master` | Holds: 49 commits, 0 bad |
| Zones outside the corpus | 10 builds, 4 through the retry pipeline (maps, one export), 2 Props rebuilds; old against new | Holds: every archive entry, sidecar, preview, map file and verdict the same, apart from the write time and the request's clock fields. New code also rebuilds Props from versions old code saved, to the same bytes |
| Nothing on the gate's path reads the archive | the plan's `grep` | Holds: what is left is the format gate and moving the file |
| The gate judges what ships | faults planted in the scene and the spec of five zones, old gate against new | **Holds at `2c6acec9`;** at `7f808db7` it failed (holes 1 and 2). Every fault planted that the old gate refused, the new one now refuses. It also refuses oversized trees and structures on open ground that the old one passed |
| glTF (S-463-Req-3) | Khronos validator, and a reader of our own, on 2 dungeons, a city, a wilderness and an outdoor dungeon, all with decor | Holds: 0 errors, 0 warnings. All 72 floors at the spec's height, no wall faces out, collision is exactly the solid triangles, no EverQuest picture or model |
| Opens in Godot | the owner's look ([task 8](cards/08-godot-look.md)) | **Waiting** |
| Scene saves and loads (S-463-Req-1) | `save`, `load`, export again, on the same five | Holds: equal scene, same archive, same glTF. `scene/` imports nothing of the project's |
| One packer; preview and sidecar from the scene (S-463-Req-5) | `grep` for `PfsArchive()` and the writers | Holds. `generators/export.py` also packs one: it renames a finished archive for the server, and the part map counts it as `exporters.eq` |
| Part map | `python scripts/check_parts.py`; both versions of `parts.toml` compared | Holds: 89 recorded violations down to 76. Three were added: `analyzer.traverse` to `exporters.eq.read` replaces three older ones; `analyzer.bowl_gate` to `wilderness.bowl` and to `wilderness.build` are not splits, they came with moving the gate, as two the other way went |
| Tests | the diff of every test file the phase changed | Holds: no assertion loosened. See holes 2 and 3 for what none covers |
| Speed | three big builds with their gate, machine quiet, one run each, old then new | Holds: 18.7 and 18.7 s, 15.1 and 9.8 s, 23.5 and 23.2 s |
| Memory | arrays and bytes held by the result of a 48-room dense war city | A result now also holds its scene, 74 MB, 65 of it pictures; the process's peak is the same (1.70 GB). By reading the code, the server and the retry loop keep no list of results |
| Gate suite | the lead's log | Green: 889 passed, 10 xfailed |
| Full suite | the lead's log | 1 failed, 8226 passed: `test_y7_recipe_textures_add_at_most_2s` (2.06 s added, limit 2), the known flake [P-9-46](../../OPEN.md#p-9-46). Not the phase's: with the machine quiet the test passes, and its builds add 1.45 s new against 1.52 s old |

Holes, worst first:

1. **A kept shell can hide a wall that ships solid. New in this phase.** `Shell.is_of` (`analyzer/traverse.py:5639`) compares only the solid triangles, but the walk also reads their materials to know a hidden wall from a plain one, and the key is the generator's TER (`generators/pipeline.py:271`), not the scene's. Take a build with decor and a one-way hidden wall (10-room looped wizard lair, seeds 3026, 3044, 3051) and give the panel the plain wall's material in the scene: the new gate passes all three, the old one refuses all three, and the new one refuses them too once the kept shell is dropped. So decision 24 is not enough. No build today is wrong, since the archives are the same bytes; it would hide a later fault in `to_scene`.
2. **Lost Site markers go unnoticed.** `bowl_report` (`analyzer/bowl_gate.py:72`) takes the Sites' points from the scene when it has any marker at all, and every scene has its safe point. Drop only the Sites' markers and the gate passes with none checked; the old gate worked them out from the spec. Today the two agree (8 of 8 and 1 of 1).
3. **The open ground's tests don't run what the pipeline runs.** `tests/test_site_builds.py:211` says it does, but hands `bowl_report` a TER, so it judges trees and Sites placed again, not the ones that ship. No test in the repo plants a fault in a wilderness's shipped objects, or a material that differs from the kept shell's.
4. **The texture budget test fails in full runs, twice out of two here.** It measures CPU time, which its docstring says load can't swing; it does. The second failure had none of this check's builds beside it.
5. **Older than the phase, the same in both gates:** a Prop model's mesh swollen 6 times passes when the decor stage's verdict is reused (`placed_key` leaves the mesh out); a safe point far off the map passes in a plain dungeon or wilderness (the nearest floor is taken); a solid wall standing inside a room passes.

Holes 1 to 3 were fixed after the check. `test_a_kept_shell_does_not_hide_a_panel_that_ships_as_a_plain_wall` (hole 1) and `test_the_gate_reads_the_sites_that_ship` (hole 2, and a barn moved over the hut's doorway) both fail on `7f808db7`; `test_builds_pass_the_gate_with_sites` now judges the build's scene, as the pipeline does (hole 3). Holes 4 and 5 stand.

#### The fixes, checked again

At `2c6acec9`, by the session that found the holes, with its own scripts. The gate and full suites over it wait on the lead's runs.

- **Hole 1 is closed.** A panel that ships as a plain wall is refused at seeds 3026, 3029, 3044, 3047, 3051 and 3086, and the clean builds pass. On five zones (three dungeon kinds, a city, one-way walls) the walk reads nothing from the mesh that `mesh_print` leaves out, and moving a vertex, turning a triangle or changing its material or solid flag each changes the print.
- **Kept shells are still used.** On the same five the gate takes the decor stage's shell and walks nothing itself, and that shell equals a fresh one in every result. Four outdoor dungeons' Props rebuilds needed no fresh walk in the gate either.
- **Hole 2 is closed, and no good zone was refused.** 11 open-ground builds, 9 Props rebuilds from disk, 3 wildernesses with re-rolled Sites and a version the old code saved all pass. Losing one Site point or all of them is refused, and so are points moved away. Over 33 more plans (353 points) the names are unique and the same after a spec is saved and loaded.
- **The two new tests fail** with the analyzer files of `7f808db7` and pass with the fix.
- **Left over, small:** a scene that has lost every marker, its safe point too, is taken for an archive read back, so the plan's points are judged and it passes. A lost safe point marker alone passes as well. The start of the phase had no markers to lose.

Not checked: Godot itself, the RoF2 client, and `texture_preview_fallback` through a whole build (no test asserts it any more; an undecodable picture now stops the build instead).
