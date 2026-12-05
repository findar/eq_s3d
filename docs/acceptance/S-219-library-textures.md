# Step 219: Library textures

[Step 219](../pillars/P-5-look-and-feel/slices/S-219-library-textures/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers your ask for "some better placeholder
textures" from [Kenney's Retro Textures Fantasy](../../assets/textures/kenney-retro-fantasy/SOURCE.md), for
[S-219-Req-1](../pillars/P-5-look-and-feel/slices/S-219-library-textures/requirements.md#s-219-req-1) and
[S-219-Req-2](../pillars/P-5-look-and-feel/slices/S-219-library-textures/requirements.md#s-219-req-2).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-219-library-textures/cards/03-look.md)).

## What changed

Outdoor ground and water used to be flat colours with their names written on them (the labelled placeholders of
[step 3](S-3-placeholder-textures.md)). Now they are drawn from Kenney's free pixel-art pack: grass looks like grass,
dirt like dirt, cliffs like rock, water like water. Each texture is tinted a little toward the colour the zone asked
for, so dry grass is paler than green grass. Lava has no texture in the pack, so it keeps its label.

Dungeons and cities still use their own painted stone by default. A switch on the server can draw them from the pack
too (stone walls, sandstone bricks, tiled temple floors), so you can see which you like better.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

The page has no texture switch. Test 219.1 works on the normal look server. Tests 219.2 and 219.3 need the look
server started with the pack switched on for every surface: the lead starts it with
`$env:EQ_S3D_TEXTURE_PROVIDER = "library"` set, and tells you when it is up. Without that, those two links show the
painted stone you know, which is the "before" to compare with.

## 219.1 Outdoor ground from the pack

A small plains zone with a river on its east edge and a zone line to the north.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&edges=N:zoneline,E:river&seed=219&generate=1)

- [ ] **[MUST]** Look at the ground near the start. Is there grass that looks like grass, with no words written on it?
- [ ] **[MUST]** Walk to the river. Does the water look like water, and the river bed under it like wet sand?
- [ ] **[MUST]** Look at the steep slopes and the far mountain rim. Do they look like rock or stone, not grass?
- [ ] **[MUST]** Do the dirt patches and the road to the north zone line look like bare dirt?
- [ ] **[SHOULD]** Is the ground sharp at a normal walking height, not smeared? (Very close up it softens: the viewer
      smooths textures; that's a follow-up.)
- [ ] **[SHOULD]** Does it look better than the labelled placeholders of [step 3](S-3-placeholder-textures.md)?
- [ ] **[SHOULD]** Is the size of the pattern right: grass tufts and pebbles about the size you'd expect next to a
      person, not huge and not too tiny to see?

## 219.2 A temple dungeon from the pack

A gnoll temple dungeon of eight rooms. Needs the look server with the pack switched on (see How to test).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&dungeon_race=gnoll&room_count=8&seed=219&generate=1)

- [ ] **[MUST]** Do the temple walls look like sandstone bricks and the floors like tan tiles?
- [ ] **[MUST]** Do the rough cave-rock walls look like rock, and the ceilings like dark rock?
- [ ] **[MUST]** Does each wall and floor repeat without a visible seam or a line where the copies meet?
- [ ] **[SHOULD]** Are the bricks and tiles a size that feels right next to you (not giant blocks, not tiny dots)?
- [ ] **[SHOULD]** Do you like this better than the painted stone the dungeon has by default? (Your answer decides
      whether the pack becomes the default for dungeons.)

## 219.3 A city from the pack

A city with its default districts. Needs the look server with the pack switched on (see How to test).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=city&seed=219&generate=1)

- [ ] **[MUST]** Do the city walls look like sandstone bricks and the streets like paving stones?
- [ ] **[MUST]** Is the sky overhead still the painted sky (the pack has no sky), not a label?
- [ ] **[SHOULD]** Do you like this better than the painted stone and plaster the city has by default? (Your answer
      decides whether the pack becomes the default for cities.)

## Known, not this step

- Lava keeps its labelled placeholder: the pack has no lava texture
  ([archive follow-ups](../pillars/P-5-look-and-feel/slices/S-219-library-textures/archive.md#follow-ups)).
- The pack has doors, windows, roofs and timber frames that nothing uses yet
  ([archive follow-ups](../pillars/P-5-look-and-feel/slices/S-219-library-textures/archive.md#follow-ups)).
- The page can't switch texture modes; that waits on a page control
  ([archive follow-ups](../pillars/P-5-look-and-feel/slices/S-219-library-textures/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

- Pack: `assets/textures/kenney-retro-fantasy/` (CC0, [SOURCE.md](../../assets/textures/kenney-retro-fantasy/SOURCE.md)),
  read by `generators/textures/library.py`. Every material's pick is the table in the
  [archive](../pillars/P-5-look-and-feel/slices/S-219-library-textures/archive.md).
- Drawing: the 64x64 or 64x128 PNG repeated pixel for pixel to 256x256 (4x4 or 4x2 copies, no resampling), then a
  per-channel gain that moves its mean colour half way (in log space) to the material's base colour; uncompressed
  A8R8G8B8 DDS, as the other providers write.
- Texture_Mode in the sidecar's Texture_Manifest: `library`. Default mode: wilderness ground and liquids that have a
  pick; `EQ_S3D_TEXTURE_PROVIDER=library` adds every dungeon and city surface that has one (the city sky keeps its
  recipe).
- Room surfaces drawn from the pack get their theme's texel density (dungeon wall 24.1 u, floor 28.1 u; city
  14 u per 256 px), so one 64 px copy covers about 6 u in a dungeon and 3.5 u in a city. Wilderness terrain keeps
  its one repeat per 128 u (32 u per copy).
- The viewer draws textures with the browser's smooth filtering (three.js's default), so up close, where one texel
  covers several screen pixels, the pixel art softens; see the archive follow-ups.

</details>
