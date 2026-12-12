# Archive — S-419 Painted lava

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Painted lava is step 419** (the user, 2026-12-12: "can you find out everything related to the textures and appropriately work towards those tasks?"). Picked from the texture open items as the one that ships a debug tile today and needs no decision from the user.
2. **Lava is a named painting, not a recipe family** (`recipes.PAINTED`): it is ungraded, because the conformance bands are stone Look_Stats and lava's bright melt sits outside every theme band.
3. **One painter, two settings**: `liquid_lava` 45 % crust (pools read hot), `wild_lava` 75 % crust (ground reads as cooled flow with glowing cracks).

## Follow-ups

- Integration note for the lead: P-5-85 can close on the look. While auditing, these rows read as already done or moot: P-5-88 and P-5-89 (landed in steps 224 and 285), P-5-136 (rim is `wall_rock`), P-5-137 (step 281), P-5-185 (`room_view` draws flat vertex-coloured quads, no textures).
