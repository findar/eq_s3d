# 7 — The page opens without markers

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-504-Req-5](../requirements.md#s-504-req-5), decided in [`archive.md`](../archive.md), decision 5. A level opens as a player would see it. The "Lights" and "Room IDs" switches under Overlays start off and still work. A link with `focus=` opens with "Room IDs" on, because a look names its room and the page then shows that room's name alone.

## How it is today
Read on 2026-12-26. In `web/index.html` both boxes, `t-lights` and `t-labels`, are `checked`. In `web/src/main.ts` each box changes the view only when somebody clicks it, so a box that starts unticked would still leave its markers in view. The lamps' light doesn't hang on the first box: `setLightsVisible` hides the balls and the wire domes alone.

## Done when
- [x] Both boxes start unticked, and after every build the view follows both boxes, as it does for the wireframe.
- [x] A link with `focus=` ticks "Room IDs" before the first build. `scene.ts` already hides every other room's name while a focus is on.
- [x] `tests/test_web_panel.py` pins both: the two boxes in the page, the two calls after a build, the tick for a focus.
- [x] `cd web; npx vite build` succeeds.
- [x] [`docs/acceptance/README.md`](../../../../../acceptance/README.md) says, under how to write a look, that a link with `focus=` shows its room's name, and that a look over several rooms asks the person to tick "Room IDs" first.

## Pitfalls
- "Regions" and "Gates" stay as they are: nobody asked about them.
- The boxes keep a person's choice from one build to the next. Don't reset them when a new level loads.

## Result

✔ 772ade6a · 53 passed (tests/test_web_panel.py); frontend build ok
