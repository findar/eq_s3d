# Step 223: Texture control

[Step 223](../pillars/P-1-web-app/slices/S-223-texture-control/tasks.md) is part of
[P-1, Web app](../pillars/P-1-web-app/PLAN.md). It closes [P-1-44](../pillars/P-1-web-app/OPEN.md#p-1-44) for
[S-223-Req-1](../pillars/P-1-web-app/slices/S-223-texture-control/requirements.md#s-223-req-1).
Waiting on your look ([task 3](../pillars/P-1-web-app/slices/S-223-texture-control/cards/03-look.md)).

## What changed

The Controls have a new **Textures** box with three choices. **Default** is what you had: painted stone in dungeons
and cities, the pixel-art pack on open ground. **Recipe** paints every surface. **Library** draws every surface the
pack has a picture for, dungeons and cities too. Before, seeing a dungeon from the pack needed a second server; now
any build can pick it, and the link keeps the choice.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link, and every link works on the
normal look server. The Textures box is in the Controls panel, in its own group near the bottom.

## 223.1 A temple dungeon from the pack

The same gnoll temple dungeon as [test 219.2](S-219-library-textures.md#2192-a-temple-dungeon-from-the-pack), with
Textures set to Library.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&dungeon_race=gnoll&room_count=8&textures=library&seed=219&generate=1)

- [ ] **[MUST]** Does the Textures box say **Library**?
- [ ] **[MUST]** Do the temple walls look like sandstone bricks and the floors like tan tiles, the pixel-art look, not
      the smooth painted stone?
- [ ] **[MUST]** Does the address bar still say `textures=library` after the zone loads?
- [ ] **[MUST]** Click **⟳ reroll rooms**. Do the new rooms still have the pack's bricks and tiles?
- [ ] **[SHOULD]** Do you like this better than the painted stone of 223.2? (Your answer decides whether the pack
      becomes the default for dungeons: [step 219's follow-ups](../pillars/P-5-look-and-feel/slices/S-219-library-textures/archive.md#follow-ups).)

## 223.2 The same dungeon, painted

The same dungeon and seed with Textures set to Recipe.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&dungeon_race=gnoll&room_count=8&textures=recipe&seed=219&generate=1)

- [ ] **[MUST]** Does the Textures box say **Recipe**?
- [ ] **[MUST]** Are the walls and floors the painted stone you know, not the pixel-art pack?
- [ ] **[MUST]** Is it the same dungeon as 223.1 (same rooms on the Map), with only the surfaces changed?
- [ ] **[MUST]** Does the address bar still say `textures=recipe` after the zone loads?

## 223.3 A city from the pack

A city with Textures set to Library.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=city&textures=library&seed=219&generate=1)

- [ ] **[MUST]** Do the city walls look like sandstone bricks and the streets like paving stones?
- [ ] **[MUST]** Is the sky overhead still the painted sky (the pack has no sky), not a label?
- [ ] **[MUST]** Does the address bar still say `textures=library` after the zone loads?
- [ ] **[SHOULD]** Do you like this better than the painted city of 223.4? (Your answer decides whether the pack
      becomes the default for cities.)

## 223.4 The same city, painted

The same city and seed with Textures set to Recipe.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=city&textures=recipe&seed=219&generate=1)

- [ ] **[MUST]** Are the walls and streets the painted stone and plaster you know?
- [ ] **[MUST]** Set Textures to **Library** and click **Generate**. Does the address bar now say `textures=library`,
      and do the walls change to the pack's bricks?
- [ ] **[MUST]** Set Textures back to **Default** and click **Generate**. Does `textures` drop out of the address bar?

## Known, not this step

- Up close, the pack's pixel art looks soft: the viewer smooths textures. Sharp pixels are
  [step 224](../pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/tasks.md)'s work.
- Describe mode has no Textures box; a described zone draws the default.
  ([archive follow-ups](../pillars/P-1-web-app/slices/S-223-texture-control/archive.md#follow-ups))
- The command line has no textures flag; it uses the server's switch.
  ([archive follow-ups](../pillars/P-1-web-app/slices/S-223-texture-control/archive.md#follow-ups))

<details>
<summary>Reference</summary>

- Request: a top-level `textures` field on `/api/generate` (`"recipe"` or `"library"`; `""` or left out is the
  default; anything else is a 400). It is saved in the version's `request.json`, so a reroll or an edit keeps it.
  The page's link key is `textures` too.
- Mapping: Recipe is Texture_Mode `procedural` (`generators/textures/factory.py` `texture_mode`), Library is
  `library`. The server's `EQ_S3D_TEXTURE_PROVIDER`, when set, wins over the box.
- Measured on seed 7 (5 rooms): a dungeon's 4 materials drew `procedural` under Default and Recipe, `library` under
  Library; a city's floor and wall drew `library` and its sky `procedural` under Library. A rooms reroll of each
  Library build kept `textures: "library"` and drew `library` again.

</details>
