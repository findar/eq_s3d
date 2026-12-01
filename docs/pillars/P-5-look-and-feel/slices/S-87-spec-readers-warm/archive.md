# Archive — S-87 Spec readers and warm

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `mapgeom.extract_outline`, `bowl.check_bowl` and `build._reached_faces` build their walk surface with the spec; 440 files over 40 builds byte-identical | `da09bb3c` |
| 2 | Opening a room view draws first, then warms the floor: first open 2.5-2.9 s to 2.1-2.4 s | `80ae2255` |

## Decisions

1. **Spec readers and warm is step 87** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The generator readers take `spec=`, optional** (task 1): `mapgeom.extract_outline` (its fallback), `bowl.check_bowl` and `build._reached_faces` build the walk surface with the spec; `None` reads a mesh with no Features (the hand-made test meshes), so unlike the step 76 surveys they don't refuse. Wilderness and outdoor dungeon builds, seeds 1-20 each: 440 files, all byte-identical to master.
3. **Owns widened by one line in `wilderness/build.py` `bowl_report`** (task 1): it passes its spec to `check_bowl`, the reader's only caller in `generators/`. That is the path where it read wrong: `outdoor_dungeon_report` without a parsed TER hands the bowl no surface.
4. **The warm starts after the open's draw** (task 2): a room opened as built draws, then starts the warm; a redraw (decor seed, control, layers) still starts it and joins it first. Open 2.5-2.9 s to 2.1-2.4 s; the floor is ready about 1.9-2.0 s after the open answers, and a reroll then takes 0.37-0.39 s with the same verdict.

## Follow-ups

1. A reroll sent at once after a room view opens now waits for the whole warm: 2.2-2.6 s, against 0.8-0.9 s when the warm ran beside the draw. It only happens when the reroll comes within about 2 s of the open.
2. `pipeline._write_map_artifacts` still calls `extract_outline` without the spec (outside this slice's Owns). Today it always hands in the gate's surface, so the fallback never runs there; passing `spec=spec` would cover it if it ever got no surface.
