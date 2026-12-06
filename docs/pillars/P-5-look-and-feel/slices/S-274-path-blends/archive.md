# Archive — S-274 Path blends

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The zone line's road (`wild_zoneline`, the only path drawn on ground) ranks above every ground layer in `ground_blend` (`PATH_REGIONS`), so the ground beside it fades into it; the road keeps its width, walls still cut hard; Districts have no open edge on ground (measured 0): road quads blended 0-9 to 34-56 per build | `d09c1d45`, `d5422be9`, `25f8627a` |

## Decisions

1. **Path blends is step 274** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The zone line's road is the only path over ground, and it keeps its quads** (task 1): a wilderness draws no other path on its heightfield, so `PATH_REGIONS` (`zoneline_gap`) ranks above every ground layer in `ground_blend`; the ground quads beside it fade into it (`<ground>2wild_zoneline`), step 272's wall rule kept. Seeds 224 / 31337 with N=zoneline: 55 meetings, all blended (were 0 / 4); outdoor dungeon 1 / 7 hosts: 39, all (were 0).
3. **No District edge lies on ground** (task 1): a District partitions the room graph and its rooms are the dungeon's mesh (inside the hill for an outdoor dungeon), so there is no open District edge over ground material to blend; 0 on every build measured. The Mouth's floor is a threshold and stays hard (step 247's table).
4. **Widened Owns** (task 1): `tests/test_material_names.py`'s wilderness golden (seed 7, N=zoneline: the TER's corner copies and blend ids alone).

## Follow-ups

- The road's fade (zone line meeting grass and mud) is not looked at in 3D.
