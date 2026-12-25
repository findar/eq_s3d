# 2 — The judges' page and the score

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-498-Req-3](../requirements.md#s-498-req-3), [S-498-Req-4](../requirements.md#s-498-req-4) and [S-498-Req-6](../requirements.md#s-498-req-6). [Task 1](01-stills.md) puts one planted fault among every theme's own pictures and gives each theme one judge. The planted faults move to sets of their own, each theme gets two judges, and real dungeons join. The page and the score are built on that.

## Done when
- [x] **The deal.** `python scripts/blind_look.py draw` makes 36 sets of ten pictures and deals them to nine judges, four each, in folders of their own, `judges/1/` to `judges/9/`:

  | Sets | What | To |
  |---|---|---|
  | 24 | each of the twelve zones twice, twenty different views | two judges a zone |
  | 9 | nine real dungeons, drawn from [task 7's](07-real-ones.md) list by the run's name | one a judge |
  | 3 | test sets: ten more views of three of our zones, four of them with a planted fault, all three kinds among them | three judges, none of whom has that zone |

  Every view, of ours and of theirs, is chosen by `still.open_views`. The sets' names, `z01` to `z36`, are shuffled over the folders, so nothing marks a real one or a test. `key.json` says for each picture its judge, its set, what it is (ours, real or test), the zone, the view, and the planted fault. The same run name still gives the same bytes.
- [x] A run without `EQ_PATH` leaves the real ones out and says that no theme can pass by it. A run of fewer zones deals the same way to fewer judges.
- [x] `docs/acceptance/BLIND.md` holds, in this order: what the look is for; how to run it, as commands; the judges' instructions; the form of their answers; the checker's instructions and form; the rule for a pass; how steady it is (from [the trial](../../../../../acceptance/RESULTS-2026-12-25-control.md)).
- [x] The judges' instructions and form are the trial's, word for word, with the folder, the sets' names and the counts as blanks: `JUDGED` and the prompt in `C:\Users\andre\.claude\projects\F--Dev-Projects-eq-s3d\c05600f5-638f-4c3b-b434-98cd27e9feba\workflows\scripts\blind-look-judged-again-wf_33d7391e-b7d.js`. They tell a judge that some places may be from the game and that a place they think they know gets no better and no worse score.
- [x] The checker's are taken from `CHECKED` and its prompt in `judge-random-dungeons-wf_22a013b4-e17.js`, beside it. Its "What you have" part is written anew for `analyzer/still.py` (`load`, `draw`, `cast`), `scripts/blind_look.py`, `output/blind/<run>/key.json` and `output/blind/<run>/zones/`. It checks the faults seen at once in our own sets, leaves out the tests and the real ones, and writes in a scratch folder of its own. For each of the judges' nine kinds of fault it has one line on what proves it real: a second point of view, or numbers read from the mesh or its texture coordinates.
- [x] "How to run it" keeps the judges blind. Each judge's folder is copied to a new folder whose path names neither the project nor a theme. A judge is an agent that is given no project instructions, no memory and no commit messages: in Claude Code the `Explore` type, checked on 2026-12-25 to be told only the working folder's path. One a folder, on Opus 5.6. A results page names the model.
- [x] **The rule**, on the page:
  - The look counts when at least two thirds of the planted faults are found. One is found when the judge's answer for that picture has a fault of any kind whose place lies in the key's `box`, widened by 40 pixels on every side.
  - The bar is the mean score of the real dungeons in the same look, less half a point.
  - A theme passes when the mean of its twenty pictures is at the bar or over it, and in at most five of the twenty a judge saw a fault at once.
  - A theme that has passed is done. The next look judges the others, beside real ones again.
  - Tried on the trial, by this rule 9 of its 12 real dungeons pass, and of ours the fortress and the wizard's lair.
- [x] `python scripts/blind_look.py score --name <run> <answers.json>...`, one file a judge, prints: the bar and what it comes from; the table for a results page (theme, score, its two judges' scores, pictures with a fault at once, passed or not, what gives it away most); the planted faults found and missed, by judge and by kind, and whether the look counts; and every fault seen at once in our own sets, to check. An answer that names a picture the key doesn't have, or leaves one out, is an error that says which.
- [x] `tests/test_blind_look.py` (new), no build and no drawing: how sets are dealt (each zone to two judges, no judge the same zone twice, one real one each, each test away from its zone's judges), and `score` on a made-up key and made-up answers (a theme at the bar and one just under it; five and six pictures seen at once; a planted fault found inside the widened box and one just outside it; a look that doesn't count; a missing picture).
- [x] [`docs/acceptance/README.md`](../../../../../acceptance/README.md) links the page. `python scripts/check_links.py` is clean; lint exits 0.
- [x] A run of your own, `build` under the lock and `draw`, looked at: from three folders one set of ours, one real one and one test. Delete it when you finish.
- [x] Quick tier under the lock.

## Pitfalls
- The judges must not learn the project, the themes' names, which sets are real or that faults are planted: nothing in their instructions, their pictures' names or their folder may say so.
- The client's pictures: `output/` is not in git, but a results page and a test must not hold one either.
- `tests/test_still.py` holds that today's `draw` works as it does: those checks change with it. Its checks of `analyzer/still.py` stay.

## Result

✔ 90d2be9a · 6310 passed (quick ✔; gate and full: not asked for, no build changes)
