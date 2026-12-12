# Archive — S-421 Painted liquids

## Decisions

1. **Liquids are chosen by texture, not by material name.** The geometry, regions, edits and collision rules all know `liquid_water` and `liquid_slime`; renaming them would touch all of that. The material keeps its name and its texture names the liquid (`builder.paint_name`).
2. **The user picked the set** (2026-12-12): lake, sea, swamp, bog mud, tar, hot spring, moonwell, sewer, holy water, the three dye vats, green slime, blood, dark water, acid, ectoplasm, mana and void are approved (`recipes.LIQUID_LOOKS`). Harbor water, quicksilver and molten gold were dropped. Icy water, fountain, ale, venom, the lava redraw and liquid mithril are drawn for review and not yet in zones. Lava keeps S-419's painter.
3. **Which zone gets which**: a city's water is sewer water; a wilderness or outdoor dungeon's is lake water; a dungeon's water by archetype (temple holy water, tomb ectoplasm, wizard's lair mana, corrupted sanctum void, sunken ruin sea water, warren swamp water, else dark water); slime by archetype (corrupted sanctum blood, warren bog mud, mine acid, lava forge tar, else green slime). Hot spring, moonwell and the dye vats have no place in the generator yet.
4. **A painted liquid is drawn before any library picture** (`factory.get_provider`), since the pack's water would otherwise win for `liquid_slime`.

## Follow-ups

- **Look in the client**: the frame flips are the EQGZI form, still not seen working in RoF2 (S-419).
- Places for hot springs, fountains, moonwells and dye vats.
