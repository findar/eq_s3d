"""
scripts/task_status.py
----------------------
Read the slices' task indexes (``docs/pillars/<P-n>-<name>/slices/<slice>/tasks.md``)
and report what can be worked on now, so an agent or the lead doesn't have to
read every task file.

A slice is in *card format* when its top-level tasks carry metadata bullets::

    - [ ] 2. Build a wilderness zone end to end
      - Card: [cards/02-build-end-to-end.md](cards/02-build-end-to-end.md)
      - Type: agent · Size: M · Depends: 1
      - Owns: generators/backends.py, main.py

Checkbox state is the only status: ``[ ]`` open, ``[-]`` in progress, ``[x]``
done, ``[~]`` dropped (later work replaced it, or the owner no longer wants it; its
card's Result says which). A task is *ready* when it is open and every ``Depends``
task is done or dropped.
Ready agent tasks can run now; ready agent tasks whose ``Owns`` don't overlap
can run in parallel worktrees. Ready human tasks are listed apart, as waiting
on the user (``AGENTS.md``, "Validation never blocks other work"). Slices in
the older free-form format are summarised as open/done counts only.

A slice is named by its folder (``S-35-outdoor-area``), the folder without its
``S-<step>-`` part (``outdoor-area``), or its spec name from before the move to
``docs/pillars/`` (``zone-generator-outdoor-area``), which its commit trailers use.

``--note`` builds a branch's integration note from git rather than prose: it
finds commits carrying the trailer ``Task: <slice>/<n>`` (any of the slice's
names) and prints them with the Done-table row skeleton.

``--check`` checks the docs agree (``AGENTS.md``, "Closing a slice"):

- every slice is linked from its own pillar's ``PLAN.md`` and from ``ROADMAP.md``;
- every slice ``archive.md`` with "Follow-ups" is linked from an ``OPEN.md``
  (the root roll-up or a pillar's), so its follow-ups were rolled up;
- every open-item ID (``P-<n>-<k>``) a follow-up names exists in the root ``OPEN.md``.

Usage::

    python scripts/task_status.py                         # slices with open tasks
    python scripts/task_status.py --all                   # every slice
    python scripts/task_status.py outdoor-area            # one slice
    python scripts/task_status.py outdoor-area --note 2-11
    python scripts/task_status.py --check
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

_TASK = re.compile(r"^- \[([ x~\-])\]\*? (\d+)\. (.+?)\s*$")
_META = re.compile(r"^\s+- (Card|Type|Owns|Depends|Size|Where|Reqs)\b")
_ANY_BOX = re.compile(r"^\s*- \[([ x~\-])\]")
_STATE = {" ": "open", "-": "doing", "x": "done", "~": "dropped"}
SETTLED = ("done", "dropped")
_SLICE_DIR = re.compile(r"^S-(?:(M\d+|\d+[a-z]?)-)?(.+)$")
_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?")
_OPEN_ID = re.compile(r"\bP-\d-\d+\b")
# Spec names from before the move that don't follow zone-generator-<name>.
_LEGACY = {"S-1b-true-layout-artifacts": "zone-generator-m2-true-layout-artifacts"}


@dataclass
class Task:
    num: int
    title: str
    state: str
    meta: dict = field(default_factory=dict)

    @property
    def kind(self) -> str:
        return self.meta.get("Type", "agent")

    @property
    def depends(self) -> list[int]:
        raw = self.meta.get("Depends", "")
        return [int(n) for n in re.findall(r"\d+", raw)]

    @property
    def owns(self) -> list[str]:
        raw = self.meta.get("Owns", "")
        return [p.strip().rstrip("/") for p in raw.split(",") if p.strip()]


@dataclass
class Slice:
    path: Path          # the slice folder
    pillar: Path        # the pillar folder

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def aliases(self) -> list[str]:
        names = [self.name]
        m = _SLICE_DIR.match(self.name)
        if m:
            step, short = m.groups()
            names.append(short)
            if step and step.startswith("M"):
                names.append(f"zone-generator-{step.lower()}-{short}")
            names.append(f"zone-generator-{short}")
        if self.name in _LEGACY:
            names.append(_LEGACY[self.name])
        return list(dict.fromkeys(names))


def slices(root: Path = ROOT) -> list[Slice]:
    """Every slice folder under ``docs/pillars/*/slices/``."""
    out = []
    for d in sorted((root / "docs" / "pillars").glob("*/slices/*")):
        if d.is_dir():
            out.append(Slice(d, d.parent.parent))
    return out


def find(name: str, root: Path = ROOT) -> Slice | None:
    for s in slices(root):
        if name in s.aliases:
            return s
    return None


def parse(path: Path) -> tuple[list[Task], bool]:
    """Top-level tasks of a ``tasks.md`` and whether it is in card format."""
    tasks: list[Task] = []
    card_format = False
    for line in path.read_text(encoding="utf-8").splitlines():
        m = _TASK.match(line)
        if m:
            tasks.append(Task(int(m.group(2)), m.group(3), _STATE[m.group(1)]))
            continue
        if tasks and _META.match(line):
            card_format = True
            body = line.strip()[2:]
            for part in body.split(" · "):
                key, _, value = part.partition(":")
                tasks[-1].meta[key.strip()] = value.strip()
    return tasks, card_format


def _overlaps(a: list[str], b: list[str]) -> bool:
    return any(x == y or x.startswith(y + "/") or y.startswith(x + "/")
               for x in a for y in b)


def parallel_groups(ready: list[Task]) -> list[list[Task]]:
    """Greedy grouping of ready agent tasks into sets with disjoint ``Owns``."""
    groups: list[list[Task]] = []
    for t in ready:
        for g in groups:
            if not any(_overlaps(t.owns, o.owns) for o in g):
                g.append(t)
                break
        else:
            groups.append([t])
    return groups


def has_open(s: Slice) -> bool:
    path = s.path / "tasks.md"
    if not path.exists():
        return False
    return any(m.group(1) not in "x~" for line in path.read_text(encoding="utf-8").splitlines()
               if (m := _ANY_BOX.match(line)))


def report(s: Slice) -> list[tuple[str, Task]]:
    """Print one slice; return its ready human tasks as (slice, task)."""
    path = s.path / "tasks.md"
    label = f"{s.name} ({s.pillar.name})"
    if not path.exists():
        print(f"{label}: no tasks.md")
        return []
    tasks, card_format = parse(path)
    if not card_format:
        boxes = [m.group(1) for line in path.read_text(encoding="utf-8").splitlines()
                 if (m := _ANY_BOX.match(line))]
        print(f"{label}: legacy format — {boxes.count('x')} done, "
              f"{boxes.count(' ') + boxes.count('-')} open (all checkboxes)")
        return []

    done = {t.num for t in tasks if t.state in SETTLED}
    print(f"{label}: {len(done)}/{len(tasks)} done")
    ready_agent: list[Task] = []
    waiting_user: list[tuple[str, Task]] = []
    for t in tasks:
        waiting = [d for d in t.depends if d not in done]
        if t.state == "done":
            note = ""
        elif t.state == "dropped":
            note = "dropped"
        elif t.state == "doing":
            note = "in progress"
        elif waiting:
            note = "blocked on " + ", ".join(map(str, waiting))
        elif t.kind == "human":
            note = "waiting on the user"
            waiting_user.append((s.name, t))
        else:
            note = "READY"
            ready_agent.append(t)
        mark = {"done": "x", "doing": "-", "open": " ", "dropped": "~"}[t.state]
        print(f"  [{mark}] {t.num:>2}. {t.title}  ({t.kind}){'  — ' + note if note else ''}")

    if ready_agent:
        print("  Agent tasks that can run now: " + ", ".join(str(t.num) for t in ready_agent))
    if len(ready_agent) > 1:
        print("  Can run in parallel (disjoint Owns):")
        for g in parallel_groups(ready_agent):
            print("    - " + " + ".join(str(t.num) for t in g))
    return waiting_user


def _task_range(text: str) -> list[int]:
    nums: list[int] = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        nums.extend(range(int(lo), int(hi or lo) + 1))
    return nums


def note(s: Slice, nums: list[int], root: Path = ROOT) -> None:
    """Integration note for ``nums`` from commits trailed ``Task: <slice>/<n>``."""
    tasks = {t.num: t for t in parse(s.path / "tasks.md")[0]}
    names = "|".join(re.escape(a) for a in s.aliases)
    all_hashes: list[str] = []
    for n in nums:
        out = subprocess.run(
            ["git", "log", "-E", f"--grep=^Task: ({names})/{n}$", "--format=%h %s"],
            cwd=root, capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout.strip().splitlines()
        title = tasks[n].title if n in tasks else "?"
        print(f"Task {n}. {title} — {len(out)} commit(s)")
        for line in out:
            print(f"    {line}")
        all_hashes += [line.split()[0] for line in out]

    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root,
                          capture_output=True, text=True, check=True).stdout.strip()
    print()
    print("Done-table row (fill in the summary):")
    print(f"| {s.name} tasks {','.join(map(str, nums))} | <summary> | "
          f"{len(all_hashes)} commits, head `{head}` |")


# --- --check -----------------------------------------------------------------

def _link_targets(md: Path) -> set[Path]:
    """Resolved targets of the relative links in ``md``."""
    out: set[Path] = set()
    if not md.exists():
        return out
    for m in _LINK.finditer(md.read_text(encoding="utf-8")):
        target = unquote(m.group(1).split("#", 1)[0])
        if target and not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            out.add((md.parent / target).resolve())
    return out


def _links_into(targets: set[Path], folder: Path) -> bool:
    folder = folder.resolve()
    return any(t == folder or folder in t.parents for t in targets)


def follow_ups(archive: Path) -> list[str]:
    """The list items under an ``archive.md``'s "Follow-ups" heading."""
    items: list[str] = []
    inside = False
    for line in archive.read_text(encoding="utf-8").splitlines():
        if re.match(r"^#{2,3}\s", line):
            inside = bool(re.match(r"^#{2,3}\s+Follow-ups\b", line, re.I))
            continue
        if inside and re.match(r"^\s*(?:[-*]|\d+\.)\s+\S", line):
            items.append(line.strip())
        elif inside and items and line.startswith("  ") and line.strip():
            items[-1] += " " + line.strip()
    return items


def check(root: Path = ROOT) -> list[str]:
    """Problems found; empty when the docs agree."""
    problems: list[str] = []
    roadmap = _link_targets(root / "ROADMAP.md")
    open_files = [root / "OPEN.md", *sorted((root / "docs" / "pillars").glob("*/OPEN.md"))]
    open_links: set[Path] = set()
    for f in open_files:
        open_links |= _link_targets(f)
    root_open = (root / "OPEN.md").read_text(encoding="utf-8") if (root / "OPEN.md").exists() else ""
    known_ids = set(re.findall(r'id="(p-\d-\d+)"', "".join(
        f.read_text(encoding="utf-8") for f in open_files[1:]))) | {
        i.lower() for i in _OPEN_ID.findall(root_open)}

    for s in slices(root):
        rel = s.path.relative_to(root).as_posix()
        if not _links_into(_link_targets(s.pillar / "PLAN.md"), s.path):
            problems.append(f"{rel}: not linked from {s.pillar.name}/PLAN.md")
        if not _links_into(roadmap, s.path):
            problems.append(f"{rel}: not linked from ROADMAP.md")
        archive = s.path / "archive.md"
        if not archive.exists():
            continue
        items = follow_ups(archive)
        if items and archive.resolve() not in open_links:
            problems.append(f"{rel}/archive.md: {len(items)} follow-up(s), but no OPEN.md "
                            "links to this archive")
        for item in items:
            for oid in _OPEN_ID.findall(item):
                if oid.lower() not in known_ids:
                    problems.append(f"{rel}/archive.md: follow-up names {oid}, "
                                    "which is in no OPEN.md")
    return problems


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("specs", nargs="*", help="slice names (default: slices with open tasks)")
    ap.add_argument("--all", action="store_true", help="report every slice")
    ap.add_argument("--note", metavar="RANGE",
                    help="print an integration note for tasks, e.g. 2-11 or 2,5")
    ap.add_argument("--check", action="store_true",
                    help="check slices are linked and follow-ups rolled up into OPEN.md")
    args = ap.parse_args(argv)

    if args.check:
        problems = check()
        for p in problems:
            print(p)
        print(f"task_status --check: {len(slices())} slices, {len(problems)} problem(s)")
        return 1 if problems else 0

    if args.specs:
        chosen = []
        for name in args.specs:
            s = find(name)
            if s is None:
                ap.error(f"no slice named {name!r}")
            chosen.append(s)
    else:
        chosen = [s for s in slices() if args.all or has_open(s)]
    if args.note:
        if len(chosen) != 1 or not args.specs:
            ap.error("--note needs exactly one slice")
        note(chosen[0], _task_range(args.note))
        return 0

    waiting: list[tuple[str, Task]] = []
    for s in chosen:
        waiting += report(s)
    if not args.specs and not args.all:
        closed = len(slices()) - len(chosen)
        print(f"({closed} slices with every task ticked not shown; --all shows them)")
    if waiting:
        print()
        print("Waiting on the user (validations; other work goes on meanwhile):")
        for name, t in waiting:
            print(f"  - {name} task {t.num}. {t.title}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
