# Archive — S-363 Entry light

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stock's zone-in lights measured; an `entry_light` by the landing (`builder.entry_light`) and `decor_fill_<n>` lights over Props no light reaches | `f3b09cbb` |
| 2 | Acceptance: step 363's looks (the section left the look list on 2026-12-23, its game check passed) | `32b91318` |

## Decisions

1. **Entry light is step 363** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Stock's zone-in lights (task 1).** Read from 36 Classic to PoP dungeons' `lights.wld` (0x28 point lights, colour
   from their 0x1B source) at step 346's landings: 27 of 35 land in a light's reach; the nearest one 24.9 u away (p50),
   9.8 u over the floor, reaching 70 u, with 4 lights reaching the landing. 15% of their chambers are out of every
   light's reach, none in 23 of 36. GoD and `.eqg` zones were left out (few lights; their ZON frame didn't line up).
3. **The entry light (task 1)** is a ZON light named `entry_light`, after the rooms' own, built from the spec at the
   build (`builder.entry_light`), not a `LightSpec`: it follows the passage through edits and resizes. It stands on the
   centreline 20 u on from the landing toward the first room, 1.6 H over the floor (at least 1 H under the ceiling),
   reaches 70 u and takes the first room's light colour.
4. **Fill lights (task 1)** are `decor_fill_<n>` ZON lights, after the Props' own: a room's Props whose middle no light
   reaches share a light (within 70 u in plan of the first left), at their middle, reaching each by 5 u (50 u at the
   least), the room's colour. Named `decor_` because they come and go with the Props (a decor seed changes them).
5. **The dark spindle was the 3D view, not the zone's lights.** Cave seed 17's `room_4` light (reach 132.7 u) reached
   every Prop in the room before this step; the preview lights everything by one sun and a fill light and draws ZON
   lights as markers only, so a Prop facing away from the sun reads dark there. Lighting the preview was left out
   (outside `Owns`; follow-up 1).

## Follow-ups

1. Light the 3D view by the zone's own lights (`web/src/scene.ts` draws them as balls only; a few nearest
   `PointLight`s, as the lava pools have, would show what the game shows). A Prop facing away from the view's sun reads
   dark there whatever lights the zone has (P-5-219's look).
2. Stock lights its dungeons densely (11.7 lights per chamber, p50, each reaching 60 to 75 u); ours is one light per
   room plus the Props'. Spread more, smaller lights through rooms and corridors if a zone looks flat-lit in the game.
3. A `core/wld.py` reader for `lights.wld` (0x28, 0x1C, 0x1B); task 1's survey read it ad hoc.
- The in-game check of the entry and fill lights (363.4) is held with the other game checks: [P-3-30](../../../P-3-rof2-eqemu/OPEN.md#p-3-30) (closed 2026-12-23: passed on the owner's word that the export works in the client).
