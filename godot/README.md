# Walk an exported zone in Godot

A small Godot project that puts you inside a zone exported with `--gltf`. It holds no zone and no
EverQuest art: only two scripts and a scene.

1. Get **Godot 4.8, Standard** from <https://godotengine.org/download>. It is a zip with no
   installer: unzip it anywhere and run it.
2. In its project manager press **Import**, pick this folder's `project.godot`, and open it.
3. Copy an exported `.glb` into [`zones/`](zones/README.md) and let the editor import it.
4. Press **Play** (F5).

The newest `.glb` in `zones/` is the one you walk, from its own start point. So a later export is
one more copy, then Play. The exported file is `<build folder>/gltf/<name>.glb`; the `.glb` one
folder up is only the browser's preview and has no solid walls.

| Key | Does |
|---|---|
| W A S D, mouse | walk and look |
| Space, Shift | jump, run |
| F | fly through walls, and back |
| R | back to the start |
| Esc | free the mouse; a click takes it again |

Ladders can't be climbed (fly instead), and water and lava stand still.
