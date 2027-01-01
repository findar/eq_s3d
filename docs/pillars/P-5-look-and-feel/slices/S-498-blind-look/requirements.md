# Requirements — S-498 A blind look anyone can repeat (roadmap step 498)

> **STATUS: roadmap step 498, closed 2026-12-31.** Opened 2026-12-25.
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

[The first release](../../../../../GOALS.md#first-release) is done when all twelve themes pass a blind look: people who don't know the project judge pictures of dungeons nobody picked. [The first one](../../../../acceptance/RESULTS-2026-12-25-blind.md) was run with throwaway scripts in a scratch folder, and its judges' instructions live in no file of this repository. It has to be the same test every time, or a better score proves nothing.

**What a pass is.** The first look asked each judge for a verdict, and no theme passed. [A trial on the same day](../../../../acceptance/RESULTS-2026-12-25-control.md) put twelve real dungeons in with ours, unmarked, and had every picture judged twice. The real ones scored 4.1 of 5, not 5, and four of them got no "pass" from their first judge. One judge's score for a dungeon wobbles by 0.4, and two judges gave different verdicts for 9 dungeons of 24. So a verdict can't be the bar. The score of real dungeons in the same look can: ours pass when strangers score them as they score the real ones.

The drawing part is useful on its own: it takes a still picture of a built zone from any point, with no browser. The steps that put five shapes or colours before the owner need the same.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-498-req-1"></a>S-498-Req-1 | One module draws a still of a built zone from a point a player can stand at | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-2"></a>S-498-Req-2 | One command builds twelve dungeons on seeds nobody picked, draws the set and shuffles it, with the answers in a file the judges never see | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-3"></a>S-498-Req-3 | Some pictures hold a planted fault, so every look also tests the judges | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-4"></a>S-498-Req-4 | The judges' instructions and the rule for a pass are one page, and one command turns their answers into the table | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-6"></a>S-498-Req-6 | Real dungeons of the game's first years are judged in every look, unmarked among ours, and their score sets the bar; each of our themes has two judges, on different pictures | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-5"></a>S-498-Req-5 | One command counts the known kinds of fault in the same zones, so a fix can be seen to work, and seen to last | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- Judging by a program. The counts find kinds of fault we know; the judges find the ones we don't.
- Cities and wilderness.
- Dungeons with a race. A race is asked for, never drawn by a plain build, and [step 501](../S-501-painted-default/requirements.md) gives such a dungeon the same pictures as its theme.
- The client's pictures: they are read from the lead's own copy of the game, and none goes into the repository, a results page or anywhere else.
