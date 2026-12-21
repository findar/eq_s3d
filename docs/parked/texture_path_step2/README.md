# Texture path step 2: DXT and mipmaps (parked Dec 21, 2026)

Built on Dec 21 against master before the re-architecture moved `core/eqg.py` away, then parked:
`docs/REARCHITECTURE.md` now puts "mipmaps and DXT in the EverQuest exporter" in phase 9, after
phase 4c. Not pushed. Kept here as input for that work.

- `dxt_mipmaps.diff`: a numpy BC1/BC3 encoder with a full mip chain averaged in linear light
  (`pack_dds` in generators/textures/dds.py), an opt-in `EQ_S3D_DDS_FORMAT=dxt` switch, and
  decoding of packed textures. It patches `core/eqg.py`, which no longer exists: the packing
  belongs in the EverQuest exporter now.
- `test_dds_pack.py`: its tests (header, every mip level decoded by Pillow, alpha, linear mips).
- Measured: top-level PSNR median 38.6 dB over 171 themed materials; about 32 ms per 256 texture.

Review findings to fix before turning it on (an engine-engineer review, Dec 21):
1. Pack eagerly where the build adds a texture, so a partial rebuild from a packed parent
   reads the same bytes as a full build; refuse a parent packed in the other format.
2. BC1 endpoint fit starts its power iteration at grey, so a block whose colours differ at right
   angles to grey collapses to one colour (red/green halves: max error 132). Use
   `np.linalg.eigh` on the 3x3, or start from the channel with the largest variance.
3. Keep painted liquids (lava, slime) and their animation frames uncompressed: DXT1 tops out
   near 28 dB on them and each frame gets its own block palette, so the error crawls.
4. Weight colour by alpha when averaging DXT5 mips (stock decor masks could get dark fringes).
5. Pin the format to raw in tests' conftest, so a developer's `.env` can't change exact-byte tests.

## Second review (Dec 21, 2:32 PM PT, an agent on Hodge's PC, against master 8d85c8a9)

Verdict: rewrite around the same numpy encoder for phase 9; don't switch it on before phase 4c
closes. The full review is in review_dec21.md. Code citations spot-checked in the cloud copy:
builder.py:1552, dds.py:82, AGENTS.md held files, analyzer/rof2check.py:150-153 all match.

What changes from the first plan:
- Stock zones mostly ship no mipmaps (977 of 992 DXT textures in 10 zones are one level). So land
  it in two parts: DXT with no mips first; shipped mips only after a client look shows whether
  RoF2 makes its own.
- Pack in the EverQuest exporter only (exporters/eq/__init__.py:51), from scene pixels; the
  format is an exporter parameter, not an environment variable. glTF stays PNG.
- Keep the hand-written encoder: Pillow 12.3.0 writes DXT1 but no mips and scores lower
  (39.7 vs 41.2 dB on tomb_wall), and numpy gives the same bytes in the browser.
- New fixes: colour fit starts from the largest-variance channel (not eigh, for byte stability);
  weight the fit by alpha; a per-texture never-compress flag (painted liquids and frames,
  sparse cut-out masks); cap mips for strip atlases; tests for equal-sum colour pairs, sparse
  masks, non-square and tiny textures, and the header against stock; a mip check in the
  format gate.
