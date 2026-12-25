# Archive — S-419 Painted lava

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Lava is painted in the pack's liquid style in place of the labelled placeholder, and flips as a loop in the `.eqg` and the preview | `81367c31`, `47a9ec2f`, `ebbca1bc` |

## Decisions

1. **Painted lava is step 419**. Picked from the texture open items as the one that ships a debug tile today and needs no decision from the user.
2. **Lava is a named painting, not a recipe family** (`recipes.PAINTED`): it is ungraded, because the conformance bands are stone Look_Stats and lava's bright melt sits outside every theme band.
3. **Lava is drawn in the pack's liquid style** (the user, 2026-12-12: "We have some good baseline textures from kenneys pack for water. Consider all liquid textures in the original EverQuest and try and align with that style of look and feel"). The first painting (crust plates and cracks, smooth, 256 px) read as a modern texture beside the pack's 64 px water. Stock lava, like stock water and slime, is a swirl of hot veins over a molten body, animated. So the painter takes the pack's own water picture (CC0), turned a quarter and mirrored, and maps its light web to glowing veins: lava now repeats at the water's 64 px, keeps its grain and seam, and the preview draws it sharp (`builder.pixel_art`). No stock texture is copied.
4. **One painter, two settings**: `liquid_lava` 10 % cooled skin, brightened melt (pools read hot); `wild_lava` 55 % skin (ground reads as cooled flow with glowing veins).

5. **Lava flips 8 frames at 200 ms** (the user, 2026-12-12: "Check and animate it"). Stock lava, water and slime are frame flips. For `.eqg` the community EQGZI tool documents the form: a text file named for the base texture (`test_c.dds` → `test_c.txt`) holding the frame count, the ms per frame and every frame's file, the frames packed beside it ([EQGZI "Animated Textures"](https://vegaseq.com/docs/client/eqgzi/animated-textures/); an EQEmulator forum thread confirms the format and that a count that doesn't match the list crashes the client). Stock later-era water and lava scroll instead (`e_fSlide1X/Y` on `Opaque_MaxWater.fx` and `Opaque_MaxLava.fx`, [EQGZI shader list](https://vegaseq.com/docs/client/eqgzi/shader-list/)), but on their own shaders with normal and environment maps, so the frame flip suits our plain `Opaque_MaxCB1.fx` lava. Not yet seen working in the RoF2 client from this repo.
6. **The loop churns rather than scrolls**: two webs from the water picture each move round a 2 px circle, opposite ways, so the eighth frame leads back to the first and lava creeps rather than slides. Cooled skin stays put.

## Follow-ups

None. The lava's texel size beside the floor's was filed later, from a look: [P-5-395](../../OPEN.md#p-5-395).

## Notes

- **Look in the client**: [step 499](../../../P-9-engineering/slices/S-499-opens-in-both/tasks.md)'s walk in the client covers it. Load a `lava_forge` zone in RoF2 and see the lava flip. If the client ignores the `.txt`, the lava stands still (frame 0) and nothing else changes.
- **Water and slime** can flip the same way (frames from the pack's water picture, as lava's are); the preview's water already moves (step 51's scroll), slime doesn't.
- **Size**: each frame is an uncompressed 256 px DDS (256 KB), so a lava material adds about 1.8 MB to the `.eqg`. DXT1 (stock's format) would cut that eightfold.
- The viewer's flip (`applyFrameFlips`) and its test (`tests/test_frame_flip_view.py`) weren't run here: the frontend's packages aren't installed on this machine.

- Integration note for the lead: P-5-85 can close on the look. While auditing, these rows read as already done or moot: P-5-88 and P-5-89 (landed in steps 224 and 285), P-5-136 (rim is `wall_rock`), P-5-137 (step 281), P-5-185 (`room_view` draws flat vertex-coloured quads, no textures).

**Superseded for the pool (2026-12-15).** A lava pool's `liquid_lava` is now painted as S-421's liquid `lava`: this step's heavy fire with crust spots that come and go, 16 frames at 220 ms. `wild_lava` is unchanged. See [S-421](../S-421-painted-liquids/archive.md).
