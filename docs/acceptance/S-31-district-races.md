# S-31 District races — acceptance

The manual 3D pass for [step 31](../pillars/P-7-engaging/slices/S-31-district-races/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first. Moved from the single `docs/ACCEPTANCE.md` in project-docs task 4; the text is unchanged.

## Step 31 — District races

> Roadmap step 31 (`zone-generator-district-races`). At step 30's look the user asked for a
> giant fortress that goblins tunnelled into to overlap, and for entries between Districts that
> don't meet flush to become one-way drops ("a drop in, and then a different drop out", never
> the only way back). Each District may now carry its own **race**, which sizes its rooms and
> halls by that race's body height H (giant 22 u, goblin and human 6 u). A giant District's halls
> default to **3x** (archive decisions 2–3), and no hall runs past **164 H** of the race that
> sizes it (decisions 18 and 21). A new relationship, **intrusion**, joins the
> intruder (the District farther from the entrance) to its host by up to **3** links: the
> Threshold plus **breaches**, each sized by the smaller race (decision 7). Each link between
> Districts is flush, or one time in ten a **drop** of up to 80 u into its lower room's wall
> (decisions 10–13). The gate walks a drop one way only and needs every room reachable both
> ways. An intruder entered only by drops gets a flush **return** from its room farthest from
> the landing. A host room a breach enters draws 1 in 3 of its decor lines from the intruder
> (decision 9).
>
> Restart the Server on the merged code first (with `EQ_PATH` pointing at the RoF2 install) and
> check no stale-code banner shows. Then walk the cases in the viewer.

Every build ran through `/api/generate` (rule planner, no API key, `EQ_PATH` =
`F:\everquest_rof2`, branch `agent/races-17` at `66e9f96`). Controls cases send
`zone_type` dungeon, Verticality **Moderate**, Size medium, `districts` true, `district_plan`
`[{"purpose": "fortress", "race": "giant"}, {"purpose": "warren", "race": "goblin"}]` and no
zone race, as the task 10 intrusion sweep does. Each passed the gate and the Format_Checker on
its first build with no warnings and no quality fault. Measures are from each build's
`.spec.json` and `.zone.json`: halls door to door (`scripts/grid_score.py` `corridor_length`,
throats left out) in the H of their District, links in u and in the H of the race that sizes
them (`semantics.corridor_race`; goblin here, 6 u). A 16- or 24-room plan of two Purposes gets
a third District at the zone's race (human).

> Task 17 re-pinned cases i, d, r and p. Before it, a link between Districts was laid, bounded
> and capped at the larger race's H, so goblin links ran 18 × 15 u but 75–340 H long (cases d
> and i, up to 3,123 u). Each link now keeps the lengths of the race that sizes it (archive
> decision 21): over the task 10 sweep (seed 31) links went from p50 89 H, max 1,128 H to
> p50 20 H, max 156 H, and over the prompt's seeds 2020–2029 from p50 198 H to 18 H. On the old
> seeds case i lost its goblin breaches, d and r their drop loops, and p (2020) its goblin breach.

| Case | Settings | Seed | Build | Time | Vertices |
|---|---|---|---|---|---|
| i | Layout **Graph**, Rooms **16**, relationship **intrusion** | 2008 | `gen_1795822890_4948de` | 26.0 s | 50,561 |
| d | Layout **Graph**, Rooms **24**, relationship **intrusion** | 2044 | `gen_1795822977_cca44b` | 31.8 s | 41,039 |
| r | Layout **Classic**, Rooms **16**, relationship **intrusion** | 2048 | `gen_1795822733_3702d7` | 8.4 s | 3,052 |
| v | Layout **Graph**, Rooms **24**, relationship **intrusion** | 2013 | `gen_1795822353_16d78a` | 58.6 s | 82,244 |
| f | Layout **Graph**, Rooms **12**, relationship **factional** | 2000 | `gen_1795822411_d64885` | 21.3 s | 35,456 |
| p | Prompt "a towering giant fortress the goblins tunnelled into, with 16 rooms" | 2027 | `gen_1795822742_765156` | 32.2 s | 50,849 |

| Case | Districts (Purpose, race, rooms) | Halls in District, p50 / max (H) |
|---|---|---|
| i | D0 fortress giant 5 · D1 warren goblin 4 · D2 mine_delve human 7 | 17.9 / 33.3 · 11.3 / 25.0 · 12.2 / 35.2 |
| d | D0 fortress giant 7 · D1 warren goblin 8 · D2 corrupted_sanctum human 9 | 18.3 / 26.7 · 10.7 / 23.1 · 14.5 / 30.3 |
| r | D0 fortress giant 6 · D1 warren goblin 5 · D2 cave human 5 | 20.3 / 24.5 · 8.2 / 27.3 · 10.2 / 17.5 |
| v | D0 fortress giant 10 · D1 warren goblin 7 · D2 mine_delve human 7 | 23.2 / 97.5 · 9.1 / 18.6 · 7.8 / 32.7 |
| f | D0 fortress giant 8 · D1 warren goblin 4 | 25.7 / 33.9 · 12.1 / 16.8 |
| p | D0 fortress giant 6 · D1 warren goblin 5 · D2 mine_delve giant 5 (zone race giant) | 18.9 / 28.2 · 10.6 / 17.4 · 12.5 / 33.6 |

Every link between Districts in these builds is 18 × 15 u (goblin/human sized) and runs
3.9–32.6 H (23–196 u). Every hall is under the 164 H cap of its own race.

### R.1 — The goblins in the giant fortress (case i)

- [ ] **[MUST] Three flush links, goblin-sized breaches in giant walls** — Case i, giants
      (D0) to goblins (D1): the Threshold `corr_10` (room_2 → room_4, `seam` form, 131 u =
      21.9 H), and breaches `corr_15` (room_1 → room_9, 87 u = 14.5 H) and `corr_16` (room_2 →
      room_8, `seam`, 121 u = 20.2 H). All flush, no drop. Each is 18 u wide and 15 u high where
      it cuts into a giant room: it should read as a rough goblin hole in a giant wall, small
      against the hall, with a ragged edge, not a doorway built to the room. Each should also
      read as a short goblin tunnel, a few goblin lengths, not a long hall. Walk all three both
      ways. D2 (human) joins D1 by the Threshold `corr_13` and a breach `corr_3` (room_10 →
      room_8). Not looked at in the 3D viewer for this section.
- [ ] **[MUST] Mixed boundary rooms** — Case i: the host rooms the goblin breaches enter took
      goblin decor: room_1 (2 spilled lines, 10 Props) and room_2 (2 lines, 12 Props). Each should
      keep its giant walls and size, with some goblin-sized props standing in it near the breach
      side, like the warren spilling in. Say whether it reads as overlap or as clutter. (Goblin
      room_8 also took 2 human lines from D2's breach.) Not looked at in the 3D viewer for this
      section.
- [ ] **[MUST] Giant halls and goblin halls** — Case i: the giants' halls run 17.9–33.3 H
      (393–732 u) door to door, the goblins' 11.3 H median (68 u). Walk one of each: a giant hall
      should feel built for something four times your height, the warren tight. Then case v,
      whose giant halls are the longest here (23 H median, **97.5 H** = 2,144 u at most): long,
      but under the 164 H cap. Say whether the giant default (3x) stays. Not looked at in the 3D
      viewer for this section.

### R.2 — Drop in, cross, flush back (cases d and r)

- [ ] **[MUST] The drop in is one-way** — Case d: the Threshold `corr_7` (`frame` form) joins
      giant room_1 (floor 0.0) to the goblins' room_2 (floor −10.7) and enters room_2 **7.0 u** up
      its wall (102 u = 16.9 H). Walk room_1 → `corr_7`: you should drop into room_2 and not be
      able to climb back up to the sill. 7 u is the smallest drop the draw makes (6–80 u), so
      check it reads as a ledge, not a step you can jump. Not looked at in the 3D viewer for this
      section.
- [ ] **[MUST] The forced crossing and the flush way back** — Case d: the only other way between
      D1 and the giants is the breach `corr_24`, flush, from giant room_1 to goblin room_6 (1 hop
      from the landing; 71 u = 11.8 H). From room_2 walk to room_6 and out through `corr_24`. It
      should be a level breach both ways. Then case r, the same loop the other way round: classic
      seed 2048's goblins (D1) link to the giants only by the Threshold `corr_8`, a **79.2 u**
      drop out of goblin room_5 into giant room_6 (183 u = 30.6 H), and the breach `corr_1`,
      flush, from giant room_6 to goblin room_9 (1 hop from room_5; 179 u = 29.8 H). Enter D1 at
      room_9, cross to room_5 and drop into room_6; check you can't climb back. Not looked at in
      the 3D viewer for this section.
- [ ] **[MUST] A visible drop in a Graph 24** — Case v: the breach `corr_0` (`breach` form) runs
      from giant room_4 (floor 0.0) to goblin room_11 (floor 14.0) and enters room_4 **56.2 u** up
      its wall (84 u = 14.1 H). The goblins' Threshold `corr_6` (room_4 → room_8, `seam`, 71 u) is
      flush. From room_4 look up: the goblin hole should sit high in the giant wall with nothing
      to climb. Walk room_11 → `corr_0` and drop. Host room_4 took goblin decor (3 lines, 8
      Props). Not looked at in the 3D viewer for this section.

### R.3 — Two races, no intrusion (case f)

- [ ] **[MUST] One Threshold, two sizes** — Case f (factional): the goblins (D1, 4 rooms) join
      the giants (D0, 8 rooms) by the Threshold `corr_0` alone (room_2 → room_1, flush, 71 u =
      11.8 H, 18 × 15 u). No breach, no drop, no goblin decor in giant rooms. Giant halls
      17.1–33.9 H, goblin halls 8.6–16.8 H. Walk from the giant entrance to the goblins: one
      goblin-sized way in, the two Districts' rooms and halls clearly two sizes. Not looked at in
      the 3D viewer for this section.

### R.4 — The prompt (case p)

> Case p was re-pinned at task 17 (branch `agent/races-17`, `66e9f96`) from seed 2020, which no
> longer has a goblin breach, to 2027. Over seeds 2020–2029 every build passes on its first
> attempt and 7 of 10 have a goblin breach (2021, 2022, 2025–2029); 2020, 2023 and 2024 join the
> goblins by the Threshold alone (R.5). Links run p50 18 H, max 90 H of goblin.

- [ ] **[MUST] The words** — The prompt plans Layout Graph, Theme fortress, zone race giant,
      Verticality Dramatic, District plan fortress/giant + warren/goblin, relationship
      intrusion. A third District (mine_delve) takes the zone race, giant. Not looked at in the
      3D viewer for this section.
- [ ] **[MUST] Goblin breaches into the giant fortress** — Case p, giants (D0) to goblins (D1):
      the Threshold `corr_8` (room_2 → room_5, `seam`, flush, 84 u = 13.9 H), and two breaches
      in `breach` form: `corr_1` (room_1 → room_10, flush, 77 u = 12.8 H) and `corr_2` (room_3 →
      room_12, flush, 71 u = 11.8 H, the goblin floor 14 u above the host's). Each is 18 × 15 u:
      a goblin hole in a giant wall. Walk both breaches both ways. Host room_1 took goblin decor
      (3 spilled lines, 8 Props), room_3 (2 lines, 5 Props). D2 (giant) joins the goblins, not
      D0: by the Threshold `corr_4` and a breach `corr_0` (room_9 → room_8), both goblin-sized and
      flush. Not looked at in the 3D viewer for this section.

### R.5 — Known, not this step

- **An intrusion can get no breach** (case p's prompt, seeds 2020, 2023 and 2024): on
  Verticality Dramatic the goblin and host rooms can sit on different Levels or lie too far
  apart, or every breach can be lost to the corridor-conflict pass. The goblins then join by
  their Threshold alone (archive follow-up). Since task 17 a breach must also be no longer than
  twice the pair's longest goblin-sized link, so fewer are drawn: over the task 10 sweep
  (seed 31) pairs with 2+ links went from 82 % to 68 %, Graph 16 losing the most.
- **Drops mostly land in the giants' rooms.** A drop lands where the ceiling has more room
  (decision 13), so in a giant host they usually run out of the goblins. Drops into the goblins
  are short: over graph 24 seeds 2000–2099, 7 seeds drop into the goblins, all 7–13 u (case d
  is one). Case r's loop runs the other way.
- **Long links between Districts were fixed at task 17** (archive decision 21): a goblin link
  is now laid, bounded and capped in goblin H (sweep max 156.5 H = 939 u, was 1,128 H). A
  giant hall still runs up to 164 H of giant.
- **A third District at the zone's race** (human here) is breached too, and its host rooms can
  spill its decor (archive follow-up).
- **Classic zones draw no wall styles,** so a classic breach (case r) is a plain extra link with
  no rough break.
- **Nothing in this section was looked at in the 3D viewer.**
