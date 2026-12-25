# 2 — The judges' page and the score

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-498-Req-3](../requirements.md#s-498-req-3) and [S-498-Req-4](../requirements.md#s-498-req-4). [Task 1](01-stills.md) puts one planted fault among every theme's own pictures. A judge who is awake then marks every theme down, so no theme could pass. The planted faults move to zones of their own, and the page and the score are built on that.

## Done when
- [ ] `python scripts/blind_look.py draw` deals the run's zones to three judges, four each, and writes each judge a folder of their own, `judges/1/` to `judges/3/`. A folder holds its four zones, ten honest pictures each, and a fifth zone that tests the judge: ten pictures of a zone another judge has, from views that zone's own set doesn't use, four of them with a planted fault, all three kinds among them. The 15 names, `z01` to `z15`, are shuffled over the three folders, so nothing marks a test zone. `key.json` says, for each picture, its judge and whether its zone is a test. The same run name still gives the same bytes. A run of fewer zones has fewer judges; a run of one has no test zone, and says so.
- [ ] `docs/acceptance/BLIND.md` holds, in this order: what the look is for; how to run it, as commands; the judges' instructions; the form of their answers; the checker's instructions and form; the rule for a pass. The source is `JUDGED`, `CHECKED` and the two prompts in `C:\Users\andre\.claude\projects\F--Dev-Projects-eq-s3d\c05600f5-638f-4c3b-b434-98cd27e9feba\workflows\scripts\judge-random-dungeons-wf_22a013b4-e17.js`, the ones used on 2026-12-25:
  - The judges' prompt is copied word for word, with the folder, the zones' names and the counts as blanks.
  - The checker's is copied too, but its "What you have" part is written anew for `analyzer/still.py` (`load`, `draw`, `cast`), `scripts/blind_look.py`, `output/blind/<run>/key.json` and `output/blind/<run>/zones/`. It is told to leave out the test zones and to write in a scratch folder of its own. For each of the judges' nine kinds of fault it has one line on what proves it real: a second point of view, or numbers read from the mesh or its texture coordinates.
- [ ] "How to run it" keeps the judges blind. Each judge's folder is copied to a new folder whose path names neither the project nor a theme. A judge is an agent that is given no project instructions, no memory and no commit messages: in Claude Code the `Explore` type, checked on 2026-12-25 to be told only the working folder's path. Three judges, one a folder, on Opus 5.6. A results page names the model.
- [ ] The rule, on the page:
  - A theme passes when its zone's verdict is "pass" and no fault a player would notice at once is confirmed in its pictures.
  - A planted fault is found when the judge's answer for that picture has a fault of any kind whose place lies in the key's `box`, widened by 40 pixels on every side.
  - A look counts only when at least two thirds of the planted faults are found.
- [ ] `python scripts/blind_look.py score --name <run> <answers.json>...`, one file a judge, prints: the table for a results page (theme, mean score, verdict, what gives it away most), from each theme's own zone alone; the planted faults found and missed, by judge and by kind, and whether the look counts; for each test zone, the mean of its honest pictures beside the mean its own judge gave that theme, which says how far two judges differ; and every "at once" fault in an honest picture, to check. An answer that names a picture the key doesn't have, or leaves one out, is an error that says which.
- [ ] `tests/test_blind_look.py` (new), no build and no drawing: how zones are dealt (every theme once, each test zone from another judge's zone), and `score` on a made-up key and made-up answers (a fault found inside the widened box, one just outside it, a look that doesn't count, a missing picture).
- [ ] [`docs/acceptance/README.md`](../../../../../acceptance/README.md) links the page. `python scripts/check_links.py` is clean; lint exits 0.
- [ ] A run of your own, `build` under the lock and `draw`, looked at: one test zone and one honest zone from each folder. Leave it in `F:\Dev Projects\eq_s3d-scratch\s498page\` for [task 6](06-steady.md) and say which commit it was built from.
- [ ] Quick tier under the lock.

## Pitfalls
- The judges must not learn the project, the theme names or that faults are planted: nothing in their instructions, their pictures' names or their folder may say so.
- A zone has about 45 views and its own set uses ten. The test zone's come from the rest.

## Result
