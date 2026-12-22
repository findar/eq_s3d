# Design — S-466 Texture sheets from packs

How [phase 4c](../../../../REARCHITECTURE.md#phase-4c-texture-sheets-from-packs) fits today's code. Read with [`requirements.md`](requirements.md).

## Where the plan and the code differ

Read from master `7dcd5f09`. The cards are written to the code.

| The plan says | The code today | So the cards |
|---|---|---|
| "Providers return pixels from here on" | Every provider's `generate` returns DDS bytes (`rgba_to_dds`). The builder keeps DDS (`_draw_textures`), `generators/to_scene.py` (`_pixels`) decodes them into the scene's RGBA, and `exporters/eq` encodes them again. The edge decode the plan allows is already there | have the pack provider make pixels and wrap them in DDS like the rest. The chain turns to pixels in phase 5, which splits the builder |
| A pack lists images "with the slot it fills and the material names it is for" | `packs.load` refuses a pack with no `[models]`, and `Pack.textures` already means the pictures its models wear | let a pack hold textures and no models, and call the new field `sheets` |
| An image "must fit its slot's layout and tile size" | Kenney's pictures are 64 x 64 (72) and 64 x 128 (45). The library repeats them pixel for pixel up to 256 (`library.tile`). The brief asks for `tile_px` (256) square | take two sizes: a named image is `tile_px` square, as the brief asks; a picked image (below) has each side a power of two that divides `tile_px` |
| "The Kenney folder and its stem tables are re-expressed as a pack manifest" | The tables are rules, not a list: a theme by the longest suffix of the set, a big race's `LARGE` swap, a variant's `_damaged` file where one exists, a doorway's stem where its file exists, a recolour, a tint, a floor's variety seeded by its stem, a covered floor's ground. Code outside textures reads them: `material_zone.py` (`library.THEMES`), `covered.py` (a pick compared with `"wall_rock"`), `builder.texture_manifest` (`LIBRARY_DIR`, `COVER_GROUNDS`) | move the tables into the manifest's `[picks]`, keep the drawing in code, keep the names `THEMES` and the rest importable from `library.py` as values read from the manifest |
| The library becomes a pack | The sidecar's Texture_Manifest records `library_png` as a path from the repo root, `assets/textures/kenney-retro-fantasy/<stem>.png`, and the corpus hashes the sidecar | leave the folder where it is and add its `pack.toml` there |
| "The pack provider goes first" in the factory's chain | A wall's matched tiles and a doorway's frame are carved from the wall's picture (`_matched_tile`, `_frame_from_wall`) before any provider is asked; a frame is carved only from a `library` wall | put the pack lookup before the carving too, and carve a pack wall's frieze, panel and frame as a library one's when the pack has no image for them |
| A blend's second texture is "more images in a sheet" | A blend (S-338, `geometry._blend_id`) is two materials' own pictures, its floor's and its `second` material's. It has no picture of its own | add no field: a pack fills a blend by filling its two materials |

## The manifest

`pack.toml` gains two tables beside `[pack]` and `[models]`. A pack needs `[models]`, `[textures]` or `[picks]`.

```toml
[textures]                     # named images: one per material, by the brief's file names
temple_wall = { slot = "surface" }                        # its file is temple_wall.png
temple_floor = { slot = "surface", file = "floors/t.png", abandoned = "floors/t_worn.png" }
liquid_water = { slot = "liquid", frames = ["water_f01.png", "water_f02.png"], frame_ms = 150 }
```

| Field | Meaning |
|---|---|
| the key | the material it fills, as the brief writes it (`slots.json`'s `file` without `.png`) |
| `slot` | the texture sheet's slot `kind` for that material (`sheet.slot_of`). It must agree: the artist and the tool name the same slot |
| `file` | its picture in the pack's folder; else `<key>.png` |
| `materials` | more materials the same picture fills (two themes that share a liquid) |
| `frames`, `frame_ms` | a liquid's loop after the first picture, and each frame's time |
| `abandoned`, `ruined` | the wear variants' pictures. A variant material (`<theme>_abandoned_wall`) with none takes the plain picture, as the library takes the plain one where Kenney has no `_damaged` |

A named image is drawn as it is: no tint, no recolour, no variety.

```toml
[picks]                        # pictures chosen by rule (the library's way): every PNG in the folder
tint = 0.5
natural = ["floor_ground_dirt", "floor_ground_grass", "wall_rock"]   # and the rest of NATURAL_STEMS
surfaces = { floor = "floor_stone_pattern", wall = "wall_stone", ceiling = "wall_rock" }
ground = { plains = "floor_ground_grass", lava = "" }      # "" is no picture: the factory draws its own
liquids = { water = "floor_ground_water" }
large = { wall_brick_small_stone = "wall_brick_stone_center" }
recolours = { drygrass = [-0.25, 0.8, 1.3] }
cover = { dirt = "floor_ground_dirt", rubble = "wall_rock" }

[picks.themes]
temple = { floor = "floor_tiles_tan_large", wall = "wall_brick_sand_center" }
city = { floor = "floor_stone_sand_random", wall = "wall_brick_small_sand", ceiling = "" }
```

`[picks]` holds every table of `library.py` that names a stem, and nothing else. The rules that read them (`pick`, `kind`, `floor_rgb`, `covered_rgb`, `tint`, `recolour`) stay code. TOML has no null, so `""` means the `None` of today's tables. A test reads both and compares them before the tables leave the code.

The `packs` part may import only `model` and `scene`, so `packs.load` reads the tables and the images and checks what it can alone (fields, files, power of two, the cap). The slot check needs the texture sheet, so it is in `scripts/check_pack.py`, which may import anything.

## The pack provider

`generators/textures/packed.py`, beside the library. It is asked first, after the two things that already win over every rule: a provider forced with `set_provider`, and a build or setting that asks for `procedural` or `placeholder` (those draw no pack picture).

1. A named image of a sheet pack the build reads: Texture_Mode `pack`.
2. Else a picked image of a pack with `[picks]`, the Kenney pack: Texture_Mode `library`, drawn as today.
3. Else the chain as it is: a painted liquid, a crafted material, a recipe, a Placeholder.

Which packs a build reads is the app's question. `generators/builder.py` already answers it for Props (`pack_folders`: `EQ_S3D_PACKS`, else the fixture pack). The builder hands their sheets to the factory for the build's thread, as `texture_mode` does. The Kenney pack is read always, last, so a setting that names only a pack of Props changes no texture. Its folder is named once outside `generators/textures/`; the first choice is `rules/packs.toml`, read through `packs.rules`.

A `pack` material in the sidecar's Texture_Manifest names its pack and file (a pack outside the repo has no path from its root). The page draws `pack` pictures smooth and `library` ones sharp (`builder.pixel_art`), since a 256 px painted sheet is not pixel art.

## What stays the same

- The corpus (`scripts/equiv.py`) pins `EQ_S3D_PACKS` blank, so every case reads the fixture pack, which has no sheets, and the Kenney pack. No case sets `texture_mode`, so all 47 draw their room surfaces and ground through the library: the whole corpus is the proof of the Move, with no new test.
- `server/app.py`, `web/src/` and the scene types are not edited. `Material.second` and `Texture.frames` already carry a blend and a loop.
- The texture sheet gets no new slot and no new number.
- A build made with a local pack that is not committed can't be made by anyone without it, as with Props.
