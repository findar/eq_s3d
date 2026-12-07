# Archive — S-320 Floor features

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Survey of floor features over 40 Classic-PoP dungeons (about one floor cut in ten rooms) and a design: pools of every liquid, sunken floors and pits, a ranked lava set | `f85be234`, `d874f551` |

## Decisions

1. **Floor features is step 320** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Seed 2031's room 3 is step 246's forge pool** (`semantics.place_lava`, `geometry._add_lava` and `_add_vent`); nothing else cuts a floor today. The survey (`scripts/floor_feature_survey.py`, 40 Classic-PoP dungeons) puts stock at about one floor cut in ten room-sized floors besides daises: flush water basins commonest, pits deep (24 u p50), sunken floors shallow (4.8 u p50).
3. **Liquids ride regions, dry cuts ride Features** (design "The build"): water, slime and lava fissures extend step 246's pool; sunken floors, pits and islands are Features re-run with the Outline, like a dais. Pits always carry a ramp out (north star: no pits a player can't leave).
4. **Lava gets its own ranked list** (the user, 2026-12-06: "lava vents looks great, would love more novel lava related features"): steam over the lava, lavafalls, a channel under a Bridge, islands with a footbridge, glowing fissures, then hot-rock crust (PoP's look). Rates sit above stock's on purpose (the user asked for more).

## Follow-ups

- Build the design's five suggested tasks: pools of every kind; sunken floor and pit Features; the lava set (lavafall, island, channel under a Bridge); steam emitters; a human look in 3D.
- Whether a zone's `EnvironmentEmitters.txt` can name the client's emitter definitions (Lavastorm's steam is 49 and 50): only the test client shows it.
- Slime has no EQG region prefix of ours; it rides `water` with a green sheet until the client's slime region is known.
