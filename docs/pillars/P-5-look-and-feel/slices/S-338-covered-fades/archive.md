# Archive — S-338 Covered fades

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Covered floors back: Covered floors fade in drifts and door spills | `7e76e486` |
| 2 | Fade from the door: Covered floors fade in drifts and door spills | `7e76e486` |
| 3 | Acceptance section: Step 338 covered fades | `aca74283` |
| 4 | The look: dropped 2026-12-21: replaced by step 356 | — |

## Decisions

1. **Covered fades is step 338**. Opened from open items whose files no step in flight owns.
2. **No commit dropped seed 2031's cover** (task 1). The temple wore one quarter-cover picture on every tile at `faff271a` and `d2feff77`; it read as a plain pattern. The fix is drifts, not a restore.
3. **Drifts and spills are per-vertex fades on the stock blend shader** (`Opaque_MPLBlendNoBump.fx`, weight in the second UV, TER version 3), as the wilderness does. `MeshBuilder._fade_faces` cuts the floor on a 6 u world grid where the weight changes. Blend materials are named `<second>2<floor>` and stay out of `spec.materials`; no change in `generators/textures/` was needed.
4. **Owns widened in `generators/geometry.py`** beyond the corridor and stair floor: `add_room` (routes fades to `_fade_faces`), `_close_cuts` (a `skip` set), new `_blend_id` and `_fade_faces`, and `to_ter` (version 3 and neutral vertex colours when a blend is there).
5. **A ruin's spill is the corridor's own floor** (`_end_floor`), not the room floor's dirt cover, so the door shows no line. Where two blends' doors are about equally near, each is whole only where its door is `FADE_PART` (12 u) nearer.

## Follow-ups

- Two spills of different grounds whose doors are close still meet with a short line (warren seed 2005 room_3: 24.5 u on the door lines).
- The room view (`web/src/roomview.ts`) does not apply the blend; only the main viewer's `applyGroundBlend` does.
- An abandoned room's door to natural rock (the mine's passage) keeps its line at the door.
- The blend was not looked at in the RoF2 client.
- The fades raise the floor's face count (seed 2031's temple: about 1.6k to 11k faces).
- A breach's dirt strip and a collapse's rubble patch still meet the tiles on the tile grid (S-281 covers).
