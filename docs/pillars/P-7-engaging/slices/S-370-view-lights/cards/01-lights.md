# 1 — Light the view by the zone's lights

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-370-Req-1](../requirements.md#s-370-req-1), [S-370-Req-2](../requirements.md#s-370-req-2). Turn the nearest ZON lights to the camera (colour and reach from the sidecar) into Three.js point lights, updated as the camera moves, with the sun and fill dimmed indoors so the zone's lights carry the room; keep the light balls as the overlay.

## Done when
- [x] Cave seed 17 room_4 (348.2's Prop) and plain seed 1 room_0: screenshots before and after in the commit (the Prop lit by its room's light); frame time with the lights on at the default view, in the commit; `cd web; npx vite build` and the web tests pass.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 363's archive (fill lights, `entry_light`); the lava pools' point lights in `scene.ts`; Z is up.

## Result
✔ f60bb6dc · quick ✔ 5157 passed; the 31 web-route and web-source test files in full ✔ 540; record_rooms and record_worlds --check same; gate and full: lead batch
