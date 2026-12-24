# Archive — S-340 Hidden wall ends

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A one-way panel solid once passed (its far face `flags` 0); shortcut and climax panels hidden at both ends; one-way drawn on the Map | `bafba310` |
| 2 | Acceptance: step 340's looks (the section left the look list on 2026-12-23, its game check passed) | `73dc493c` |

## Decisions

1. **Hidden wall ends is step 340** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A one-way panel is the slab with a solid far face**: both planes in the wall's texture; the plane facing the way
   in passable, the plane facing the way out `flags` 0. It passes only if the RoF2 client collides a face from its
   front alone (S-325 design section 4, kind 3); the look's in-game test (340.4) checks it. Step 329's see-through
   kind is no longer built.
3. **A back door is a place, not a new field**: `geometry.hidden_ends` gives a `shortcut` or `climax` panel both
   doorways (`HIDDEN_BACK_DOORS`); `HiddenWall.end` still names the room a one-way door is walked into, so
   `panel_arc`, `gate_oneway`, `hidden_ways` and `edits.solvable` are unchanged. A back door is placed only when both
   doorways are clear; the sidecar has one `hidden_walls` record per panel.
4. **Owns widened, minimally:** `analyzer/traverse.py` `build_walk_surface` never reads a `hidden_` face as a wall
   (`_hidden_faces`), so the walk gate reads a one-way panel open, as it read every panel at step 329 (the room graph
   holds the way); without it the solid far face cut the corridor. `generators/zone_spec.py`: the `HiddenWall`
   docstring only. `geometry.breach_rim_end` reads `hidden_ends`. No `web/src` change: the map dialog takes the new
   legend row and colour from the SVG.

## Follow-ups

- A prompt asking for a visible one-way wall (step 329's see-through kind) is not read: `HiddenWall` has no field for
  it, and the words live in `ai/`.
- If the client collides a face from both sides, a one-way panel blocks both ways: rebuild it (acceptance 340.4).
- The server's `.map` keeps the solid far face, so NPCs never path through a one-way panel.
- The in-game check of a one-way wall (340.4) is held with the other game checks: [P-3-29](../../../P-3-rof2-eqemu/OPEN.md#p-3-29), [P-3-30](../../../P-3-rof2-eqemu/OPEN.md#p-3-30) (both closed 2026-12-23: passed on the owner's word that the export works in the client).
