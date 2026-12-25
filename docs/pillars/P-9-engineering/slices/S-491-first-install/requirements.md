# Requirements — S-491 First install (roadmap step 491)

> **STATUS: roadmap step 491, opened 2026-12-25.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

G-5 asks for a library other projects can use, and today it can't be installed: there is no `pyproject.toml`, so the only way to use the generator is to run it from its own checkout. Nothing would notice a data folder that a build needs and an install leaves out.

A trial on 2026-12-24 showed it is a small step. With a 20-line `pyproject.toml` and no change to the code, `pip install` made a 41 MB package; the installed copy, run from another folder with no EverQuest install, built a walkable dungeon, a wilderness and a city and wrote each as glTF, the dungeon in 4 s. The 45 places that look up a data file from the repository's root still find it, because `rules/`, `styles/` and `assets/` are installed beside the code.

This is the first piece of [the re-architecture's phase 7](../../../../REARCHITECTURE.md#phase-7-installable-versioned-and-out-of-the-server), which needs only phases 3 and 4. The owner left the choice of work to the lead on 2026-12-24, and that opens this piece alone: it can be proved by one command and then kept true on every push. The rest of the phase waits for the owner's word.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-491-req-1"></a>S-491-Req-1 | `pip install` of a checkout into a clean environment gives an `eq-s3d` command that, run from another folder with no EverQuest install, builds a dungeon that passes the walk gate and writes it as glTF | [P-9-Req-10](../../PLAN.md#p-9-req-10) |
| <a id="s-491-req-2"></a>S-491-Req-2 | The installed copy and the checkout build the same zone from the same seed | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-491-req-3"></a>S-491-Req-3 | GitHub proves both on every push that changes code or data | [P-9-Req-10](../../PLAN.md#p-9-req-10) |
| <a id="s-491-req-4"></a>S-491-Req-4 | The README says how to install it, and names a Python version that works | [P-9-Req-10](../../PLAN.md#p-9-req-10) |
| <a id="s-491-req-5"></a>S-491-Req-5 | The page, the command's help and the README say that every zone type but a dungeon is early | [P-9-Req-10](../../PLAN.md#p-9-req-10) |

## Not in this step

- One package name (phase 8). Until then the installed modules have plain names (`core`, `ai`, `scene`, `main`), so it goes in an environment of its own, and the README says so.
- The rest of phase 7: the resource helper, the spec's version number, the server split.
- The server and the web page: the checkout still serves them.
- Putting it on PyPI, a licence file, a version policy: the owner's to decide.

## Held files

None.
