# Archive — S-101 Tunnel bar

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | No plan stands past `plan_dungeon`'s bar: a long plan tries its nearer Entrance (a scarp host's Mouth), then the fallbacks, all held to the bar, else `EntranceError`; past the bar 2 to 0 of 1711 plans, 1709 byte-identical | `766f49c3` |
| 2 | `record_worlds.py`'s spare-point comment matches step 94's points; `linear.toml` already listed (`9f9b535f`) | `7fe6351c` |

## Decisions

1. **Tunnel bar is step 101** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Task 2's Owns widened** to `tests/test_site_points.py` (a comment only): its spare test's comment said
   "outdoor_river's two spares" too; since step 94 (`f203425a`) the recording holds site5 alone. P-7-61 needed no
   edit: `9f9b535f` (S-86 task 3) already lists `linear.toml` in `docs/TOPOLOGY_RULES.md` and
   `rules/topology/README.md`.
3. **No plan stands past the bar; one that can't get under it is refused** (task 1, `plan_dungeon`): when no try
   plans under it, each long plan's nearer Entrance (a scarp host's Mouth where its cliff opening runs past it) is
   tried shortest first, then the dropped-room, crossing and lowered fallbacks, all held to the bar; else
   `EntranceError` (the pipeline draws a fresh seed). Of step 94's 1711 plans, 2 change: dragon 30 seed 3 (cliff
   413 u to Mouth 116 u) and giant 5 seed 21 (396 u, refused: its rooms sit 150 u under the scarp's foot, every
   try's Tunnel 396-565 u); 1709 are byte-identical. Task 1's Owns widened to `plan_entrance`'s new `cliff`
   keyword (same file).

## Follow-ups

- **A refused plan costs a fresh seed** (task 1): 1 of 1711 plans (giant 5 seed 21) is refused where its rooms
  sit too deep under a scarp's foot for any Tunnel within the bar. Lifting such a layout (or a shallower fit on
  scarp hosts) would plan it; not measured how often a generate meets it.
- Neither task looked at in 3D or the client: dragon 30 seed 3's new Mouth (116 u Tunnel).
