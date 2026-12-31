# 1 — Planted faults in a small look

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-508-Req-1](../requirements.md#s-508-req-1). `blind_look.py` deals no test set when it judges one or two themes, because every judge then holds every theme (`judges_for`), so such a look can never count. Mend the dealing, not the rule.

## Done when
- [x] With one or two themes each judge also gets one test set: planted faults in a fresh dungeon of a theme that is not among those judged, a different one for each judge, chosen from the run's name. `build` builds those zones too, and the key marks them as tests, so that `score` never scores them. With two themes that is two judges with four sets each: two ours, one test, one real. A set of the judged themes is never the test.
- [x] With three themes or more a run deals the sets it dealt before, byte for byte in the key's order (proven over a few run names against the old code).
- [x] `score` counts such a look by the rule as it stands; its words, its limits and its shares are unchanged. If a look still has no planted fault, `draw` says so and stops, so that nobody judges in vain; a flag lets a trial go on.
- [x] A test for each of the above, with no zone built where none is needed; one real `build` and `draw` of a two-theme run, its key and four of its pictures looked at, then its folder deleted.
- [x] [`docs/acceptance/BLIND.md`](../../../../../acceptance/BLIND.md) "How to run it" says how a small look is dealt; the judges' and checker's texts and "The rule for a pass" are untouched.

## Result

✔ d437b3bae · 7291 passed (quick); gate and full: lead batch
