# Archive — S-217 Near districts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An intruder's Levels past its host's climb its own storeys, and a storey up from the host's top Level clears its rooms (seed 2033's 238 u stair link gone) | `ac9489dd`, `828ed6de` |
| 2 | Acceptance: [step 217](../../../../acceptance/S-217-near-districts.md) | `81cac7a0` |

## Decisions

1. **Near districts is step 217** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **An intruder's Levels past its host's climb its own storeys** (task 1). The heights came from the stack:
   every room at Level x the zone's floor-to-floor height, sized on the zone's tallest (giant) room, so a goblin
   Level under the giants' sat a giant storey down (seed 2033: a 238 u stair link). Now an intruder on a Level its
   host has stands at the host's height there; a Level below all the host's goes on from the host's lowest Level
   in storeys of the intruder's own tallest room; a Level above them first clears the host's rooms on its top
   Level, then climbs the intruder's storeys (`_near_storeys`, `_Stack.bases`). Classic builds and stacked builds
   without an intrusion are unchanged; a race-less warren with smaller rooms changes too.
   - Tried first: every intruder Level pivoted on its Threshold's host room. It lost breaches (4136 -> 4097,
     no-breach pairs 25 -> 35): a goblin Level the giants also have moved off the rooms it breached flat.
   - Then every Level past the host's in the intruder's storey, up as well as down: breaches 4137, but a goblin
     room above the giants could no longer stand over a giant hall, the plan moved, and raced graph moderate 16
     seed 2002 lost a breach (step 208's test).
   - Step 120's sweep: links 6490 -> 6500, breaches 4136 -> 4146, no-breach pairs 25 -> 22; link rise max
     794 -> 610, links over 250 u 145 -> 70; District gap p90 112.5 -> 101.3, max 790 -> 521. 224 zones change.

## Follow-ups

- An intruder Level its host also has keeps the host's storey, so a warren spanning two giant Levels still climbs a
  giant storey inside itself, and a breach between those Levels with it (raced graph dramatic 16 seed 2027, goblin
  room_9 to the mine's room_7: 241 u).
- A breach can join rooms several Levels apart where the breach pass finds no nearer pair (raced graph moderate 24
  seed 2023: two breaches still climb about 440 u). Preferring a breach between near floors is the breach pass's.
- The 248 changed zones are unchecked in 3D beyond the acceptance file's three seeds.
