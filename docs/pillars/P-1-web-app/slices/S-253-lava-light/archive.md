# Archive — S-253 Lava light

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `lavaPoolLights`: one warm point light over each lava pool from the sidecar's lava regions (strips grouped into pools), reach by size, at most 4 per zone, none without lava | `2126f1a0`, `f2aabd68` |

## Decisions

1. **Lava light is step 253** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **One light per pool, not per region** (task 1, `web/src/scene.ts` `lavaPoolLights`): a pool's strips (`ALV_lava_<n>`, `ALV_lava_<n>_<k>`) join by their `lava_<n>` stem; the light hangs 14 u over the regions' top at the strips' area-weighted centroid, reach 6x the half-diagonal in 120..600 u, decay 2, intensity reach²/6, no shadows; at most 4 per zone, largest first. Its own group, always on (not the Lights marker toggle).
3. **Task 1 added `tests/test_lava_light.py`** (the card's "their tests"): the builder bundled for node, as `test_web_panel` does, on a seed-1 lava forge's sidecar and a plain dungeon's.

## Follow-ups

- The lights are not yet looked at in the browser: their warmth and reach against the pit walls want the user's eye.
- A flicker (a slow intensity wobble) would sell the glow more; left out to keep the loop cheap.
