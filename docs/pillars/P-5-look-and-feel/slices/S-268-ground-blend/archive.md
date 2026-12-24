# Archive — S-268 Ground blend

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Write the blend: Fade ground layers per vertex (MPLBlend, .ter v3); Recapture goldens for the ground blend | `6eb9245b`, `1b7b9c76` |
| 2 | Preview the blend: Draw the ground blend in the GLB and the viewer | `d33e9ad7` |
| 3 | Acceptance section: Acceptance section for the ground blend | `e4a0ecf3` |
| 4 | The look: dropped 2026-12-21: replaced by steps 367, 321 and 334, passed | — |

## Decisions

1. **Ground blend is step 268**. Opened from open items whose files no step in flight owns.
2. **Version 3's texture UV is the pair after the colour** (task 1, read from the install). On every stock version 3 `.ter` and `.mod` the texture UV sits right after the vertex colour and the last pair is a second UV (0, a 2UV shader's map, or a blend's weight); `core/ter.py` had them as two unknowns then u, v. It now reads and writes u, v there and the second UV as `su`, `sv`, which also stops it dropping the UVs of the version 3 stock models it re-writes. Step 247's "weight in u, tiling in the second UV" is, in these names, the weight in `su` and the tiling in `u`, `v`.
3. **The blend material copies stock's NoBump blend** (task 1): `<low>2<high>` on `Opaque_MPLBlendNoBump.fx` (beastdomain's `beaststone2dirt`; we have no normal maps), `e_TextureDiffuse0/1`, `e_TextureFallback0` = the first texture, `e_fShininess0` 12.0; no coverage map (every stock blend has one; P-5-99 says whether the client needs it). Version 3 vertices take stock's neutral `0xFF808080`.
4. **Which side fades** (task 1): a vertex shows the highest of rock, dirt, mud, dry grass, grass round it; the lower kind's quad at a line takes the fade, so features keep their size. Only the kit's five ground kinds blend; cliff, rim, river bed, lava and zone line keep hard lines. A quad three kinds meet at fades between its own kind and the one most of its corners show (7 to 27 quads a 64 x 64 zone).
5. **A fading quad has its own corner copies, and the walk gate welds them** (task 1): stock splits a vertex where its texture changes; the walk surface joins faces by vertex index, so `bowl_report` and the tree raster flood `welded(ter)` (the copies back on their grid vertices, same positions and polygon order). Verdicts are the unblended ones.
6. **Widened Owns** (task 1): `analyzer/rof2check.py` (the format gate must know the blend shader and check `e_TextureDiffuse1` and `e_TextureFallback0` are packed), `scripts/texture_transition_survey.py` (reads the weight as `su` after the rename), `tests/test_material_names.py` (blend names and the wilderness golden); the wild goldens in `tests/test_site_builds.py` and `tests/test_layout_engine.py` (the TER alone moved), `tests/test_wilderness_biome_kit.py` (blend names), `tests/test_entrance.py` (its hosts built with `blend=False`, as an outdoor dungeon's are). Task 2: the GLB writer is `core/eqg.py`.
7. **The preview's second texture rides in material extras** (task 2): glTF has no second base colour, so the GLB keeps it as `extras.blend.texture` and the weight as the `_blend` vertex attribute; `web/src/scene.ts` mixes them in the standard material's `map_fragment`. A blend samples nearest when its first texture's material does.

## Follow-ups

- **Blend an outdoor dungeon's host.** `outdoor_dungeon.build_outdoor_ter` re-writes the host's vertices without the second UV and at the build's TER version, so a host doesn't blend yet (`blends_ground`); it needs the copies to follow the Apron's heights and the merged TER at version 3.
- **The texture manifest's mode for a blend.** The sidecar lists a blend material as `procedural`; it should take its first texture's mode (`generators/builder.py` `texture_manifest`).
- **Blend at a slope break, hard only on a wall.** Step 247's design cuts hard where the face is steeper than 75°; rock blends everywhere here.
- **A District's open edge and a path over ground** use the same blend (step 247's design); not built.
