# 6 — Does the look give the same answer twice

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-498-Req-4](../requirements.md#s-498-req-4). The first release waits on this look, so its answer has to be steady: if other judges would score the same pictures a point apart, a pass means little. Two sets of three judges judge the same pictures, by the page, without knowing of each other.

## Done when
- [ ] The set [task 2](02-score.md) left is judged twice, by six fresh judges started as the page says. Nothing on the page changes between the two.
- [ ] `docs/acceptance/BLIND.md` has a part, "How steady it is": for each theme both scores and both verdicts, the largest and the mean difference, and the planted faults each set of judges found.
- [ ] If the two sets disagree on whether a theme passes for more than two themes of the twelve, or their scores differ by over 0.5 on average, the rule changes before [task 4](04-again.md) relies on it (two sets of judges and their mean, say), and the archive's Decisions say why.

## Pitfalls
- These dungeons are from before the fixes, so most should fail. This measures the judges, not the dungeons: no fault is filed from it.

## Result
