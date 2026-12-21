# Review of texture_path_step2 (DXT and mipmaps)

Written by an agent on Hodge's PC (Dec 21, 2026, 2:32 PM PT) and pasted into the texture thread. Kept here as it was written, apart from wording.

**Verdict:** rewrite around the same encoder. Don't keep it as is, and don't drop it.
- Nothing in the repo was changed. The parked code was run in a scratch folder against master 8d85c8a9.
- Stock headers were read from 10 zones in F:\everquest_rof2.

## Findings, most serious first

1. **Stock zones mostly ship no mipmaps.** So the README's "as stock EQG zones ship them" is wrong.
   - Of 992 DXT textures in 10 stock zones, 977 have one level (flags 0x81007, caps 0x1000) and 15 have a full chain (flags 0xa1007, caps 0x401008).
   - The zones: bazaar, anguish, arena, guildhall, thundercrest, stillmoona, freeportarena, brellsarena, dreadspire, broodlands.
   - The parked header matches those 15 exactly, linear size included.
   - Nobody knows whether the client makes its own mips when it loads a texture, so the gain from shipping mips is unproven.

2. **Cut-out masks vanish and darken in the mips.**
   - Test case: a 64x64 grate with 1-pixel bars every 8 texels (23% coverage).
   - From mip level 2 down, no texel reaches alpha 128.
   - Its visible colour falls from 114 to 62 at level 2, and to 58 at level 4.
   - The earlier finding 4 is right about fringes but missed the lost coverage.
   - At level 0, the black under transparent texels pulls the BC1 fit off: visible texels score 25.6 dB.

3. **The BC1 collapse is real, and wider than described.**
   - The maximum error is 132 for red/green. It's the same for red/blue, green/blue and (255,128,0)/(0,128,255).
   - Any block whose two colours have the same channel sum collapses, because cov × grey is zero and the fallback axis is grey.
   - Judgement: start the iteration from the largest-variance channel rather than using np.linalg.eigh, so the bytes stay the same across machines and in Pyodide.

4. **A partial rebuild from a packed parent fails today.**
   - The rebuild reuses the parent archive's DDS bytes (generators/builder.py:1552).
   - dds_to_rgb reads only uncompressed data (generators/textures/dds.py:82).
   - Decoding and re-packing would also lose quality with each generation.
   - The earlier finding 1 stands in a new form: record the format with the version, and refuse or redraw.

5. **The switch can leak into exact-byte tests and the corpus.**
   - dds_format() reads .env through env_value (core/env.py:31-45).
   - The guarding fixture no_api_keys isn't applied to every test (tests/conftest.py:91).
   - The earlier finding 5 stands, and also covers scripts/equiv.py.
   - With the switch off, the diff changes no bytes, because the packer is None.

6. **The layout and bit order are correct.**
   - Every level decodes in Pillow at 1x1, 2x2, 4x4, 8x8, 16x64, 64x16 and 256x256, for both DXT1 and DXT5, with the expected file length. A 256x256 DXT1 is 43,832 bytes over 9 levels.
   - 0 of 256 noise blocks have c0 <= c1, so there's no three-colour mode and no accidental transparent texels.
   - The BC3 alpha test round-trips exactly.

7. **The hand-written encoder beats the library option.**
   - Pillow is pinned at 12.3.0, not 11.1, and it does write DXT1 now. But it writes no mips, and scores 39.68 dB against the parked encoder's 41.22 dB on tomb_wall.
   - Judgement: numpy also gives the same bytes in the browser, where Pyodide ships its own Pillow (web/src/browser/worker.ts:20). requirements.txt:1 says Pillow decides a build's bytes.

8. **Flat colours shift.** A flat (37, 99, 201) block decodes as (33, 97, 198). It's small, but visible on a flat tint next to an uncompressed neighbour.

9. **Encoding time grows fast with size.** It's 50 ms at 256x256 and 719 ms at 1024x1024 on this machine. Phase 4c pack textures may be larger, and the browser has less memory.

10. **Strip atlases will bleed in low mips (judgement).** Four slots in styles/texture_sheet.json repeat one way only: frame_strips, frieze and trim_band twice. A chain down to 1x1 blends neighbouring strips.

11. **The tests miss the cases that failed:** equal-sum colour pairs, a sparse mask's coverage, non-square and tiny textures, and the header against stock.

## Answers to the six questions

1. **Keep, rewrite or drop:** rewrite around the same numpy encoder, with no library.
2. **Where:** the EverQuest exporter only, at exporters/eq/__init__.py:51, packing from scene pixels.
   - The diff's core/eqg.py is gone, and textures now cross the scene as pixel arrays.
   - glTF stays PNG, because engines make their own mips and compression on import.
3. **The earlier findings:** all five are right. They missed findings 1, 2 (coverage), 8, 9 and 10.
4. **Never compress:** painted liquids and their animation frames, and sparse cut-out masks until their coverage is preserved. Strip atlases need a capped mip count (judgement).
5. **Corpus:** opt-in keeps every corpus build identical, as long as the switch becomes a parameter of the exporter rather than an environment variable.
   - Only a look in the client proves it draws. That look can share a session with the vertex-blend look in P-5-187, which this review didn't open.
   - The format gate accepts DXT1, DXT3 and DXT5 (analyzer/rof2check.py:150-153) but has no mip check.
6. **Before phase 4c closes:** don't switch it on.
   - Phase 4b holds generators/builder.py and generators/decor/ (AGENTS.md:120-122).
   - Phase 4c changes where textures come from.

## Recommendation

Land it as phase 9 work in two parts, because they carry different risks.

**Part one is DXT with no mips,** which matches 98% of the stock files sampled. It needs four things:
- fix where the colour fit starts;
- weight the fit by alpha, so transparent texels don't pull it;
- add a per-texture "never compress" flag on the scene texture;
- make the format an exporter parameter.

**Part two is shipping mips,** and only after a client look shows whether RoF2 already makes its own. If it does, shipped mips add risk for no gain. If they do ship, they need:
- colour weighted by alpha;
- mask coverage preserved;
- a cap for strip atlases.

Before either default changes, add stock-header and mip checks to the format gate, and tests for the cases in finding 11.
