# Design — S-320 Floor features (roadmap step 320)

Written at master `b0de7921`. Verify against the code before working a task.
Requirement: [S-320-Req-1](requirements.md#s-320-req-1). Tasks: [`tasks.md`](tasks.md).

The user, 2026-12-06, on step 281's look (281.3, seed 2031): "the room 3 lava feature looks
interesting, consider more features like that." And on step 246's lava pools, the same day:
"lava vents looks great, would love more novel lava related features." Lava has a section of
its own below ("Lava").

## Today: seed 2031's room 3

Seed 2031 (graph, moderate, 12 rooms, Districts sequential `mine_delve,temple`):
`room_3` is a `mine_delve` room of Room_Type `forge` (71 x 83 u, floor 0), the arc's deep
end. The forge's `region="lava"` ([`generators/semantics.py`](../../../../../generators/semantics.py)
`ROOM_TYPES`) makes step 246's pool ([S-246 design](../../../P-5-look-and-feel/slices/S-246-lava-pools/design.md)):

- **Placed by** `semantics.place_lava`, re-seated by `settle_lava` and again by
  `ai/expand._dress_rooms` once the Outline is drawn. Seed 2031 gives `lava_3` and
  `lava_3_1` to `lava_3_5`: six strip boxes, a pool about 14 x 39 u, its sheet at -16.6 u
  (2.8 H under the floor), its bed at -31.6 u.
- **Built by** `geometry._add_lava` (the floor clipped round the rim, rock sides, the bed,
  the passable `liquid_lava` sheet) and `_add_vent` (the rock cone with its crater and its
  crack: the vent the user liked).
- **Kept walkable by** `RoomGrid(..., lava=lava_rims(...))` (the ways go round), the
  placement's wide ways and `doors_stay_joined`, and `analyzer/traverse.check_outline`
  holding the rim's edges.

Nothing else breaks a room's floor today. Features
([`rules/rooms/layouts.toml`](../../../../../rules/rooms/layouts.toml)) stand on it (dais,
plinth, pillar, boulder). Water rooms flood whole (`geometry._add_flood`), and a Room_Type's
`sink` lowers the whole floor. **The pool is the only feature cut into a floor, and only a
forge has one.**

## Stock floor features ([`scripts/floor_feature_survey.py`](../../../../../scripts/floor_feature_survey.py))

Read only from `F:\everquest_rof2`: 40 indoor dungeons, Classic to PoP, each with the theme
it reads as most. The script's docstring has the method. In short: liquid pieces are sheets
over lava, water or slime regions (`LA`/`LAVA`, `WT`/`WATE`, `SLN_` tags). Dry features are
floor patches cut off from the floor round them by a step of 2.5 u or more, with 80% of that
rim higher (a depression) or lower (raised). Seen is a floor on what's there: a sunken floor
reached by a ramp is one patch with its rim, so it is missed.

Per feature, over all 40 zones (p10 / p50 / p90):

| Feature | Count (zones) | Area u² | Width u | Length / width | Depth (or bank over the sheet) u |
|---|---|---|---|---|---|
| dais (rises 2.5 to 16 u) | 787 (36) | 84 / 400 / 4367 | 8 / 12 / 40 | 0.8 / 1.3 / 6.1 | 4.0 / 8.0 / 14.0 |
| pit (12 u deep or more) | 177 (25) | 120 / 1024 / 5917 | 12 / 32 / 64 | 0.9 / 1.3 / 2.2 | 14.5 / 24.0 / 49.0 |
| sunken floor (2.5 to 12 u) | 142 (25) | 64 / 280 / 6356 | 8 / 12 / 60 | 0.8 / 1.3 / 2.3 | 4.0 / 4.8 / 9.5 |
| fissure (at most 8 u wide, long) | 131 (19) | 52 / 92 / 864 | 4 / 4 / 8 | 3.2 / 4.9 / 21.5 | 4.9 / 26.0 / 42.5 |
| dry channel (long) | 85 (23) | 624 / 2000 / 11887 | 12 / 17 / 43 | 3.1 / 5.2 / 20.2 | 4.9 / 21.1 / 51.7 |
| water pool, flush | 77 (19) | 185 / 528 / 3181 | 12 / 20 / 49 | 0.8 / 1.2 / 2.4 | -1.0 / 1.0 / 2.0 |
| water pool, sunk | 23 (12) | 261 / 1184 / 3092 | 16 / 36 / 48 | 0.8 / 1.1 / 2.1 | 5.7 / 9.5 / 44.4 |
| water channel, flush / sunk | 14 (5) / 7 (5) | 481 / 2472 / 3788 ; 774 / 1316 / 3454 | 12 / 20 / 26 ; 14 / 16 / 25 | 3.3 to 8.6 | 1.0 ; 3.0 / 5.6 / 43.0 |
| slime pool, flush / sunk | 5 (4) / 3 (2) | 95 / 188 / 478 ; 845 / 1184 / 1277 | 12 / 12 / 18 ; 26 / 27 / 37 | 0.7 to 1.5 | 0 ; 8.1 / 14.0 / 22.0 |
| lava pool, flush / sunk | 14 (5) / 17 (5) | 318 / 934 / 5152 ; 454 / 3496 / 5456 | 13 / 23 / 56 ; 19 / 40 / 49 | 1.2 to 2.5 | 1.0 ; 3.0 / 8.0 / 30.2 |
| lava channel, flush / sunk | 3 (2) / 8 (3) | 855 / 2772 / 3316 ; 1319 / 2180 / 3498 | 24 ; 19 / 23 / 30 | 3.3 to 5.7 | 0 ; 14.0 / 22.9 / 50.5 |
| water / lava / slime lake or river (over 6000 u²) | 64 / 60 / 7 | | | | |

How often, per generated room (about 6000 u²; seed 2031's rooms are 48 x 79 to 136 x 117 u),
over the 29 dungeons with under 2 million u² of floor (the later giants, such as Sleeper's
Tomb, Akheva and the Tower of Solusek Ro, would swamp it): **dais 0.105, pit 0.018, sunken
floor 0.015, fissure 0.013, dry channel 0.009, water pool 0.034, lava 0.012, slime 0.003.**
So a stock dungeon breaks about one room-sized floor in ten with something besides a dais,
and raises another one in ten. Where they are, by theme (per 10 000 u² of floor):

| Theme (zones) | Liquid sunk / flush | Pit | Sunken floor | Channel | Fissure | Dais | Where it shows most |
|---|---|---|---|---|---|---|---|
| sunken_ruin (Guk top and bottom, Sebilis, the Hole) | 0.03 / 0.10 | 0.02 | 0.03 | 0.02 | 0.03 | 0.19 | water and slime pools (Guk: 18 water and 3 slime pieces) |
| temple (Sol Temple, Cazic-Thule, Charasis, Sleeper, Akheva, Ssra, Vex Thal) | 0.00 / 0.01 | 0.02 | 0.03 | 0.02 | 0.03 | 0.10 | Ssraeshza's 18 water pools; Akheva's 55 pits and 67 sunken floors |
| tomb (Befallen, Unrest, Kaesora, Kurn, Necropolis, Crypt of Decay) | 0.00 / 0.01 | 0.03 | 0.02 | 0.01 | 0.01 | 0.15 | Kurn's 6 pits and 9 water pools |
| fortress (High Keep, Chardok, Karnor, Kael, Acrylia, Plane of Innovation) | 0.00 / 0.00 | 0.04 | 0.01 | 0.01 | 0.01 | 0.08 | pits (Chardok 5, Innovation 38) |
| ice_keep (Permafrost, Velketor) | 0.00 / 0.01 | 0.07 | 0.01 | 0.02 | 0.02 | 0.08 | Velketor's 9 pits |
| corrupted_sanctum (Qeynos catacombs) | 0.00 / 0.59 | 0.00 | 0.04 | 0.04 | 0.00 | 0.26 | 16 flush water pools |
| mine_delve (Runnyeye, Dalnir) | 0.01 / 0.06 | 0.00 | 0.00 | 0.01 | 0.00 | 0.08 | Runnyeye's 3 slime pieces |
| warren (Blackburrow, Paw, Droga) | 0.00 / 0.01 | 0.02 | 0.02 | 0.00 | 0.00 | 0.05 | Paw's 3 pits |
| lava_forge (Sol A, Sol B, Caverns of Exile, Sol Ro tower) | 0.01 / 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | lava (Sol A 10, Sol B 12 pieces) |
| cave (Veeshan's Peak, Crystal Caverns, Paludal, Fungus Grove) | 0.00 / 0.01 | 0.00 | 0.00 | 0.01 | 0.00 | 0.03 | lakes (Paludal 9) |

What it says:

- **Flush water is the commonest liquid feature:** a shallow basin with its sheet about 1 u
  under the floor, 12 to 49 u across (77 pieces in 19 zones). Sunk water pools are a third
  as many and lie about 1.5 H down.
- **Slime is Guk's, Runnyeye's and Cazic-Thule's:** small flush pools (12 to 18 u) and sunk
  pools 26 to 37 u across, 8 to 22 u down.
- **Pits are deep:** 24 u (4 H) at p50, 32 u across. Stock lets a player fall in. We can't
  (north star: "pits and slippery bowls are not"), so ours come with a way out.
- **Sunken floors are shallow:** 4.8 u at p50 (0.8 H, a dais's rise turned upside down),
  12 u across, up to 60.
- **Fissures are cracks 4 u wide and 26 u deep;** dry channels are trenches 17 u wide and
  21 u deep. Neither can be walked over as stock builds them: they need a bridge, or ours
  stay narrow and shallow.

## Lava

Every Classic to PoP zone with lava regions (`--lava-zones`), plus Lavastorm, which the
install ships only as a later `.eqg` remake (read for its regions and objects only):

| Zone | Pools / channels / fissures | Rivers / lakes | Lavafalls (span p50 u) | Islands | Bridges | Steam vents (within 16 u of lava) | Braziers | Other |
|---|---|---|---|---|---|---|---|---|
| soldunga (Solusek's Eye) | 5 / 5 / 0 | 2 / 0 | 7 (21) | 5 | 0 | 25 (25) | 6 | |
| soldungb (Nagafen's Lair) | 8 / 4 / 0 | 4 / 1 | 21 (43) | 5 | 2 | 47 (47) | 11 | |
| soltemple (Temple of Solusek Ro) | 2 / 2 / 0 | 0 / 0 | 1 (8) | 0 | 0 | 0 | 31 | a fire well |
| soldungc (Caverns of Exile) | 9 / 0 / 0 | 0 / 19 | 0 | 2 | 1 | 0 | 0 | 40 small platforms |
| solrotower (Tower of Solusek Ro) | 1 / 0 / 0 | 4 / 14 | 65 (42) | 0 | 47 | 0 | 156 | 2.5M u² of walkable hot-lava floor, 9.1M u² of lava-veined walls, 9 fire pillars and wells |
| veeshan (Veeshan's Peak) | 6 / 0 / 0 | 2 / 6 | 43 (40) | 0 | 14 | 94 (86) | 49 | |
| necropolis (Dragon Necropolis) | 0 | 0 / 2 | 7 (67) | 0 | 0 | 0 | 0 | |
| fearplane (Plane of Fear) | 0 / 0 / 25 | 1 / 0 | 0 | 0 | 0 | 0 | 0 | 123 lava spots under 24 u²: glowing cracks |
| pofire, skyfire, templeveeshan | seas and moats | 3 to 4 rivers each | 0 | 0 to 2 | 66 / 181 / 0 | 0 | | Skyfire: 1391 basalt columns, a crust of lava rock |
| lavastorm (`.eqg` remake) | 112 pool boxes | a river of boxes stepping 56 u down over about 350 u | | | 6 stone bridges, 7 bridge stairs | 17 steam-vent objects; 176 steam and 102 fire emitters | | 26 obsidian spires, 19 shards, 13 rock columns |

Islands (14) are 8 to 20 u across (12 at p50), standing 5.7 u over the lava. Bridges in the
dungeons (Nagafen's Lair 2, Veeshan's Peak 14) run 4 to 8 u wide over lava 28 u down
(p50). The over-lava counts in the outdoor zones and the Tower include ledges and rims, so
only the dungeons' are read as bridges.

What stock does with lava, ranked by how well each fits our themes (fit: how much it adds to
a `lava_forge` or `forge` room, how cheap it is on what we have, how safe for the walk gate):

| Rank | Feature | Stock | Fits | What we have to build on | Cost |
|---|---|---|---|---|---|
| 1 | **Steam over the lava** | every Classic lava dungeon: 25, 47 and 94 steam vents, all by the lava; Lavastorm 176 steam emitters | lava_forge, forge (mine_delve), dragon_lair, cave with lava | step 246's vent cone; RoF2 reads `<zone>_EnvironmentEmitters.txt` (`Name^EmitterDefIdx^X^Y^Z^Lifespan`; Lavastorm's steam is defs 49 and 50), and `generators/export.py` already moves that file aside | small: a sidecar text file, no geometry |
| 2 | **Lavafall** into a pool or channel | Sol A 7, Sol B 21, Veeshan 43, Necropolis 7; 21 to 67 u tall (`LAVAFALL1`, `VELAVAF1`) | lava_forge forge and hub rooms, the lava end of mine_delve, dragon_lair | the pool; step 246's follow-up (a wall seep, needs a doorless wall by the pool) | medium: a passable lava strip down the wall over the pool, after the Outline |
| 3 | **A channel under a bridge** (a lava river crossing the room) | Sol A and B rivers; dungeon bridges 4 to 8 u wide; Lavastorm's stone bridges | lava_forge hub, forge | the pool's channel shape (aspect 3 to 4.5); corridor Bridges (`geometry.bridge_layout`) already lay a deck over a room | medium: a channel that runs wall to wall under a Bridge's deck, or a footbridge Feature over it |
| 4 | **An island** in a pool, reached by a footbridge | Sol A 5, Sol B 5, Exile 2; 12 u across, 5.7 u over the lava | lava_forge vault (the hoard on the island), forge | the pool; a dais-like solid inside the rim | medium: the island is floor at the room's height, with a 2 H footbridge; a treasure or boss POI on it |
| 5 | **Glowing fissures** in the floor | Fear's 25 fissures and 123 spots | lava_forge, forge, collapsed_gallery in a lava District, cave | the pool's mesh cut (`_tri_less_rim`) on a long thin rim | small to medium: a crack 1.5 to 2 u wide, its sheet 1 u under the floor and a bed 1 u under that, so it is a step, never a hole |
| 6 | **Hot-rock crust underfoot** and lava-veined walls | the Tower's 2.5M u² floor and 9.1M u² of walls; Skyfire; none in the Classic dungeons | lava_forge deep rooms, the PoP look | textures (a `*_hot` floor and wall material) | small: material only, but it is PoP's look, not the Classic default |
| 7 | **Flush lava** (a sheet at the floor) | 14 pools, 3 channels (Sol Temple, Sol A) | Sol Temple-like fire temples | the pool, with its sheet 1 u down | small, but it is lava the player walks straight into: only off the ways |
| 8 | Lava seas, moats, basalt columns | the outdoor planes (Fire, Skyfire, Temple of Veeshan) | the wilderness, not dungeon rooms | `generators/wilderness` lava | out of this slice |

## The build

One idea: **step 246's pool becomes a family of floor cuts, each read back from what the spec
holds, kept off the ways by the same placement, and checked by the same gate holds.** Liquids
ride regions (the client needs them); dry cuts ride Features (re-run late, with the Outline,
like a dais).

### The features, their themes and rates

A room takes at most one cut besides its Room_Type's own (a forge's lava). The chances are
per room as `rules/rooms/layouts.toml` lines (`chance`, by Scale `structure`), so a 12-room
zone gets one to three. That is above stock's one in ten, on purpose: the user asked for
more, and every one is a suggestion of the kind a builder adds by hand. Sizes and depths
are in H (the race's body height, 6 u for a human):

| Feature | Room types (themes) | Chance | Size | Depth | Rides |
|---|---|---|---|---|---|
| lava pool or channel (step 246) | forge (lava_forge, mine_delve) | 1 | 0.25 to 0.45 of the floor | sheet 1.5 to 3 H down | regions (`lava_<n>`) |
| + a lavafall into it | forge, where a doorless wall stands within 2 H of the rim | 0.5 | 2 to 4 H wide strip | wall top to the sheet | the pool's regions; mesh only |
| + steam over it | every lava pool; at its vent and one per 400 u² of sheet | 1 | | | the emitter sidecar |
| + an island and a footbridge | lava_forge vault and hub (forge), pool share 0.35 or more | 0.3 | island 2 to 3.5 H across | its top at the floor | regions plus a Feature (`island`) |
| + a channel under a Bridge | a forge room a corridor Bridge crosses | 0.6 | aspect 3 to 4.5, wall to wall under the deck | as the pool | regions |
| glowing fissure | forge (when no channel), collapsed_gallery and cavern in a lava District | 0.4 | 1.5 to 2 u wide, 4 to 8 H long, 1 to 3 per room | sheet 1 u, bed 2 u down | regions (`lava_<n>`, a thin rim) |
| sunk water pool | shrine 0.15, inner_sanctum 0.2, ossuary in sunken_ruin 0.2, grotto 0.25, crystal_grotto 0.5 ("mirror pool") | as listed | 16 to 48 u (stock p10 to p90) | sheet 1 to 1.5 H down, bed 1 H under it | regions (`pool_<n>`, kind water) |
| flush water basin | shrine 0.15, inner_sanctum 0.2 (corrupted_sanctum 0.3) | as listed | 12 to 30 u | sheet 0.15 H down, bed 0.5 H | regions (`pool_<n>`, kind water) |
| slime pool | sump in sunken_ruin and mine_delve (the sump's flood drawn as slime) 0.4; warren 0.1; ossuary in corrupted_sanctum 0.15 | as listed | 12 to 37 u | flush, or sunk 1.5 to 3 H | regions (`slime_<n>`, kind water, `liquid_slime`) |
| sunken floor | ritual_chamber 0.3, summoning_hall 0.3, laboratory 0.15, ossuary 0.15, inner_sanctum 0.1 | as listed | 0.1 to 0.25 of the floor, at least 2 H across | 0.6 to 1.3 H, steps down one side | a Feature (`sunken`) |
| pit with a ramp out | prison_cell 0.25 (an oubliette), collapsed_gallery 0.2, cavern 0.15, guard_post in ice_keep 0.15 | as listed | 3 to 6 H across | 2 to 3 H | a Feature (`pit`) |

Not taken: dry channels and stock-sized fissures (17 u and 4 u wide, 21 u and 26 u deep:
nothing a player crosses without a bridge, and a hole in the walk), flush lava on the ways,
lava seas (wilderness).

### How each stays walkable (the walk gate)

Every cut keeps step 246's placement: on the room's `RoomGrid`, off each door's strip, the
entrance Spine, the wall margin and what's taken; the ways stay a corridor wide
(`_wide_ways`); `doors_stay_joined` holds where the bare room passes it; a quarter of the
Core stays floor. Every rim cuts the grid's floor (today's `lava_rims`, for every kind), so
Features, POIs and the Spine go round it, and `check_outline` holds every rim's edges (today
it holds lava's only). Beyond that, by kind:

- **Lava (pool, channel, fissure):** the sheet is passable, never floor. A pool's bed lies
  past `FLOOR_Z_TOL` (8 u), as today. A **fissure** is the exception: its sheet lies 1 u under
  the floor and its bed 2 u under it, inside `max_step_up` (3 u), so a player who steps in
  steps out. At 1.5 to 2 u wide it never cuts the ways (it keeps off them anyway).
- **Lavafall:** a passable `liquid_lava` strip a hair proud of a wall with no door, from the
  wall's top down to the sheet. It changes no collision.
- **Island and footbridge:** the island's top is floor at the room's height. The footbridge
  is 2 H wide, its deck flush with the floor at both ends (no step), so the island is
  two-way reachable. `check_features` gets "island <n> can't be walked onto", as a dais has.
- **Channel under a Bridge:** the Bridge's deck is the corridor's, already gated
  (`check_transition`). The channel cuts only the room's floor under it, and the room's ways
  go round both its ends or stay on one side (the wide ways). A channel that splits the
  room's doors is refused.
- **Water and slime pools:** regions of kind `water`, so the gate's swims (`water_volumes`,
  `pool_links`) let a player who falls into a sunk pool swim out where its lip is in reach.
  A pool whose lip is out of reach is shallowed until it is, or not placed. A flush basin's
  bed lies inside the floor band: the player wades. A pool's ids are `pool_<n>` and
  `slime_<n>`, never centred on the room at its full size, so `room_water_line` never reads
  them as a flood.
- **Sunken floor:** 0.6 to 1.3 H deep, at most `FLOOR_Z_TOL` (8 u): still the room's floor
  band. Steps down one side, as a dais's go up (`dais_steps`, `RISER_CAP`). `check_features`
  gets "sunken floor <n> can't be walked into".
- **Pit:** its bed lies past the floor band, so it needs its own way out: a ramp leg down
  one side, subdivided so no segment rises over 2.5 u (`MAX_SEG_RISE`), at a grade under
  0.5 ([LESSONS](../../../../LESSONS.md), "A ramp must be SUBDIVIDED"). The bed is then
  two-way reachable and may carry a POI (a treasure or an ambush). A pit with no room for
  its ramp is not placed. A fall in is a one-way drop the gate already allows; it is never
  the only way to a place.
- **Steam, crust:** an emitter and a material. No collision.

### Files a build would change

- `generators/semantics.py`: `place_lava` grows into a place for any pool kind (lava,
  water, slime) with its shape and depth bands as per-kind tables; `lava_pools` and
  `lava_slots` read every kind; the fissure shape (a thin rim). Island and channel-to-Bridge
  placement.
- `generators/geometry.py`: `_add_lava` for every pool kind (the vent for lava only); the
  lavafall strip; the island and footbridge; the sunken floor and the pit with its ramp,
  from Features (beside `_add_dais_steps`).
- `generators/room_layouts.py` and `generators/room_features.py`: the `sunken`, `pit` and
  `island` Features and their plans; `lava_rims` for every pool kind.
- `rules/rooms/layouts.toml`: the lines and chances above.
- `generators/room_context.py`: the `RoomGrid` rims call (one line, as step 246's).
- `analyzer/traverse.py`: `check_outline` holds every pool's rim; `check_features` reads
  the sunken floor, the pit's ramp and the island.
- `ai/expand.py`: `_dress_rooms` re-seats every pool kind; `_add_regions` places a named
  pool kind.
- `generators/edits.py`: adding and taking out pools of every kind (as lava today).
- `generators/textures/`: `liquid_slime`, `liquid_water` where a basin wants it, and a hot
  floor and wall pair for the crust.
- `generators/builder.py` or `generators/export.py`: the `<zone>_EnvironmentEmitters.txt`
  sidecar for steam.
- `generators/resize.py`: already a step 246 follow-up (a resize moves rooms without their
  regions): every pool kind inherits it.
- Tests: `tests/test_lava_pools.py` generalised; the walk gate's
  feature tests; record_rooms and record_worlds goldens recaptured with what moved named.

### Suggested tasks (for the lead to open)

1. Pools of every kind (water, slime, lava fissure) on step 246's machinery: semantics,
   geometry, room_layouts, traverse, edits, expand.
2. Sunken floor and pit Features with their steps and ramp: room_features, room_layouts,
   geometry, traverse, layouts.toml.
3. Lava set: lavafall, island and footbridge, a channel under a Bridge.
4. Steam emitters: the emitter sidecar, and a look in the client on the local server (it is
   the only one that shows them).
5. A human look in 3D at a lava_forge zone and a temple zone.

## Open questions

- **Emitter definitions:** whether `EmitterDefIdx` (Lavastorm's steam is 49 and 50) indexes
  a client-wide table, so a new zone's file can name it. Only the test client shows it.
- **Slime in the client:** WLD has a slime region (`SLN_`). Our EQG regions have no slime
  prefix, so slime rides `water` (the player swims in it) with a green sheet.
- **Rates:** above stock on purpose. To be counted over seeds 1 to 40 once built, and judged
  by the user's look.
