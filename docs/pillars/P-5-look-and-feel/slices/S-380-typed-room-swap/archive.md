# Archive — S-380 Typed room swap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Typed rooms under their kind's Props per room take their theme's Props for the light cut (barracks 5.05 to 7.08, forge 6.08 to 6.92, laboratory 5.84 to 7.32, shrine 5.70 to 6.51, inner sanctum 7.82 to 9.18); no golden moved | `4b8103a1`, `91f91021` |
| 2 | Acceptance section | `1c00cc0e` |
| 3 | The user's look passed, 2026-12-09: "giant dragon claw fits, it's full yes" | — |

## Decisions

1. **Typed room swap is step 380** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A typed room takes its own theme's Props for the light cut, in its type's recipe** (task 1): the types under
   their kind's Props per room gain lines in `rules/decor/rooms.toml` (a barracks gear, sacks and stools; a forge a
   tool rack and an ore heap; a laboratory a table, a chair and jars; a shrine pews and a rug, no webs; an inner
   sanctum a rug and urns; a throne room trophies; an armory, gatehouse, warren, flooded gallery a little more; the
   empty `types.passage` its kind's webs and rocks). Types at or over their kind's level (entry hall, ossuary,
   storeroom, vault, ritual, sacrifice, summoning, collapsed gallery) are unchanged. Measured not bare against a plain
   dungeon's kind (a type's rooms are the same rooms in every theme, so they share bare draws: 10-11 of 30 for the
   shallow chambers): chamber 6.91, barracks 5.05 to 7.08, forge 6.08 to 6.92, laboratory 5.84 to 7.32, shrine 5.70
   to 6.51; deep 9.00, inner sanctum 7.82 to 9.18. A plain dungeon has no typed rooms: its bands at four salts are
   master's (furniture .133/.128/.122/.125, raised .045/.059/.049/.037, debris .476-.483). No golden moved.
3. **A cave's flooded gallery takes the new bones line too** (task 1): the cave layer doesn't replace
   `types.flooded_gallery`, so it gains about 0.5 bones or skulls a room (4.28 to 4.74), which its own `every`
   already scatters.

## Follow-ups

- **A forge often has no forge, and a barracks no beds**: `forge_set` and `bunks` are placed whole, and drop for no
  spot in 11 of 30 lava forge rooms and 5-9 of 30 barracks (seeds 1-40). Before this step too.
- **A chamber's furniture Weight reaches its typed rooms**: S-355's table trim (chamber furniture 0.25) blends into a
  barracks' bunks and a laboratory's desk (a fortress barracks reads furniture 0.74), which the trim didn't aim at.
- **Theme Weights keep some typed rooms under their kind's level**, not the light cut: a temple's and ice keep's
  ossuary (4.58, 5.44 not bare), a temple's and tomb's entry hall (3.84, 3.77 against 4.53), an ice keep's warren
  (4.59). A per-theme pass would need theme layers, which only the tomb and cave have.
- Not seen in 3D by the worker: every count is from placement on the build's contexts.
