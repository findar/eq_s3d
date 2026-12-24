# Archive — S-343 Dirt drifts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Drifts by cause: Drifts by cause, the same field down a stair tower | `867d45d5` |
| 2 | Lip and fall: A spill falls stark then fast, the blend grid refined, a lip at the tiles' edge; A lip's bare top gives a blend face showing nothing its floor back; A lip only on a floor whose dirt fades, and none where something else would not rise with it | `dfcca0c6`, `0fc4d3c8`, `b19575e2` |
| 3 | Acceptance section | `d926f415` |
| 4 | The look: dropped 2026-12-21: replaced by step 356; 343.1's walls are P-5-380 | — |

## Decisions

1. **Dirt drifts is step 343**. Opened from open items whose files no step in flight owns.
2. **Drifts are a cause field, not wave function collapse** (task 1). `covered.drift_cause`: nearness to the walked lines between a room's doors (`walk_lines`), to its walls (most in its corners), a little in the open; a hall or stair is `HALL_CAUSE` everywhere, and a room's causes ease into it within `DOOR_EASE` of a door. Domain-warped low-frequency noise (`drift_lobes`) bends the edges, less in halls (`HALL_LOBE`) so every level of a stair tower keeps its share. The 13 u octave is gone from the drifts (it made the small blobs); a ruin's ragged edge keeps `fade_noise`.
3. **"Bare and dirty both" is read on the weights** (task 1): a small room its three walked lines cross (seed 2031 room_5) wears a little dirt nearly everywhere, so the S-338 test now asks for a corner under 0.05 and one over 0.5 in each room, not a face of each material.
4. **A spill falls as an exponential** (task 2, `covered.spill_fall`): whole at the door, down by 1/e every `SPILL_FALL` (a fifth) of the reach, none at the reach. Its ragged edge stretches the distance (`RUIN_RAG` 0.5, none at the door or the reach), so the fall stays monotone; the S-338 test's raggedness is read where the fall is half way, now near the door.
5. **The blend grid is refined where the weight changes fast** (task 2, `MeshBuilder._refine_fade`): an edge of a cut piece whose ends differ by more than `FADE_STEP` (0.1) is halved in both its faces, 3 rounds at most, no edge under `FADE_MIN` (1 u) halved. `_close_cuts` now carries the second UV (the weight) into the corners it inserts.
6. **The lip is the floor itself, cut and lifted** (task 2, `MeshBuilder._lay_lips`): at a built room's door whose corridor floor there is natural and which is no breach (`lip_doors`), in a room whose floor fades (a ruin's spill, an abandoned floor's drifts), and where nothing else has a corner in its rise (a Feature's foot, a flood), the floor is cut on the lip's lines and every corner there rises by the lip's profile (a function of position, so a T-junction the floor had stays closed), `LIP_H` 0.35 u over `LIP_TOP` 1.5 u, 0.7 u bevels (27 degrees); laid before the fades, its top bared after them (`_bare_lips`). No step rule was needed in `analyzer/traverse.py`. A plain room keeps its door flush: on every such door the lip broke `test_properties_layout::test_flush_openings` (the opening's floor is the room's floor) and, before the guard, opened seams the gate rejected (lava forges, bridge dungeons).
7. **Owns widened in `generators/geometry.py`** (task 2): `add_room` (hard covers, then lips, then fades), `_close_cuts` (the weight carried), and the new `lip_doors`, `_lay_lips`, `_bare_lips`, `_refine_fade`.

## Follow-ups

- A laid corridor whose floor ends against a natural room's floor has no lip; only a built room's door to a natural corridor floor has one, and only where the room's floor fades. A plain room's door to a rough or cave link has none (the flush-openings property holds there).
- The refined fades raise the floor's face count again (seed 2031's faded faces about 8.6k to 20k; seed 2005's spill 752 to 1679).
- A steep drift edge (seed 2031 room_11, beside its walked line) still steps 0.45 between corners where the grid stops at 1.5 to 1.9 u edges.
- The warren and temple's drifts keep some small patches (16 to 13 over seeds 2001-2040, against 16 to 5 in the mine and temple).
- Wave function collapse may still suit choosing which tiles are cracked or missing (the lead's answer at 338.1).
- Not looked at in the RoF2 client, and the lip not walked there.
