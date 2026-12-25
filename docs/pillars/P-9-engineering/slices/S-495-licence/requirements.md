# Requirements — S-495 One licence, and its notices (roadmap step 495)

> **STATUS: roadmap step 495, opened 2026-12-25.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

[The first release](../../../../../GOALS.md#first-release) is a package other people install, so it has to say on what terms. The README says "MIT" and nothing else: no licence text, no copyright line. The owner wants a licence that forbids commercial use.

Two agents gathered the facts on 2026-12-25 and a third tried to refute them:

- A licence that forbids commercial use is not "open source" by [its usual definition](https://opensource.org/osd). The closest fit written for software is [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0). The honest word for the project is then "source-available".
- Everything pushed up to the change is out under MIT and stays so. Each day before it adds to that.
- Two pieces of code follow the EQEmu server's step by step: `Placement.transform` with its helpers in [`core/terrain_dat.py`](../../../../../core/terrain_dat.py), and `_eqemu_heading` in [`tests/test_sqlexport.py`](../../../../../tests/test_sqlexport.py). That server is GPL, which allows no further restriction, and doesn't fit MIT either. No build uses them. The other readers of the game's formats share only the formats' facts.
- The site hands out our code and packs with no licence, README or credits, and the page's script keeps three.js's name but not its licence text.
- The CC0 art stays free for anyone, whatever our licence says.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-495-req-1"></a>S-495-Req-1 | No code in the repository follows a GPL program step by step | [P-9-Req-10](../../PLAN.md#p-9-req-10) |
| <a id="s-495-req-2"></a>S-495-Req-2 | One licence, the owner's choice, with its whole text; the README, the package and the credits all name it, and name what it doesn't cover | [P-9-Req-10](../../PLAN.md#p-9-req-10) |
| <a id="s-495-req-3"></a>S-495-Req-3 | Whoever gets the code from the site or the package gets the licence, the credits and the notices other people's work asks for | [P-9-Req-10](../../PLAN.md#p-9-req-10) |

## Not in this step

- Taking anything back: what was published as MIT stays MIT.
- A contributor agreement. No one else has contributed. If that changes, selling a commercial licence would need one.
- The game publisher's terms, which apply whatever licence is chosen.
