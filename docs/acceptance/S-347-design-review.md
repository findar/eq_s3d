# Step 347: Design review

[Step 347](../pillars/P-9-engineering/slices/S-347-design-review/tasks.md) is part of
[P-9, Engineering](../pillars/P-9-engineering/PLAN.md), for
[S-347-Req-1](../pillars/P-9-engineering/slices/S-347-design-review/requirements.md#s-347-req-1) and
[S-347-Req-2](../pillars/P-9-engineering/slices/S-347-design-review/requirements.md#s-347-req-2). It comes from
your ask on 2026-12-07: "take a pass at reviewing the design and generation we currently have implemented and
decide if there are any improvements we could make or modularizations to ensure long term success". Waiting
on your choice ([task 3](../pillars/P-9-engineering/slices/S-347-design-review/cards/03-look.md)).

## What changed

Nothing in the generator changed. We measured the code and wrote down what we found in the
[review](../pillars/P-9-engineering/slices/S-347-design-review/design.md): which files are too big, which files
every step has to touch, where merges clash, and where the docs say something the code doesn't do. Then we
wrote ten ideas to fix it, best first. This page is where you pick which ideas become steps.

The short story: three files (the room layout, the mesh builder and the walk check) hold almost a quarter of
the code, and most steps need one of them, so steps wait in line for each other. Merges almost never clash in
code; they clash in two shared lists (this folder's index and the build fingerprints in one test).

## How to test

There is no zone to build. Open the
[review](../pillars/P-9-engineering/slices/S-347-design-review/design.md), read "Proposals, ranked", and answer
each check below. A "yes" opens a step for that idea; a "no" drops it; "later" keeps it on the open list.

## 347.1 Stop the clashes in shared lists

Two shared lists cause 62 of the 67 merges that clashed. A one-line git setting and one small file per build
fingerprint would let them merge by themselves. No zone changes.

- Open [proposal 1](../pillars/P-9-engineering/slices/S-347-design-review/design.md#1-stop-the-append-only-conflicts-s-1-step-no-risk-to-builds).

- [ ] **[SHOULD]** Make this a step?

## 347.2 Split the three big files

Cut the walk check, then the mesh builder, then the room layout into smaller files by topic, so two steps
can work on stairs and on Districts at the same time. Each cut moves code without changing it: every saved
build fingerprint must stay the same, which proves no zone changed.

- Open proposals [2](../pillars/P-9-engineering/slices/S-347-design-review/design.md#2-analyzertraversepy-into-a-package-m-2-steps-low-risk),
  [3](../pillars/P-9-engineering/slices/S-347-design-review/design.md#3-generatorsgeometrypy-into-a-package-ml-3-steps-lowmedium-risk) and
  [4](../pillars/P-9-engineering/slices/S-347-design-review/design.md#4-layoutgenerator-into-mixins-then-into-functions-l-4-steps-medium-risk).

- [ ] **[SHOULD]** Split the walk check (proposal 2)?
- [ ] **[SHOULD]** Split the mesh builder (proposal 3)?
- [ ] **[SHOULD]** Split the room layout (proposal 4)?

## 347.3 One list for every control

Adding one control (the hidden walls) meant editing 12 files. One list of controls would feed the planner,
the server, the command line and the page.

- Open [proposal 5](../pillars/P-9-engineering/slices/S-347-design-review/design.md#5-one-table-for-controls-m-3-steps-low-risk-to-builds).

- [ ] **[SHOULD]** Make this a step?

## 347.4 One place for each kind of thing

A new kind of placed model (like ladders) or room feature (like a dais) is spread over 5 to 9 files. A list
for each would keep a new kind in one file.

- Open [proposal 6](../pillars/P-9-engineering/slices/S-347-design-review/design.md#6-placed-layers-and-feature-kinds-behind-registries-m-23-steps-medium-risk).

- [ ] **[SHOULD]** Make this a step?

## 347.5 Tidy who imports whom, and name the build's stages

Proposal 7 stops the generator reaching back into the planner and the walk check reaching into the mesh
builder. Proposal 8 turns the build into a list of named stages; it is the biggest and riskiest idea, best
done last.

- Open proposals [7](../pillars/P-9-engineering/slices/S-347-design-review/design.md#7-untangle-the-layers-s-12-steps-low-risk)
  and [8](../pillars/P-9-engineering/slices/S-347-design-review/design.md#8-name-the-stages-in-the-build-l-3-steps-mediumhigh-risk).

- [ ] **[SHOULD]** Untangle the imports (proposal 7)?
- [ ] **[SHOULD]** Name the build's stages (proposal 8)?

## 347.6 Fix the docs, and cut test time

The docs say a few things the code no longer does (ladders "not built yet", zone lines "not built yet", old
file sizes). Proposal 10 lists what the quick tests spend their time on and what could be cut.

- Open proposals [9](../pillars/P-9-engineering/slices/S-347-design-review/design.md#9-docs-catch-up-s-1-step-in-the-close-or-a-docs-step)
  and [10](../pillars/P-9-engineering/slices/S-347-design-review/design.md#10-test-cost), and the table
  [Where the docs and the code disagree](../pillars/P-9-engineering/slices/S-347-design-review/design.md#where-the-docs-and-the-code-disagree).

- [ ] **[MUST]** Fix the docs in the close (proposal 9)?
- [ ] **[SHOULD]** Make the test cuts a step (proposal 10)?

## Known, not this step

- The order the review suggests (1, then 7 and 2, then 3, then 4; 5 and 6 beside them; 8 last) is a
  suggestion; you can pick any.

<details>
<summary>Reference</summary>

| Measure | Value |
|---|---|
| Code | 90,323 lines in 117 modules |
| Biggest files | `generators/layout.py` 7,917; `generators/geometry.py` 7,002; `analyzer/traverse.py` 5,925 |
| Steps that touched them | 76, 53 and 47 slices |
| Merges that clashed | 67 of 683: 52 on `docs/acceptance/README.md`, 10 on `tests/test_layout_engine.py`, 2 in code |
| Import cycle | 54 modules, counting imports inside functions |
| Measured by | `python scripts/design_metrics.py` at master `97848baf` |

</details>
