# 1 — Words choose the topology

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-58-Req-1](../requirements.md#s-58-req-1). Map words to the controls they mean ("maze", "labyrinth" looped;
"linear", "straight" linear; "branching"; a rule set's own name), with a control always winning over a word.
List the words in the commit.

## Done when
- [x] A test plans each word and gets its control; a prompt with none of them plans byte-identical to before (spec
      digests over the planner's own sample prompts).
- [x] Property tests on the planner pass (quick and `--hypothesis-profile thorough` for the planner files); the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 46's CLI flags and cave words: [step 46](../../S-46-cli-planner/tasks.md).

## Result
✔ 28ffe3d · 4850 passed, 11 skipped (full); quick 3541 passed; linear words have no set yet (follow-up)
