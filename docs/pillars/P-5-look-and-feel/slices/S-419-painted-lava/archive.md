# Archive — S-419 Painted lava

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Painted lava is step 419** (the user, 2026-12-12: "can you find out everything related to the textures and appropriately work towards those tasks?"). Picked from the texture open items as the one that ships a debug tile today and needs no decision from the user.
2. **Lava is a named painting, not a recipe family** (`recipes.PAINTED`): it is ungraded, because the conformance bands are stone Look_Stats and lava's bright melt sits outside every theme band.
3. **Lava is drawn in the pack's liquid style** (the user, 2026-12-12: "We have some good baseline textures from kenneys pack for water. Consider all liquid textures in the original EverQuest and try and align with that style of look and feel"). The first painting (crust plates and cracks, smooth, 256 px) read as a modern texture beside the pack's 64 px water. Stock lava, like stock water and slime, is a swirl of hot veins over a molten body, animated. So the painter takes the pack's own water picture (CC0), turned a quarter and mirrored, and maps its light web to glowing veins: lava now repeats at the water's 64 px, keeps its grain and seam, and the preview draws it sharp (`builder.pixel_art`). No stock texture is copied.
4. **One painter, two settings**: `liquid_lava` 10 % cooled skin, brightened melt (pools read hot); `wild_lava` 55 % skin (ground reads as cooled flow with glowing veins).

## Follow-ups

- Stock lava, water and slime animate (11 % of stock bitmaps, [RESEARCH](../../../../RESEARCH.md)); ours are still. Whether the EQG writer can carry an animated bitmap or a scroll (`e_fSlide1X/Y`, see P-5-182) is unchecked; a slow scroll on all three liquids would be the next step toward the stock feel.

- Integration note for the lead: P-5-85 can close on the look. While auditing, these rows read as already done or moot: P-5-88 and P-5-89 (landed in steps 224 and 285), P-5-136 (rim is `wall_rock`), P-5-137 (step 281), P-5-185 (`room_view` draws flat vertex-coloured quads, no textures).
