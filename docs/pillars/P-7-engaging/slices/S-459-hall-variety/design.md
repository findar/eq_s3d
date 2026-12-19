# Design — S-459 Halls that vary

## What is there

- **One hall length for a zone.** A plan's Hall length (step 30) scales the graph placement's run
  (`layout.hall_run_scale`), and a raced District can scale its own links' runs in the spring
  relax (`LayoutGenerator._district_halls`, `semantics.RACE_HALL_LENGTH`, empty since step 393).
  No theme sets one, so every theme draws about 9.6 H.
- **Caves already adjoin.** A cave's bearing placement makes a third of its level links throats
  (`topology.embed.THROAT_SHARE`): the rooms rest `THROAT_GAP` (8 u) wall to wall, the far one slid
  only as far as keeps both doors on one line, so the short corridor runs straight (a jogged short
  corridor fails the gate's outline check, cave clumps task 2). The spring placement that built
  themes use has no throats.

## Hall length by theme

A theme's entry in `rules/topology/themes.toml` takes `hall` (a multiplier on the run, as the
plan's Hall length is; absent = 1), read by the Graph run and multiplied into the plan's own Hall
length. Targets, median hall door to door in H at 30 rooms, from the stock analogue
([step 390's stock table](../S-390-layout-review/design.md#stock-per-zone)):

| theme | stock analogue (hall H) | target H |
|---|---|---|
| wizard_lair | cells (proposal 7) | 3 |
| tomb | Befallen 2.8, Kaesora 7.6 | 5 |
| temple, corrupted_sanctum | Mistmoore 4.9 | 5 |
| warren | Blackburrow 7.2, Crushbone and Paw 1.3 | 5 |
| fortress, war_city, ice_keep | Chardok 6.6 | 7 |
| sunken_ruin | Sebilis 11.7 | 9 |
| mine_delve | Najena 10.6, Sebilis 11.7 (proposal 7: galleries 10-20) | 12 |
| cave | Permafrost 5.2, Sol A 11.4 (ours 18) | 10 |

`default` and `lava_forge` stay at 1: an unthemed zone keeps its goldens. A hall can't be drawn
shorter than the run's separation floor (step 30 decision 3), which is where adjoining takes
over. Measured with step 390's graph measure (spec only, no build:
`F:\Dev Projects\eq_s3d-scratch\s390\our_graph.py` and `graphm.py`, copied to the slice's scratch
folder), seeds 1-16, moderate, as drawn.

## Adjoining rooms

A theme's entry takes `adjoin` (a share of links, absent = 0). The spring placement then makes
that share of links throats as the bearing placement does: never a stair, a Bridge, a drop or a
link with a vertical relation, never the entrance's link, and only between rooms on one Level.
The rooms rest `THROAT_GAP` apart with the doors in line, and the separation holds them there
(`_separate_with_throats`). Shares: warren and wizard_lair 0.3 (stock chambers open straight into
each other on 0.30 of edges, cave clumps decision 2), tomb and temple 0.2, fortress 0.15, the rest
0. A throat's corridor is the existing short straight corridor, so its geometry and the gate's
checks are the cave's, already proven.

## Gate and bands

Short halls carry less rise, so a throat stays on one Level (above), and the run's grade cap
(`_assign_elevation`) keeps holding the rest. The quality sweep for the changed keys reruns at
16 and 30 rooms; a band that now fails more than its rule allows is recalibrated on the same rule
(step 19 decision 4), and the commit names it.
