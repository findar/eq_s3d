# Design — S-240 Ladders (roadmap step 240)

Written at master `e091ddc2` (branch `agent/s240`). Requirement: [S-240-Req-1](requirements.md#s-240-req-1) (how stock builds a
ladder is measured, and a design says how ours would be built and gated). The survey is
[`scripts/ladder_survey.py`](../../../../../scripts/ladder_survey.py); its numbers are in task 1's commit.
Gotchas: [LESSONS](../../../../LESSONS.md), "File formats" and "Geometry / fields".

## What stock does

### Which models are ladders

The client knows a ladder by a mark on the model, not by its shape:

- **`.s3d` (Classic to PoP).** A WLD actor (fragment 0x14) has a callback name. Most say
  `SPRITECALLBACK`; a ladder says **`LADDERCALLBACK`**. The RoF2 client's `EQGraphicsDX9.dll` lists that
  name beside `TREECALLBACK` and `SPRITECALLBACK2`. The shared models are `LADDER14`, `LADDER20`,
  `LADDER28`, `LADDER42` and `LADDER60` in `gequip.s3d` (each named for its height), copied into the zones'
  own `<zone>_obj.s3d` and placed in `objects.wld`; zones add their own (`LADDERDK400` in Dulak,
  `LADDERHF400` in Hate's Fury, 132 u, `LADDERGLKOUT` in Grimling and Valor, `LADDERCB101` in Cabilis and
  Thurgadin). A few models named like ladders keep the sprite callback (Guk's `GUKLADDER700/701`, 8 u
  pieces lying flat, the Bazaar's `BZLADDER400`, Hate's Fury's `HFLADDERDOWN400`, Scarlet's
  `GLKOUTLADDER`): ladder-shaped decor, not climbed (Scarlet's is Grimling's climbed lookout ladder with
  the sprite callback).
- **`.eqg` (GoD on).** A `.mod` has no callback, so the name is the mark. The same dll lists **`OBJ_LADDER`**
  and **`LADDER`**. Stock names them `OBJ_LADDER_*` almost always (`OBJ_STABLELADDER`, `OBJ_MINE_LADDER`,
  `OBJ_FOOTLADDER`, `OBP_LADDER` are the others). Which of the two strings the client tests is not known
  from the files; a name that starts `OBJ_LADDER` meets both.

The server agrees a ladder is a thing you climb: its animation list has `Ladder Climb` (`ladderclimb`).

### How many, where

Over the whole install (`python scripts/ladder_survey.py`, 13 s): **257 ladder placements**, of which
**231 are climbed** (118 with the callback, 113 `.eqg` by name) in **58 zones**, and 26 are `.s3d` decor
(the sprite-callback models above). By era: Classic 74 placements, Kunark 24, Velious 6, Luclin 5, PoP 3,
other `.s3d` 6, GoD on 113. By zone they bunch: Guk (gukbottom 16, guktop 14), Sarith City 16, Cabilis
East 15, Buried Sea, Hills of Shade and Redfeather 11 each, Mechanotus 10; most zones place one to five.
The common models: `LADDER14` 31, `OBJ_LADDER` 31, `OBJ_LADDER_RPC` 22, `LADDERCB101` 20, `LADDER20` 19,
`LADDER60` 14. Every placed model was found and measured.

In the 42 Classic-PoP dungeons the stair survey reads (606 stairs, 37 flooded shafts), ten zones place
**52 ladders**: Guk 30, Cazic-Thule 5, Unrest, Permafrost, Runnyeye and Necropolis 3 each.

| (p10 / p50 / p90) | all 231 | `.s3d` (118) | `.eqg` (113) | the 42 dungeons (52) |
|---|---|---|---|---|
| height as placed (u) | 15.4 / 29.9 / 72.6 | | | |
| width (u) | | 3.5 / 3.5 / 8.7 | 3.9 / 6.3 / 14.4 | |
| rise, floor to floor (u) | 14.0 / 28.0 / 60.5 | 14.0 / 24.0 / 53.5 | 16.0 / 45.3 / 72.6 | 13.9 / 20.0 / 44.6 |
| lean (deg) | 0 / 0 / 14.8 | 69 of 118 lean 5° or more, p50 7°, p90 18.5° | 9 of 113 | p50 10.9° |
| overshoot, top over the upper floor (u) | -1.4 / 0.1 / 8.8 | -1.7 / 0.0 / 5.1 | -0.9 / 0.2 / 8.8 | -0.7 / 0.1 / 1.3 |

### How a player climbs one

**Not by a ramp.** Under and around every stock ladder the zone's collision is flat floor and upright
wall. The survey reads every collidable face within a player's width (3 u) of each ladder,
from 4 u under its foot to 4 u over its top (the ladder's own faces taken out):

- the **walk gap**, the largest climb between walkable heights from the floor at the foot to the floor at
  the top, is **13.2 / 26.8 / 63.7 u** (p10 / p50 / p90): far over the walk gate's 3 u step-up, and over
  any step a player takes. **226 of 231** columns can't be walked; the 5 that can are short decor or a
  ladder beside a stair (oldblackburrow's `OBJ_LADDER_TALL` is an invisible box beside a 30° ramp);
- the **sloped faces** (5-85°) cover **0.00** of the rise at the median (p90 0.65, where a ship's or
  Mechanotus' stair or a hill passes nearby); steep faces are 0 % of the column's area at the median;
- the server's own map gives the same walk gap (12.8 / 29.9 / 69.4 u).

So the **client** carries the player up the ladder: the marked model is the whole mechanism. Nothing in
the zone mesh, and nothing in the server, makes the climb.

The models themselves:

- **Classic.** A pair of rails and rungs, 3.5 u wide and 0.7 u deep at scale 1, as long as its name says
  (`LADDER14` is 15.6 u). The zone's own copy collides (every face solid); the `gequip` copy doesn't, nor
  does Cabilis' and Thurgadin's `LADDERCB101` (all 20 placements pass-through): the callback, not the
  faces, makes the climb. Placed at scale 0.27 to 2. **Most lean**: the second rotation of the 0x15
  placement tilts the ladder about its own y (read negated, as the server's map places it), its top
  toward the ledge it reaches (guktop's lean up to 34°), and the top then meets that ledge within a unit.
- **GoD on.** Each model carries an **invisible slab**: one box (12 faces, sometimes 6 or 10) in an
  invisible material (`alpha`, `transp.dds`, `no_texture_c.dds`) a few tenths of a unit deep, as wide
  as the rungs and as long as the ladder, laid over the rung face. It is solid. The player meets a flat
  upright face, not the rungs, so the climb doesn't snag on them. The rest of the model collides too.

### Where the player gets on and off

- **Foot**: the lower floor runs under the ladder; the foot sits on it (or up to a unit into it).
- **Top**: the ladder ends level with the upper floor, overshoot 0.1 u at the median (the dungeons:
  -0.7 to 1.3 u, p10-p90): a player steps off the top rung onto the floor. The `.eqg` p90 (8.8 u) is
  ladders that run on past a deck or a platform's rail.
- **A ledge or a hatch.** The upper floor is within 1.7 u of the ladder's middle at the median; 71 of 204
  measured are under 1 u (the floor round the ladder on more than one side: a hatch or an opening, as
  Qeynos' tower); in the dungeons nearly all are ledges (one hatch in 50), the
  ladder leaning on the ledge's face with its top at the lip.

### What the EQEmu server makes of it

- **The map holds the ladder** (226 of 231; Oggok's five are left out): its model with the
  per-polygon `vis` byte set on all its faces for 188, so the server's line of sight and best-Z see it as
  solid.
- **The navmesh doesn't climb it.** Only 14 ladders (10 in guktop, one each in acrylia, cazicthule,
  kerraridge and permafrost) have an off-mesh link whose two ends sit at the ladder's foot and top; those
  links were placed by hand. Every other ladder is a place NPCs can't path: a mob on the ledge can't come
  down it, and a player can't be followed up it.
- Nothing in the server marks a ladder as such: it is an animation (`Ladder Climb`), not a region or a
  door.

### Hand reads

Read one by one against the survey (`ladder_survey.py --list`, and the zone mesh around each):

1. **qeynos `LADDER14`** at (31.3, -580.9, 0), scale 2, upright: a guard tower. Floor at 0, the tower's
   upper floor at 30 around the ladder's top on every side (a hatch, head reach 0.7 u), the ladder's top at
   29.2. The column holds flat floor (81 %) and upright wall (19 %), nothing sloped: a 28-30 u climb.
2. **guktop `LADDER14`** at (614.0, 441.3, -84.0), leaning 26.7°: floor at -84, a ledge at -71 whose lip
   the ladder's top meets (overshoot 0.02 u), its top 6.9 u out from its foot toward the ledge. A 13 u
   upright wall, nothing sloped. The server's navmesh has a hand-made off-mesh link from the foot
   (613.7, 440.1, -84) to the ledge (613.3, 451.4, -71).
3. **unrest `LADDER28`** at (693.7, 105.6, -46.0), scale 0.85, leaning 7.7°: floor at -46, an upper floor at
   -22, the ladder's top 0.25 u under it. 76 % of the column is upright wall; the walk gap is 20 u.
4. **freeportsewers `OBJ_LADDER_D`** at (203.2, -489.3, -101.1), upright: a manhole from the sewer at
   -139.8 to the street at -99.7 (40 u), the ladder 1.2 u short of the street. 12-face invisible slab. The
   shaft has a few ledges (the walk gap is 18 u, not 40) but nothing walks up it.

## How we'd build one

A ladder is **a marked model plus plain collision**, as stock builds it. Nothing new is needed in the zone
mesh, and a ramp hidden behind the ladder would be wrong twice: stock doesn't, and a player would walk
up it with the walk animation.

- **The model.** A procedural ladder written as its own `.mod`, named **`obj_ladder_<race>.mod`** (ZON
  model `OBJ_LADDER_<RACE>`), so both strings the client may test are in the name. Two rails and rungs at
  the race's scale: width 3.5 u for a human (stock's), a rung every 1.5-2 u, rail and rung faces textured
  from the zone's wood or metal recipe (no client art). Its length is the climb plus a short overshoot
  (flush: stock's top is 0.1 u over the upper floor at the median), its foot on the lower floor.
- **The slab.** One box, solid, in an invisible material (`SHADER_ALPHA` with a transparent texture), 0.3
  u deep, rung-wide and full length, over the rung face: the GoD-on model's own way to give the climb a
  flat face. The rails and rungs stay solid too, as stock's.
- **The lean.** Upright where the ladder stands in a shaft (a hatch or a manhole); leaning 5-20° where it
  stands against a ledge, its top on the ledge's lip, as Classic's lean (p50 7°, p90 18.5°). Drawn per
  ladder from the seed.
- **The ends.** The lower floor runs to the ladder's foot. The upper floor meets the ladder's top: a
  **ledge** (the ladder against its face, the lip at the top rung) or a **hatch** (a hole in the upper
  floor a body and a half wide, the floor round it on three sides, the ladder in the hole). No railing
  across the ladder's side of the ledge or hatch.
- **No climb in the mesh.** The wall behind the ladder is an ordinary wall; the shaft an ordinary shaft.
- **The sidecar** records each ladder (its corridor, foot, top, facing and model) as advisory data, as it
  records the stairs, and the SQL export says nothing: a ladder is a placed object, not a door.

## Where the layout would choose one

A ladder replaces a planned stair, as a water column does
([`generators/shafts.py`](../../../../../generators/shafts.py)): it takes the stair's place in the
stairwell the layout already keeps for it, so no route, clash check or room moves.

- **Which climbs.** Short, steep ones: a rise of 14-45 u (the dungeons' ladder rise, p10-p90; 20 u
  at the median), where a Switchback or tower would be built. Stock
  climbs everything longer by stair. The share is stock's ladder-to-stair ratio in the same dungeons
  (52 ladders over 606 stairs, about 0.086, a little over twice the shafts' 37/606), drawn from its own
  salted rng (`:ladders`) as the shafts are. A ladder needs only its width and a body's depth in front
  of it, so it also fits a climb whose stairwell can't hold a Switchback.
- **Who builds them.** Every race may; a builder race (human, gnome, dwarf) leans toward hatches and
  manholes, a digging race's ladder is a rough pole-and-rung one in a pit (the S-218 pit's shaft is the
  natural seat), a giant or a dragon doesn't climb ladders (its climbs stay stairs).
- **Never the only way.** As a shaft: a ladder is never the only way to a climax room or to a room a lock
  needs, there and back. That keeps a zone walkable for the server's NPCs, which can't climb (below).
- **A layout suggestion, not geometry.** Pacing and gating stay advisory; a ladder changes nothing they read.

## What the walk gate must learn

Today the gate would read a ladder's two floors as apart, and fail the zone: the column is a wall the
walk can't climb, exactly as stock's. It must learn a third link, after drops and swims:

- **`find_climbs`.** From the ZoneSpec's ladder records (one per ladder corridor, like the water
  `RegionSpec`), link the standable faces within reach of the ladder's foot (in plan, within a step-up of
  the foot's floor) to those at its top, **both ways**, only between different walk components. Merged
  with the drops and swims (`merge_links`), so the directed reach and the corridor check read it.
- **Proof the ladder is there.** A record alone mustn't pass a zone: the gate checks that a ZON object
  whose model name starts `OBJ_LADDER` stands at the record, its length covering foot to top within the
  overshoot band, and that a body fits beside it at each end (the foot floor in front of the slab, the
  upper floor at the top on the open side).
- **The corridor check** judges a ladder corridor by its climb, as it judges a water column by its swim.
- **The server.** EQEmu's NPCs path on a navmesh that doesn't know ladders: stock has hand-made off-mesh
  links at very few of them. Our ladders get none from the mesh, so a ladder stays off any route an NPC
  must walk; an off-mesh link written with the zone is a follow-up.

## What we don't know yet

- **The climb itself is unverified in the client.** The marks are read from the files and the client's
  dll; whether the RoF2 client climbs a model only because its name starts `OBJ_LADDER`, and how far it
  carries the player past the top, needs a ladder in a test zone on the local server.
- Whether the client wants the slab, or climbs any solid face of a marked model.
