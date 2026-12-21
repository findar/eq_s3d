# 5 — The preview and the sidecar move onto the scene

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-463-Req-5](../requirements.md#s-463-req-5). The GLB and sidecar writers leave `core/eqg.py` for `exporters/gltf`, written from the scene, keeping the preview's own options (lit lava, see-through water, pixel art, the blend and frame data the viewer reads).

## Done when
- [x] If the bytes hold, one `Move:` commit. If they can't, one `Behaviour:` commit that re-records only the `.glb` hash: `git diff` of the records shows no other field.
- [ ] `python scripts/build_pages.py` and the Pages smoke pass; the viewer shows a dungeon, a liquid zone and a wilderness as before (screenshots in the session, no look).
- [x] `python scripts/equiv.py check --fast` passes with no re-record after it.
- [ ] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `exporters/gltf/glb.py` is a plain GLB writer to build on. The export's `extras` name textures; the viewer reads indices.
- The sidecar takes its lights and regions from `ZoneBuilder._build_zon`: read them from the scene instead, so that task 7 can delete it.
- The scene doesn't hold which materials are pixel art, their base colours or the preview's water opacity: they are the preview's options, passed in. `rail_clear` arrives as `see_through`, not `hidden`.
- **Don't start until phase 4 ([step 464](../../S-464-no-prompt/tasks.md)) has merged:** both edit `server/app.py` and `web/src`. The lead says when.
- The liquids session works on what the preview shows: check `git log` on `core/eqg.py` first.
- The sidecar's bytes don't change either way.

## Result
71da6636 · corpus 57 of 57 the same, no re-record · quick ✔ 5834 passed; gate and full: lead batch · waiting on the push: the Pages smoke
