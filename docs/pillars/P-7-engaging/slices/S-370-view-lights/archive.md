# Archive — S-370 View lights

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The 3D view lit by the zone's 8 nearest ZON lights; materialless decor, Site and tree meshes load as non-metal (`dielectricDefaults`) | `f60bb6dc` |
| 2 | Acceptance: [step 370](../../../../acceptance/S-370-view-lights.md) | `9789d5be` |

## Decisions

1. **View lights is step 370** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The view's lights (task 1)** are the sidecar's ZON lights nearest the camera, by how far the camera stands
   outside each one's reach, then distance: at most 8, in a fixed pool of `PointLight`s (no shader recompiles as the
   pool refills, every 12 u of camera travel). Colour as given, intensity 2.0 (the sun is 1.6), decay 0, cut off at the
   light's radius. A dungeon's ambient, sun and fill drop to 1.1, 0.45, 0.25; other zone types keep 1.4, 1.6, 0.6.
3. **The dark props were metal (task 1).** The GLB's decor, Site and tree meshes carry no material (`core/eqg.py`
   `_extra_trimesh`), so GLTFLoader gives them its default, metalness 1, which takes no diffuse or ambient light: lights
   alone left 348.2's crystals near black. `scene.ts` `dielectricDefaults` sets them to metalness 0 at load, as the
   terrain's own materials are; `core/` was outside `Owns`, so the GLB is unchanged (follow-up 1).

## Follow-ups

1. Write a material (metallicFactor 0) for the GLB's extra meshes in `core/eqg.py` `_extra_trimesh`, so any glTF
   viewer (and the Room view) shows decor, Sites and trees as non-metal; the 3D view patches it at load.
2. The Room view (`web/src/roomview.ts`) still lights by its own sky only, and a materialless mesh it loads with its
   own GLTFLoader would read as metal (not checked); give it the view's lights and `dielectricDefaults`.
3. Only the 8 nearest lights shine and a light switches on or off at once when the pool refills; fade the swap, or
   raise the cap if the frame time allows, if a far room's light popping on reads badly.
- From the look (370.3): open-source tree textures with EQ's look and feel ([P-5-237](../../../P-5-look-and-feel/OPEN.md#p-5-237)).
