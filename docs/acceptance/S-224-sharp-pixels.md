# Step 224: Sharp pixels

[Step 224](../pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-224-Req-1](../pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/requirements.md#s-224-req-1). It fixes
[P-5-84](../pillars/P-5-look-and-feel/OPEN.md#p-5-84) and [P-5-88](../pillars/P-5-look-and-feel/OPEN.md#p-5-88).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/cards/03-look.md)).

## What changed

Since [step 219](S-219-library-textures.md), outdoor ground is drawn from a pixel-art pack. Up close, the viewer
smoothed those pixels, so grass and dirt went blurry when you walked right up to them. Now the viewer keeps each pixel
a crisp square up close, the way the art was drawn. Far away it still blends them, so distant ground doesn't sparkle
or crawl as you move. The zone's notes file also says which pack picture each texture came from.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). This test works on the normal look server.

## 224.1 Outdoor ground up close and far away

A small plains zone with a river on its east edge and a zone line to the north.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&edges=N:zoneline,E:river&seed=224&generate=1)

- [ ] **[MUST]** Press **Q** to sink down to the grass near the start and look at it from very close. Are the
      pixels crisp little squares, not a soft blur?
- [ ] **[MUST]** Walk up close to a steep rock slope. Is the rock crisp up close too?
- [ ] **[MUST]** Rise up high with **E** and look out across the zone. Does the far ground look calm, with no
      sparkle, shimmer or crawling patterns as you move?
- [ ] **[SHOULD]** At normal walking height, does the ground look like pixel-art grass and dirt, and better than the
      smooth look of [step 219](S-219-library-textures.md)?
- [ ] **[SHOULD]** Do the trees, the sky and anything else that isn't pack ground look the same as before?

## Known, not this step

- Lava keeps its labelled placeholder: the pack has no lava texture ([P-5-85](../pillars/P-5-look-and-feel/OPEN.md#p-5-85)).
- The water's surface in the viewer is its own moving picture ([step 51](S-51-preview-water.md)), so
  it stays smooth.
- The RoF2 client filters textures its own way; this only changes the browser preview.

<details>
<summary>Reference</summary>

- GLB: every material whose Texture_Mode is `library` has its base-colour texture point at one sampler,
  `magFilter` 9728 (NEAREST), `minFilter` 9987 (LINEAR_MIPMAP_LINEAR), `wrapS`/`wrapT` 10497 (REPEAT)
  (`NEAREST_SAMPLER` in `core/eqg.py`). Every other texture has no sampler, so the glTF default (linear, mipmapped,
  repeat) applies as before. The `.eqg` is unchanged.
- Viewer: three.js's GLTFLoader reads the sampler; `web/src/scene.ts` only sets anisotropy and doesn't override the
  filters.
- Sidecar: each `library` entry in the Texture_Manifest (`textures`) has `library_png`, the pack PNG's path from the
  repo root, for example `assets/textures/kenney-retro-fantasy/floor_ground_grass.png`.

</details>
