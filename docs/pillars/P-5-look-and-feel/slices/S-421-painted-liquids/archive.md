# Archive — S-421 Painted liquids

## Decisions

1. **Liquids are chosen by texture, not by material name.** The geometry, regions, edits and collision rules all know `liquid_water` and `liquid_slime`; renaming them would touch all of that. The material keeps its name and its texture names the liquid (`builder.paint_name`).
2. **The user picked the set** (2026-12-12): lake, sea, swamp, bog mud, tar, hot spring, moonwell, sewer, holy water, the three dye vats, green slime, blood, dark water, acid, ectoplasm, mana and void are approved (`recipes.LIQUID_LOOKS`). Harbor water, quicksilver and molten gold were dropped. Icy water, fountain, ale, venom, the lava redraw and liquid mithril are drawn for review and not yet in zones. Lava keeps S-419's painter.
3. **Which zone gets which**: a city's water is sewer water; a wilderness or outdoor dungeon's is lake water; a dungeon's water by archetype (temple holy water, tomb ectoplasm, wizard's lair mana, corrupted sanctum void, sunken ruin sea water, warren swamp water, else dark water); slime by archetype (corrupted sanctum blood, warren bog mud, mine acid, lava forge tar, else green slime). Hot spring, moonwell and the dye vats have no place in the generator yet.
4. **A painted liquid is drawn before any library picture** (`factory.get_provider`), since the pack's water would otherwise win for `liquid_slime`.

## Follow-ups

None.

## Notes

- **Look in the client**: the frame flips are the EQGZI form, still not seen working in RoF2; [step 499](../../../P-9-engineering/slices/S-499-opens-in-both/tasks.md)'s walk in the client covers it.
- Places for hot springs, fountains, moonwells and dye vats.

## Transparency (2026-12-12)

The user, 2026-12-12: "everquest sometimes allows transparency in their textures, can we see if we could possibly incorporate that into some of ours". What the community docs show (EQGZI shader list, eqoxide's material mapping): `.eqg` materials choose by shader. `Alpha_*` shaders blend by the diffuse DDS's alpha channel, `Chroma_*` cut out texels by it (the EQGZI note on a canopy: "white becomes alpha"), `AddAlpha_*` add. Stock diffuses that use them are 32-bit or DXT5, which keep alpha. The zone water was already on `Alpha_MaxCB1.fx` with alpha fixed at 255, so writing a real alpha is the whole change. Not yet seen in the client: how it sorts against other see-through faces, and whether the frame-flip list keeps each frame's alpha. Moderate confidence; the user checks in game.

**Round 4 (2026-12-12).** The user approved venom and asked that every liquid's bubbles be small and slight like venom's, so swamp water, bog mud, tar, hot spring, sewer water and green slime now use `scatter_bubbles` (random place, size and timing over the whole texture) in place of the old per-tile bubbles and tar's blisters. Brewery vats (ale) were dropped after two rounds. The lava preview was redrawn as a "reverse bloom": over the accepted heavy fire, spots of crust harden and darken, grow to about the round-3 plate size, then sink back and shrink away, each at its own place and start; it is still a preview, and zones keep S-419's lava.

**Round 5 (2026-12-15).** The user reviewed the scene video. Approved as they were: lava, moonwell, holy water, dark water, acid, ectoplasm, void and fountain water. Changed:
- New whole-texture effect `blooms`: spots at random places and times that grow and shrink (like the lava's crust) or fade in and out in flat steps, riding a fall's run. Effects can now name the `forms` they draw on.
- New fall styles: `flow` (the pool's own surface run straight down, like the lava's fall) and `runnels` (lanes sliding at three paces, with light catching their crests).
- Swamp water is now see-through (0.3 pool, 0.5 fall), falls like lake water, and keeps a few pale scum chunks.
- Bog mud, tar and green slime fall as `flow` with chunks coming and going (mud brown, tar near black, slime dark and light green spots fading in and out).
- Tar: lower emboss, a dimmer top colour and a higher gloss threshold for fewer highlights; its bubbles pop with a broken ring at a random time.
- Hot spring: the steam blobs are gone, replaced by more small bubbles and fizz.
- Sewer water's pool gets small dark waste bits fading in and out; its fall is unchanged.
- Dye vats (all three colourways) fall as streaks of the second dye, not the marbling.
- Blood falls in `runnels`.
- Mana runs at 80% speed (pool 150 ms, fall 125 ms).
- Icy water is slower (pool 320, fall 180), with about half the floes, and ice chunks form and melt on its fall.
- Venom's fall drops the sheen pattern for a plain sheet with the sheen's green as highlights coming and going.
- Liquid mithril ("looks bad") was redone: the stepped smooth slab and its single sweep are gone; it is now a rippling silver caustic web with a light emboss, soft white highlights that fade in and out and a few star glints, falling as a slow silver sheet.

**Round 6 (2026-12-15).** Approved as they were: swamp water, hot spring, sewer water, mana and icy water. The user's general rule: a fall should not reuse its pool's base texture, and falls read lighter than their pools. Changed:
- New `fall_lift` on a liquid lifts its fall's tone toward the light end.
- New fall style `ooze` gives a thick liquid its own fall: broad soft columns with lumpy mottling and a wet sheen, sliding slowly. Bog mud, tar and green slime use it in place of `flow`.
- `blooms` can now have soft edges (`soft`), be round (`lobes` 0), fade smoothly (`smooth`) and take a set stretch on a fall.
- Bog mud and tar falls have soft clumps that blend in. Slime's falling spots are round and fade smoothly.
- The tar pool is near black, with a darker ramp, a higher gamma and less emboss, and its popping bubbles are rare (0.5 a tile).
- Dye vat falls carry the second dye as smooth vertical waves that sway as they fall: indigo's yellow, saffron's red, crimson's blue.
- Blood falls as a deep red sheet like the sewer fall, solid, with dark clots carried down it. Runnels are no longer used.
- Venom's falling highlights are half as large, darker, and fade in and out slowly and smoothly.
- Liquid mithril's fall is a silver sheet like the sewer fall, with pale streaks carried down it in place of the pool's highlights and glints.

**Approved and in zones (2026-12-15).** The user approved round 6 ("looks good, let's move forward with these"), so every painted liquid is approved. The 23 looks in `LIQUID_LOOKS` were already what zones draw. A dungeon's lava pool (`liquid_lava`) now draws the painted liquid `lava`, not S-419's `lava` recipe: the same heavy fire with crust spots that come and go, on its own 16-frame loop at 220 ms a frame. Its crust is scattered over the whole 256 px texture, so it no longer repeats at the pack's 64 px. The wilderness's lava ground (`wild_lava`) keeps S-419's recipe.
