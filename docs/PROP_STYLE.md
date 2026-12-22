# Prop style bible

How a Prop for this project should look and be built, so a new model sits beside EverQuest's own
and the generator can place it. It is written to be given to whoever makes the model: a person, or
an agent with a modelling or image tool. [The prompt block](#a-prompt-block-for-an-agent) at the end
is the short form to paste into a prompt; the sections before it are the reasons and the numbers.

The same numbers and rules, with the by-kind table of [`PROP_BUDGETS.md`](PROP_BUDGETS.md), are
kept as data in [`styles/art_style.json`](../styles/art_style.json): that is the form the theme
brief (`python scripts/texture_brief.py --theme <theme>`) reads and hands an art tool. A change
goes in the JSON first, then in this guide, so the two never disagree.

Everything here is measured from the stock game or read from the code, not taken from taste:

- triangle counts and texture sizes: [`PROP_BUDGETS.md`](PROP_BUDGETS.md), from the 3,247 models
  EverQuest's zones place as props (the stock catalogue, `git show caa17cca:rules/decor/catalogue.json`);
- sizes and mounts: the same catalogue, each model at the scale the stock zones place it;
- texture looks: measured on 2026-12-21 from the stock props' own textures in an RoF2 install
  (7,653 textures of 2,263 models), with the same four measures the zone textures are graded by
  ([`generators/textures/conformance.py`](../generators/textures/conformance.py));
- the format: [`packs/__init__.py`](../packs/__init__.py) and [`rules/packs.toml`](../rules/packs.toml);
- the painting rules: the texture style guide in [`styles/texture_sheet.json`](../styles/texture_sheet.json) (`style`).

## The look in one paragraph

Classic EverQuest, the original game through Velious, is the default; Luclin and Planes of Power
are the upper edge. A prop is a few simple shapes with a painted texture doing the work: low
polygon, flat faces, edges that read as edges, no bevel on every corner. Light is painted into
the texture from the top left, joints and recesses dark; there is no normal map, no height map, no
light spot and no cast shadow, because the game lights the room. Colour sits in broad areas, not in
fine noise, and nothing is finer than about two pixels at 256 px. It should look made by hand for
a 2001 game, not scanned and not sculpted.

## Shape and triangles

Match the classic and Kunark rows of [`PROP_BUDGETS.md`](PROP_BUDGETS.md), not the limit the pack
check enforces (a warning at 1,500 triangles, refusal over 20,000):

| Prop | Triangles |
|---|---|
| Small clutter (crate, rock, rug, tool, book, food, gem) | under about 100; a crate is often 12 |
| Furniture (chair, table, barrel, chest, bed, bench, shelf) | about 50 to 250 |
| Showpiece (statue, throne, cart, altar, forge, fountain) | up to about 500; 1,000 at most |

- Spend triangles on the silhouette, not on surface detail: a barrel's roundness (8 to 12 sides is
  plenty), a chair's back, a statue's outline. Planks, nails, carving and cracks are painted.
- Flat cards are fine for thin things: a banner, a web, a rug, a plank, a hanging chain's links.
- No hidden faces inside the model, no stray loose triangles, no faces at zero size.

## Textures

| | Stock props (classic to Velious) | Stock props (Luclin and PoP) |
|---|---|---|
| Brightness, middle half | 17 to 36% (median 26%) | 18 to 47% (median 30%) |
| Contrast, middle half | 7 to 15% | 7 to 16% |
| Colour strength, middle half | 20 to 58% (median 35%) | 7 to 36% (median 18%) |
| Fine detail, middle half | 2 to 4% (median 2%) | 3 to 6% (median 4%) |

What that means for a painter: classic props are **dark, strongly coloured and soft**. Most of a
texture is in the bottom third of brightness; colours are rich, not grey; and the picture changes
gently from pixel to pixel. (The measures are defined in the texture sheet's `style.measures`.)

- **Size:** 256 x 256 for most props (2,664 of the 3,247 stock ones top out at 256 px); 512 only
  for a large piece; 128 or 64 for small ones. Every side a power of two; never over 1,024.
- **How many:** one or two textures per prop is usual (the stock median is 2); share one sheet
  across a set of props where you can.
- **Painted, not photographic.** Light from the top left, painted in. No baked ambient occlusion
  blob under the model; no specular highlight.
- **Alpha** only where something is cut out (a web, leaves, a banner's ragged edge), and fully on
  or off, not soft.
- **Wear** follows the texture sheet's tiers: as built (clean, light grime in the joints), abandoned
  (same piece, darker joints, stains, chipped corners) and ruined (broken, missing pieces, moss or
  damp where it fits). A ruined version of a prop is its own model (`condition = "ruined"`).

For comparison, measured the same way: the starter pack (`packs/fixture`) is brighter (median 47%)
and flatter (contrast 3%) than stock, as it is made from numbers; the Wildenza PSX pack is close to
stock on brightness (22%) and colour, a little busier in fine detail (4%).

## Size and scale

A player is 6 units tall, 1.83 m. Export in metres (glTF's unit) at the size the prop should
stand in the game. Stock props run large against real life (a barrel stands 1.4 m, a chair seat
is high), because the game's camera and characters are scaled for it; follow the table, not a tape
measure. The pack check refuses a model whose longest side is over 100 units (30 m) or under 0.2
units (6 cm): that is a wrong scale, not a prop.

Median sizes of the stock props the zones place, by kind, at the scale they are placed, with the
mount most of them use and whether a player is stopped by them:

| Kind | Models | Height m | Width m | Depth m | Usual mount | Solid |
|---|---|---|---|---|---|---|
| altar | 14 | 1.81 | 4.78 | 3.72 | floor | solid |
| banner | 89 | 7.62 | 0.98 | 2.77 | wall | passable |
| barrel | 18 | 1.40 | 1.31 | 1.37 | floor | solid |
| beam | 8 | 4.87 | 6.44 | 3.10 | floor | solid |
| bed | 88 | 1.90 | 3.19 | 3.83 | floor | solid |
| bench | 28 | 1.03 | 2.07 | 1.54 | floor | solid |
| bones | 12 | 0.15 | 0.88 | 0.67 | floor | solid |
| book | 25 | 0.52 | 0.63 | 0.91 | floor | solid |
| bookcase | 6 | 3.41 | 0.76 | 2.44 | floor | solid |
| box | 13 | 1.68 | 1.57 | 1.24 | floor | solid |
| brazier | 31 | 3.01 | 1.87 | 1.93 | floor | partial |
| building | 18 | 12.17 | 15.25 | 12.19 | floor | solid |
| bush | 7 | 2.29 | 3.06 | 2.74 | floor | passable |
| cactus | 9 | 1.26 | 1.17 | 0.91 | floor | partial |
| cage | 14 | 3.59 | 2.12 | 2.36 | floor | solid |
| cart | 30 | 1.73 | 3.69 | 2.48 | floor | solid |
| chain | 12 | 0.75 | 0.72 | 0.61 | wall | solid |
| chair | 72 | 1.88 | 1.06 | 1.10 | floor | solid |
| chest | 19 | 1.45 | 1.52 | 1.92 | floor | solid |
| container | 8 | 1.24 | 2.03 | 2.05 | floor | solid |
| corpse | 6 | 2.05 | 2.25 | 2.17 | floor | solid |
| couch | 6 | 1.66 | 1.67 | 2.21 | floor | solid |
| crate | 37 | 0.91 | 1.42 | 1.22 | floor | solid |
| crystal | 27 | 1.68 | 1.92 | 1.94 | floor | solid |
| debris | 80 | 0.74 | 3.88 | 2.92 | floor | solid |
| desk | 7 | 1.52 | 2.65 | 1.49 | floor | solid |
| dresser | 8 | 1.22 | 0.84 | 2.16 | floor | solid |
| fire | 23 | 2.57 | 3.00 | 2.71 | floor | partial |
| food | 8 | 0.64 | 0.62 | 0.75 | floor | solid |
| forge | 19 | 7.33 | 6.32 | 4.65 | floor | solid |
| fountain | 7 | 3.43 | 3.83 | 3.79 | floor | solid |
| gem | 11 | 1.24 | 1.71 | 1.19 | floor | solid |
| grass | 7 | 1.11 | 1.25 | 1.25 | floor | passable |
| ice | 7 | 10.22 | 4.57 | 4.66 | floor | solid |
| jar | 5 | 0.95 | 0.61 | 0.61 | floor | solid |
| keg | 5 | 1.09 | 0.82 | 0.96 | floor | solid |
| ladder | 16 | 7.01 | 0.88 | 1.14 | floor | solid |
| lamp | 12 | 2.01 | 0.89 | 0.88 | wall | passable |
| lantern | 11 | 1.22 | 0.97 | 0.64 | floor | passable |
| lever | 5 | 0.58 | 1.21 | 0.61 | floor | solid |
| light | 8 | 2.13 | 0.90 | 0.90 | floor | solid |
| log | 19 | 3.70 | 9.24 | 4.89 | floor | solid |
| machine | 6 | 1.74 | 2.59 | 3.30 | floor | solid |
| mound | 11 | 0.46 | 4.99 | 4.11 | floor | passable |
| mushroom | 13 | 1.04 | 1.84 | 1.38 | floor | solid |
| pillar | 49 | 10.67 | 5.28 | 4.18 | floor | solid |
| plank | 14 | 0.22 | 2.51 | 1.36 | floor | solid |
| plant | 63 | 2.13 | 1.99 | 2.02 | floor | passable |
| post | 6 | 15.09 | 1.22 | 1.10 | floor | solid |
| rack | 17 | 2.46 | 2.13 | 1.36 | floor | solid |
| reed | 10 | 6.53 | 0.52 | 0.59 | floor | solid |
| rock | 311 | 5.36 | 8.02 | 7.94 | floor | solid |
| root | 12 | 7.27 | 2.77 | 2.68 | ceiling | passable |
| rope | 5 | 1.63 | 1.00 | 1.06 | floor | solid |
| rug | 30 | 0.02 | 4.57 | 4.57 | floor | solid |
| sack | 15 | 1.15 | 1.26 | 1.04 | floor | solid |
| shelf | 15 | 2.73 | 1.66 | 3.35 | floor | solid |
| sign | 72 | 3.07 | 2.01 | 0.99 | wall | solid |
| slime | 5 | 2.29 | 7.59 | 0.15 | floor | solid |
| spike | 10 | 3.00 | 1.07 | 0.95 | floor | solid |
| stalactite | 30 | 8.40 | 5.01 | 4.16 | floor | solid |
| statue | 33 | 7.63 | 2.61 | 2.61 | floor | solid |
| stool | 15 | 1.16 | 0.74 | 0.74 | floor | solid |
| structure | 38 | 4.19 | 3.64 | 5.94 | floor | solid |
| table | 108 | 1.38 | 2.56 | 2.12 | floor | solid |
| tableware | 27 | 0.35 | 0.28 | 0.34 | raised | solid |
| tent | 42 | 6.38 | 5.31 | 5.75 | floor | solid |
| throne | 25 | 3.90 | 2.67 | 2.77 | floor | solid |
| tiki | 5 | 2.83 | 0.30 | 0.30 | floor | passable |
| tool | 27 | 1.98 | 0.30 | 0.57 | floor | solid |
| torch | 53 | 1.60 | 1.34 | 0.84 | wall | solid |
| tree | 36 | 13.32 | 7.94 | 7.84 | floor | passable |
| trophy | 18 | 2.39 | 1.47 | 1.97 | wall | solid |
| urn | 15 | 1.34 | 1.04 | 1.06 | floor | solid |
| vase | 26 | 1.66 | 1.10 | 1.21 | floor | solid |
| vine | 5 | 5.48 | 0.00 | 5.49 | ceiling | passable |
| weapon | 27 | 2.18 | 0.63 | 1.21 | floor | solid |
| web | 15 | 2.06 | 0.79 | 1.52 | ceiling | passable |

## Built so the generator can place it

- **Format:** one glTF 2.0 file per model (`.glb`, or `.gltf` with its files), triangles only, no
  animation, no skin, no lights or cameras inside it.
- **Axes:** Y up, in metres (glTF's own convention). The **front faces +Z**: a seat faces +Z, a
  wall prop's back is toward -Z (to the wall). If the file faces another way, say so with `front`
  in the manifest rather than re-exporting.
- **Origin:** where the prop meets its mount. A floor prop stands on its origin with nothing below
  it; a wall prop's back is on the origin; a ceiling prop hangs from it. The pack check measures the
  rest (its footprint, height, top and solid share) from the mesh.
- **Solid or not:** a prop the player should walk through (a rug, a web, a banner, fire, grass)
  says `solid = false` if its kind doesn't already ([`rules/packs.toml`](../rules/packs.toml)).
  Anything solid must not trap a player: no gap under it a player could slip into, no hollow they
  could fall in. A model that only works indoors says `indoors = true` and stays off open ground.
- **A ceiling-reaching model** (a pillar, a stalagmite column) says `column = true`; a ceiling
  model built standing up says `upside_down = true`.

## What the generator asks for

Every Prop has a **kind**, one of these (from [`rules/packs.toml`](../rules/packs.toml), which also
holds each kind's default mount and whether it is solid):

| Category | Kinds |
|---|---|
| Light | torch, tiki, brazier, fire, candle, candelabra, chandelier, lantern, lamp, light_pole, glow, light |
| Container | barrel, keg, crate, box, chest, urn, vase, jar, pot, sack, basket, bucket, container |
| Furniture | table, desk, chair, stool, bench, couch, throne, bed, bookcase, shelf, dresser, rug, anvil, forge, loom, altar, podium, workbench, fur_stack, rack, furniture |
| Hanging | banner, sign, hook, chain, shackle, rope, wall_gizmo, hanging |
| Structure | pillar, statue, ladder, cage, door, plank, beam, post, tent, cart, boat, fence, fountain, stair, stocks, gallows, building, machine, structure |
| Debris | rock, brick, bones, bone_pile, skull, web, mushroom, crystal, crystal_cluster, stalactite, slime, book, food, tool, weapon, spike, mound, trophy, log, ice, hay, tableware, gem, corpse, debris |
| Plant | tree, bush, plant, vine, grass, reed, root, cactus |
| Other | effect, lever, grate, creature, terrain, other |

Kinds that no committed real pack fills yet, so new models of them are most wanted (from
`python scripts/check_pack.py packs/wildenza_psx --recipes`): **webs, mushrooms, bones and skulls,
wall chains, crystals and crystal clusters, stalactites**. Run the same command on a new pack to
see which recipe lines it fills.

- **Set:** a culture or style; a room keeps to one. `neutral` goes with any room; `goblin` is the
  one race set the rules use today ([`rules/decor/sets.toml`](../rules/decor/sets.toml)). A set of
  props made to be seen together (one tavern, one goblin camp) shares a set name, a palette and a
  texture sheet.
- **Condition:** `pristine` or `ruined`; a room never mixes them. Make both where a room could be
  either (a whole chair and a broken one).
- **Looks:** room tags a prop suits, so it is preferred there: ice, fire, water, flooded, fungus,
  bone, prison, boss_approach, courtyard, crypt, garrison, mine, den, arcane, profane, sacred,
  treasury, workshop, ruined, infested, frozen ([`rules/tags/tags.toml`](../rules/tags/tags.toml)).

## The pack

A pack is a folder with a `pack.toml` and the models; the full field list is the docstring of
[`packs/__init__.py`](../packs/__init__.py). The short form:

```toml
[pack]
name = "goblin_camp"
source = "https://example.com/where-it-came-from"
author = "Who made it"
licence = "CC0-1.0"
may_commit = true        # the licence lets it be in a public repository
set = "goblin"           # every model's set unless it names one

[models]
goblin_stool = { kind = "stool" }                          # goblin_stool.glb
cook_pot = { kind = "pot", looks = ["den"] }
skull_pile = { kind = "bone_pile", solid = false }
war_banner = { kind = "banner", file = "hang/banner_01.glb" }
broken_stool = { kind = "stool", file = "goblin_stool_broken.glb", condition = "ruined" }
```

Check it with `python scripts/check_pack.py <folder>` (and `--recipes`), and try it in a build with
`EQ_S3D_PACKS=<folder>` in the environment or `.env`. A pack of art someone else made gets a
`SOURCE.md` (what, who, licence, where from) and a row in [`CREDITS.md`](../CREDITS.md), as
[`packs/wildenza_psx`](../packs/wildenza_psx/SOURCE.md) does. No EverQuest art, ever: not copied,
not traced, not converted.

## A prompt block for an agent

Paste this, then add the prop list (kind, set, condition, looks) and the pack's name:

```text
Make game props for a classic EverQuest (1999-2001) style dungeon, as glTF 2.0 (.glb), one model per file.

Look: low polygon, simple shapes; detail is painted, not modelled. Hand-painted textures with light
painted in from the top left and dark joints; no normal, height, specular or AO maps; no light spot
or cast shadow. Colour in broad areas, soft, nothing finer than 2 pixels at 256 px. Dark and
strongly coloured: about a quarter brightness on average, rich not grey, gentle pixel-to-pixel change.
It should look hand-made for a 2001 game, not scanned or sculpted.

Budget: small clutter under 100 triangles (a crate can be 12), furniture 50-250, showpieces up to
500 (1,000 at most). Round things 8-12 sides. Thin things (banners, webs, rugs, chains) as flat cards
with cut-out alpha, fully on or off.

Textures: 256x256 for most props, 512 only for large pieces, 64 or 128 for tiny ones; powers of two;
one or two textures per prop, shared across a set where possible.

Scale and axes: metres, Y up, front facing +Z. Player height is 1.83 m. Origin where the prop meets
its mount: a floor prop stands on it, a wall prop's back is on it, a ceiling prop hangs from it.
Sizes follow docs/PROP_STYLE.md's table (stock props run larger than real life: a barrel 1.4 m tall).

Build: triangles only, no animation, rig, lights or cameras; no hidden inner faces. Nothing solid
may leave a gap a player could slip under or a hollow they could fall into.

For each prop also give: its file name, kind, set, condition (pristine or ruined) and any looks,
for the pack.toml [models] table. Make a ruined version where the room could be either.
```

## Checking a finished prop

1. `python scripts/check_pack.py <folder>`: no faults; a warning over 1,500 triangles means it is
   far above stock.
2. Its triangles against the kind's row in [`PROP_BUDGETS.md`](PROP_BUDGETS.md).
3. Its size against the table above.
4. A build with the pack, looked at in the browser: it stands on the floor, faces the room, and
   doesn't stand out as sharper, brighter or busier than the walls around it.
