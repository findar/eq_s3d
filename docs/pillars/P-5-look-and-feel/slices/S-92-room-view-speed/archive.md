# Archive — S-92 Room view speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The server loads the room view's models and warms the newest build's floor at start: first open 1.9 to 0.14 s, a reroll at once 2.1 to 0.34 s, same verdicts | `1cdcd137` |
| 2 | The map writer hands its spec to `extract_outline`; 254 map files over 80 builds identical | `d69091e7` |

## Decisions

1. **Room view speed is step 92** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The room view's loads and the newest build's floor warm at Server start** (task 1): `_lifespan` starts `_room_view_start`, which runs `room_view.preload` (trimesh, the shipped catalogue, the install's model importer: `room_view.meshes_for` over `builder._importer`), then the newest build's inputs, kept models and floor warm. The loads, the build cache and each model read take a lock, so a draw during the start waits for them rather than reading them alongside. First open 1.9-2.0 s to 0.13-0.14 s; a reroll at once 2.1-2.2 s to 0.32-0.36 s; same verdict.
3. **A reroll still joins a running floor warm** (task 1), not judging alongside as the card proposed: profiled, its own judging is the same work (floor samples, edges, block labels, the other Props' cover), so on one GIL both would only run slower. The warm moves to the Server's start instead.
4. **Owns widened to `generators/decor/room_view.py`** (task 1): it is the stock-model loader the route uses (`Meshes`, `meshes_for`), and it gains `preload` and `built_keys`. The Server's `_lifespan` (one thread start) is outside "the room view route only" too.
5. **The map writer hands its spec to `extract_outline`** (task 2): seeds 1-20 of a gated outdoor dungeon, a gated wilderness, an ungated outdoor dungeon and an ungated dungeon (the path that reads with no surface): 254 map files, all byte-identical to master.

## Follow-ups

- A build on disk that isn't the output root's newest, and that this Server didn't build, still has its floor made after its first open: a reroll sent at once then waits 2.1 s (open 0.5 s). Warming a build when the web app shows it, or the newest few at start, would cover it.
