# Design — S-341 Climb and slick (roadmap step 341)

Written 2026-12-07 at master `b5fa2687` (branch `agent/s341`). Requirements:
[S-341-Req-1](requirements.md#s-341-req-1) (climb), [S-341-Req-2](requirements.md#s-341-req-2) (slick),
[S-341-Req-3](requirements.md#s-341-req-3) (what our builds write). The survey is
[`scripts/climb_slick_survey.py`](../../../../../scripts/climb_slick_survey.py); its full printout is in task 1's
commit. Gotchas: [LESSONS](../../../../LESSONS.md), "File formats". The climb side builds on step 240's
[design](../../../P-2-traversable/slices/S-240-ladders/design.md), which found the ladder mark first.

## The short answer

- **Climb: the mark is on the model, never on the surface.** Classic-PoP: a WLD actor whose callback is
  `LADDERCALLBACK`. GoD on: a model named `OBJ_LADDER...` (the client's strings hold `OBJ_LADDER` and
  `LADDER`). No polygon flag, material, shader property or region marks a climbable face; a wall the
  ladder leans on is an ordinary wall.
- **Slick: the mark is a region, never on the surface.** Classic-PoP: a BSP region whose user-data tag
  is `DRN__` with the flag letters `_S_` (or a region named `SLIP_ZONE`). GoD on: a ZON region (or an
  `EQTZ` area) whose name starts `ASL`. The floor under it is drawn and flagged like any other floor; an
  ice texture alone is not slick (Iceclad has 90 million u² of ice-drawn floor and no slick region).
- **The client does the work for both.** The EQEmu server knows the slick region as `RegionTypeIce` (6)
  but only reports it (`#loc`); it moves no one. It knows a ladder only as an animation (`Ladder Climb`).

## What was searched

| Where | What | Read with |
|---|---|---|
| 257 `.s3d` zones (`<zone>.wld`) | every 0x29 region-type fragment's name and user data; every 0x36 zone mesh face's polygon flag and material; the slick region over each up-facing face (BSP point test 2 u over its centre) | `site_survey._frags`, `region_of`; `core.wld._parse_mesh` |
| every `.s3d` (all 1010, every `.wld` inside) | every 0x14 actor's callback name; its mesh's polygon flags, ladder actors apart | the survey's `wld_callbacks` |
| 1057 `.eqg` (250 zones) | binary ZON regions or `EQTZ` `.dat` areas, by prefix; every `.ter`/`.mod` material's shader and property names and every polygon's flags, ladder models (name holds `LADDER`) apart; `EQTZ` quad flags | `core.zon`, `core.terrain_dat`, `core.ter` |
| EQEmu server source (`F:\emu\code`, read only) | the region enum (`zone/water_map.h`), every use of `RegionTypeIce`/`RegionTypeSlime`, `ladder`, `climb`; the old `azone2` tag reader | grep |
| EQEmu server maps (`F:\emu\server\maps\water`, read only) | the region types of all 493 `.wtr` water maps | the survey's `wtr_types` |
| [zone-utilities `awater`](https://github.com/EQEmu/zone-utilities/blob/master/src/awater/water_map.cpp) (web) | how the server's water maps get their types from the tags | read |
| [LanternExtractor `BspRegionType.cs`](https://github.com/LanternEQ/LanternExtractor/blob/master/LanternExtractor/EQ/Wld/Fragments/BspRegionType.cs) (web) | how a client-format extractor reads the tags | read |
| `eqgame.exe`, `EQGraphicsDX9.dll` (read only) | which tags stand in the client as whole strings | the survey's `client_tags` |

## Climb (S-341-Req-1)

Step 240 found the mark ([its design](../../../P-2-traversable/slices/S-240-ladders/design.md#which-models-are-ladders)):
`LADDERCALLBACK` on a Classic-PoP actor, the name `OBJ_LADDER` on a GoD-on model, and under every stock
ladder plain flat floor and upright wall, with no ramp. This survey checks that nothing else marks it:

| Looked for | Found |
|---|---|
| `.s3d` actor callbacks, every archive | `SPRITECALLBACK` 15935, `TREECALLBACK` 281, `FLYCAMCALLBACK` 254, **`LADDERCALLBACK` 49**: the only climb callback |
| a WLD polygon flag on ladder actors' faces | values 0 (4662 faces) and 0x10 passable (960): the same two values as every other actor (0: 2652976, 0x10: 314700). No flag marks a climb |
| an EQG polygon flag on ladder models' faces | no value on a ladder model that other models lack; bit 0 (passable) and the high bits 16-31 occur everywhere |
| an EQG shader or material property on ladder models | none that other models lack (their property names are all in the common set) |
| a region | none: no region tag in either format names a climb; the server's enum has no climb type |
| client strings | `EQGraphicsDX9.dll`: `LADDERCALLBACK`, `OBJ_LADDER`, `LADDER`; `eqgame.exe`: `LADDER` |
| server | `Ladder Climb` (`ladderclimb`) in the animation list (`zone/dialogue_window.h`); nothing else names a ladder or a climb |

So the RoF2 client climbs a model it knows by its callback or name; it does not climb a surface. A vine
wall or a rope is a model too (a climbable "wall" needs a ladder model laid over it, invisible or not).
Step 308 already writes the GoD-on mark: `OBJ_LADDER_<RACE>_<length>` with an invisible slab. Whether the
client climbs ours is [P-2-101](../../../P-2-traversable/OPEN.md#p-2-101), still open.

## Slick (S-341-Req-2)

### The tags

`.s3d` region types (0x29) over 257 zones, by kind: water 6170, **slick 868**, lava 706, zone line 669,
slime 352, plain `DRN__` 200, PvP 57, water + zone line 23, lava + zone line 6, v-water 5.

A dungeon region's user data is a 46-letter tag: five letters of type, 26 digits, three flag letters,
12 digits (`DRN__00134000000000000000000000_S_000000000000`). Over every `DRN__` tag the flag letters are
**`_S_` 868**, `_N_` 194 (Cabilis East, Cazic-Thule), `__1` 4 (Veeshan's Peak), `__D` 1 (Qeynos
catacombs), `___` 1 (the Sleeper's Tomb). Three Miragul's zones (mirb, mird, mirf) name 13 regions
`SLIP_ZONE` with the same `_S_` user data. `SLN__` (352, five zones) is slime: water that hides what is
under it (LanternExtractor: `WaterBlockLos`), not slick.

`.eqg` regions over 250 zones: water 1115, lava 1041, zone line 630, generic 150, **slick (`ASL`) 69**,
other 8, PvP 7.

### Where slick is

| Zone | Format | Slick regions | Slick floor (u²) | Share of up-facing area | Materials under it (largest first) |
|---|---|---|---|---|---|
| skyshrine | s3d | 183 | 637485 | 0.07 | M0005, M0011, SNOW_02, M0003, SNOWBRIKSIDE |
| kael (and kaelshard) | s3d | 82 | 118267 | 0.03 | SNOW_10, M0002, M0005, ICYWALL_1, M0003 |
| velketor | s3d | 167 | 94055 | 0.12 | M0002, GROUND, SLIPICE, SNOWBASIC, BLACKY |
| templeveeshan | s3d | 20 | 73565 | 0.01 | REDCAVEFLO2, REDCAVEWAL1, GREENMARB |
| mird | s3d | 6 | 18792 | 0.04 | SPECVOLMAT, WELLFLOOR01 |
| thurgadinb | s3d | 6 | 13888 | 0.03 | ICYWALL, M0001 |
| mirf | s3d | 6 | 12462 | 0.02 | SPECVOLMAT |
| frozenshadow | s3d | 74 | 12208 | 0.02 | CRAPCOBFLO |
| chardok | s3d | 15 | 11433 | 0.01 | ORANGEROCK3, CAVEDIRT, METALSTUD |
| runnyeye | s3d | 37 | 7929 | 0.02 | SLIMEFLOORDRT |
| mischiefplane | s3d | 22 | 7597 | 0.00 | ROCKFACERS1, M0013, M0002 |
| cazicthule | s3d | 52 | 6912 | 0.01 | FAKEWTR, SLIME1, CARNIGO |
| thurgadina | s3d | 33 | 6225 | 0.01 | ICYWALL, RUST |
| sirens | s3d | 48 | 5943 | 0.01 | BRIDGECHAIN, KEEPFLOOR, SIRENGROUND1 |
| guktop, gukbottom | s3d | 2, 4 | 3067, 2491 | 0.00 | GUKROUNDROCK1 |
| mirb | s3d | 1 | 2806 | 0.00 | SPECVOLMAT, ICEFLOOR05, WATER03 |
| sebilis | s3d | 21 | 2762 | 0.00 | SEBBRIKFLOOR2, SEBFLOOR, FLOOR1 |
| citymist | s3d | 6 | 1331 | 0.00 | FALLS1, SENOBRIKFLOOR2 |
| hole | s3d | 1 | 92 | 0.00 | MARBLE2 |
| alkabormare | eqg | 47 (`ASL_IceA`...`ASL_MoreIceZ`) | boxes ~15-130 u by 17-200 u, 101.6 u tall | | |
| ashengate | eqg | 12 (`ASL_01`...) | boxes 28-219 u across, 9-67 u tall | | |
| icefall | eqg (`EQTZ`) | 8 (`ASL_1`...) | 50-800 u across, 50-200 u tall | | |
| eastsepulcher | eqg | 1 (`ASL_tmpl_bst_slippery_slope`) | 25 × 34 × 34 u | | |
| well | eqg | 1 (`ASL_01`) | 137 × 155 × 12 u | | |

(`.eqg` sizes are the region's full box, `2 × extend`, as the file holds it, signs and all; the survey
does not test which faces stand in an EQG box.)

Over the 21 `.s3d` zones with a slick region: 1.16 million u² of slick floor, 0 to 12 % of a zone's
up-facing area. Ice and snow textures sit under most of the Velious slick (Velketor's `SLIPICE`), but
slick is also slime (Runnyeye, Cazic-Thule), wet stone by water (Citymist's falls, Sebilis), and
Veeshan's red cave ramps. One probe outside the survey (the slick faces' slope, and how far the region
reaches over them, in eight zones) found: Velketor's slick is half level floor and half ramps (p90 44°),
Temple of Veeshan's almost all ramps (p50 19°), Kael's and Skyshrine's mostly level; the region stands
20-80 u or more over the floor (a box the player is wholly inside). The official
[Velketor's Labyrinth overview](https://everquest.com/news/imported-eq-enus-51597) warns of many slippery
ramps, and [another guide](https://www.tentonhammer.com/guides/jan-take-4-1-24-06) of narrow ledges
covered in slippery ice, which fits.

**Ice texture alone is not slick.** The outdoor Velious and other snow zones draw huge ice floors and
place no slick region: Iceclad 90 million u² of ice-drawn floor, Eastern Wastes 150 million, Western
Wastes 75 million, Great Divide 70 million, Wakening Lands 50 million, Cobalt Scar 5.7 million,
Permafrost 0.58 million, Miragul's mira/mirc 0.46/0.50 million: all 0 slick. Where slick exists, only a
little of the ice floor is under it (Kael 3 %, Velketor 5 %, Skyshrine 12 %).

**No surface flag.** Every slick floor face carries polygon flag 0 (or 0x10 for the invisible
`SPECVOLMAT` volume faces in Miragul's), the same values as the zone's other floors. EQG shaders and
material properties hold nothing about friction (the property names are textures, shininess, scrolls,
water colours, grass; none differs on slick floors). `EQTZ` quad flags are 0, 1 (a hole), 2, 4, 128 and
their sums, with no `ASL` link.

### What the client and server make of it

- **Client.** `eqgame.exe` holds `WT`, `LA`, `SL`, `DRN`, `DRP` and the EQG prefixes `AWT`, `ALV`, `AVW`,
  `APK`, `ATP`, `ASL`; `EQGraphicsDX9.dll` holds the six EQG prefixes (not `APV`). So the RoF2 client
  reads the slick tag itself. LanternExtractor reads `drn_` + `_s_` as `Slippery`. The slide is the
  client's own movement; **we have not seen it in our test client** (a follow-up below).
- **Server.** `zone/water_map.h`: `RegionTypeSlime = 5`, `RegionTypeIce = 6`. The only uses outside
  deprecated tools are `#loc`'s "in Ice." and "in Slime." messages. The server's water maps are built by
  zone-utilities' `awater`, which reads any `DRN` tag but `DRNTP` as Ice (so it counts `_N_` and the rest
  as ice too: Cabilis East, Qeynos catacombs, Veeshan's Peak and the Sleeper's Tomb are in the list below)
  and any name starting `SL` as Slime (so Miragul's `SLIP_ZONE` reads as slime), and EQG `ASL` as Ice.
  Of 493 server water maps, 26 hold type 6: alkabormare, ashengate, cabeast, cazicthule, chardok,
  citymist, eastsepulcher, frozenshadow, gukbottom, guktop, hole, icefall, kael, mischiefplane, qcat,
  runnyeye, sebilis, sirens, skyshrine, sleeper, templeveeshan, thurgadina, thurgadinb, veeshan,
  velketor, well. Nothing moves a player or an NPC by it.

## What our builds write (S-341-Req-3)

- **Climb: nothing new.** Keep step 308's model mark (`OBJ_LADDER_<RACE>_<length>` placed in the ZON,
  with its invisible slab). No polygon flag, region or material. A climbable cliff, vine wall or rope is
  a ladder-named model laid over the face (the slab alone, invisible, is enough for the mark if the look
  comes from the wall). If `.s3d` output ever comes ([P-3-9](../../OPEN.md#p-3-9)), its actor needs the
  `LADDERCALLBACK` callback.
- **Slick: an `ASL_` ZON region.** The plumbing exists: a `RegionSpec` of kind `ice` is written as
  `ASL_<id>` (`generators/builder.py` `_REGION_PREFIX`), and `ai/edits.py` already lets a user add one.
  The surface stays an ordinary floor: no flag, no special material. The build step only decides where.

### Build step outline (the next step)

1. **Where.** A slick region goes over ice floor in an ice-tinted zone (the `ice` elemental tint and the
   ice-keep theme), chosen per room: on ramps and narrow ledges first (Velketor's and Veeshan's
   pattern), on some level ice floor second (Kael's, Skyshrine's), at 0-12 % of the zone's floor area
   (stock's range; draw a share from the seed). Never on the floor at a zone line, a door or a ladder's
   foot or head. Optionally on slime floors and the wet stone by a waterfall (Runnyeye, Citymist), off
   by default.
2. **Shape.** One box per stretch: the room's or ramp's plan bounds, from 1 u under the floor to 20-40 u
   over it (stock's boxes stand 20-100 u tall), `ASL_slick_<room>` named; rotation 0 for a box along the
   axes (a turned ramp takes its yaw in radians, the ZON's own unit).
3. **Advisory.** The sidecar lists each slick region with its room. The walk gate ignores it (a slick
   floor is still walkable geometry, as stock's is; the slide is the client's).
4. **Server.** Nothing to add: the server's water map types it Ice and does nothing with it. If the
   export ever writes a `.wtr` ([P-3-6](../../OPEN.md#p-3-6)), an `ASL` box is type 6.
5. **Proof.** A human task in the test client: walk onto a slick ramp in a built zone and see the slide
   (the stock check first: Velketor's ramps on the local server).

## Follow-ups

- The slide on a slick region is unseen in our test client, stock or built (a human check in the build
  step).
- The other `DRN__` flag letters (`_N_` 194 in Cabilis East and Cazic-Thule, `__1`, `__D`) are not
  explained by any source read; the server lumps them in with ice.
