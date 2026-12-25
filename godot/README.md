# Walk an exported zone in Godot

This small Godot project lets you walk around inside a zone exported with `--gltf`
(`python main.py generate ... --gltf`). It holds no zone and no EverQuest art, only two scripts
and a scene.

1. Get **Godot 4.8, Standard** from <https://godotengine.org/download>. It comes as a zip with no
   installer: unzip it anywhere and run it.
2. In the project manager, press **Import**, pick this folder's `project.godot`, and open it.
3. Copy an exported `.glb` into [`zones/`](zones/README.md) and let the editor import it.
4. Press **Play** (F5).

You walk the newest `.glb` in `zones/`, starting from its own start point. To try a later export,
copy it in and press Play again. The file to copy is `<build folder>/gltf/<name>.glb`. The `.glb`
one folder up is only the browser's preview, and its walls aren't solid.

| Key | Does |
|---|---|
| W A S D, mouse | walk and look |
| Space, Shift | jump, run |
| F | fly through walls, and back |
| R | back to the start |
| Esc | free the mouse; a click takes it again |

You can't climb ladders (fly instead), and water and lava don't move.

To open and walk a dungeon of every theme with nobody watching, from the repository's root run
`python scripts/heavy.py run -- python scripts/godot_walk.py --name <run> --godot <Godot 4.8 _console program>`
(or set `EQ_S3D_GODOT`). It prints a table, one row a theme, and exits 1 if any theme fails.
