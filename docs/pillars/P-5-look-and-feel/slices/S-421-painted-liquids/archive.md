# Archive — S-421 Painted liquids

## Decisions

1. **Liquids are chosen by texture, not by material name.** The geometry, regions, edits and collision rules all know `liquid_water` and `liquid_slime`; renaming them would touch all of that. The material keeps its name and its texture names the liquid (`builder.paint_name`).
2. **The user picked the set** (2026-12-12): lake, sea, swamp, bog mud, tar, hot spring, moonwell, sewer, holy water, the three dye vats, green slime, blood, dark water, acid, ectoplasm, mana and void are approved (`recipes.LIQUID_LOOKS`). Harbor water, quicksilver and molten gold were dropped. Icy water, fountain, ale, venom, the lava redraw and liquid mithril are drawn for review and not yet in zones. Lava keeps S-419's painter.
3. **Which zone gets which**: a city's water is sewer water; a wilderness or outdoor dungeon's is lake water; a dungeon's water by archetype (temple holy water, tomb ectoplasm, wizard's lair mana, corrupted sanctum void, sunken ruin sea water, warren swamp water, else dark water); slime by archetype (corrupted sanctum blood, warren bog mud, mine acid, lava forge tar, else green slime). Hot spring, moonwell and the dye vats have no place in the generator yet.
4. **A painted liquid is drawn before any library picture** (`factory.get_provider`), since the pack's water would otherwise win for `liquid_slime`.

## Follow-ups

- **Look in the client**: the frame flips are the EQGZI form, still not seen working in RoF2 (S-419).
- Places for hot springs, fountains, moonwells and dye vats.

## Transparency (2026-12-12)

The user, 2026-12-12: "everquest sometimes allows transparency in their textures, can we see if we could possibly incorporate that into some of ours". What the community docs show (EQGZI shader list, eqoxide's material mapping): `.eqg` materials choose by shader. `Alpha_*` shaders blend by the diffuse DDS's alpha channel, `Chroma_*` cut out texels by it (the EQGZI note on a canopy: "white becomes alpha"), `AddAlpha_*` add. Stock diffuses that use them are 32-bit or DXT5, which keep alpha. The zone water was already on `Alpha_MaxCB1.fx` with alpha fixed at 255, so writing a real alpha is the whole change. Not yet seen in the client: how it sorts against other see-through faces, and whether the frame-flip list keeps each frame's alpha. Moderate confidence; the user checks in game.

**Round 4 (2026-12-12).** The user approved venom and asked that every liquid's bubbles be small and slight like venom's, so swamp water, bog mud, tar, hot spring, sewer water and green slime now use `scatter_bubbles` (random place, size and timing over the whole texture) in place of the old per-tile bubbles and tar's blisters. Brewery vats (ale) were dropped after two rounds. The lava preview was redrawn as a "reverse bloom": over the accepted heavy fire, spots of crust harden and darken, grow to about the round-3 plate size, then sink back and shrink away, each at its own place and start; it is still a preview, and zones keep S-419's lava.
