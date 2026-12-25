# Requirements — S-498 A blind look anyone can repeat (roadmap step 498)

> **STATUS: roadmap step 498, opened 2026-12-25.**
> Serves: Priority 3; G-1
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

[The first release](../../../../../GOALS.md#first-release) is done when all twelve themes pass a blind look: people who don't know the project judge pictures of dungeons nobody picked. [The first one](../../../../acceptance/RESULTS-2026-12-25-blind.md) was run with throwaway scripts in a scratch folder, and its judges' instructions live in no file of this repository. It has to be the same test every time, or a better score proves nothing.

The drawing part is useful on its own: it takes a still picture of a built zone from any point, with no browser. The steps that put five shapes or colours before the owner need the same.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-498-req-1"></a>S-498-Req-1 | One module draws a still of a built zone from a point a player can stand at | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-2"></a>S-498-Req-2 | One command builds twelve dungeons on seeds nobody picked, draws the set and shuffles it, with the answers in a file the judges never see | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-3"></a>S-498-Req-3 | Some pictures hold a planted fault, so every look also tests the judges | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-4"></a>S-498-Req-4 | The judges' instructions and the rule for a pass are one page, and one command turns their answers into the table | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-498-req-5"></a>S-498-Req-5 | One command counts the known kinds of fault in the same zones, so a fix can be seen to work, and seen to last | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- Judging by a program. The counts find kinds of fault we know; the judges find the ones we don't.
- Cities and wilderness.
