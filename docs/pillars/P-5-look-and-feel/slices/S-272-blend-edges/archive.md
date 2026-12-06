# Archive — S-272 Blend edges

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `texture_manifest` lists a blend by its first texture's mode with both textures in a `blend` field (seed 7: 9 entries `procedural` to `library`) | `9148717a` |
| 2 | `wall_quads` marks quads over 75 degrees; a wall quad neither fades nor lends its layer: blend quads 338 to 234 (seed 224), 334 to 227 (seed 31337), none over 75 degrees | `a455b433`, `4557e2cb`, `2edd8533` |

## Decisions

1. **Blend edges is step 272** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A blend entry takes its first texture's material's mode** (task 1): `texture_manifest` lists a blend's two textures in `blend` and gives it the `texture_mode` (and, for `library`, the `library_png`) of the material whose texture is its `e_TextureDiffuse0`; the second texture is its own entry.
3. **A wall is a quad whose steeper triangle is over 75 degrees, and it lends no layer** (task 2): `wall_quads` marks it; `ground_blend` treats it as no ground layer, so it doesn't fade and the corners round it show only the gentle quads' layers. Not blending the wall quad alone changed nothing (rock ranks first, so a rock wall never faded); the step is that the quads at a wall's foot no longer fade into it. Seeds 224 / 31337: blend quads 338 to 234 and 334 to 227.
4. **Widened Owns** (task 2): the wild goldens in `tests/test_site_builds.py` (STEP9, STEP10) and `tests/test_layout_engine.py` (wilderness); the TER alone moved.

## Follow-ups
