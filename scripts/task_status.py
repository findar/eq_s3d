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
card's Result says which).

An entry's bullets may also say:

- ``Depends: 1, 3``: tasks of this slice;
- ``Depends: S-488/4``: task 4 of step 488's slice is done or dropped;
- ``Depends: step 421``: every task of step 421's slice is done or dropped;
  (the three forms mix, separated by commas; ``—`` is none)
- ``Waits: <words>`` (or ``Waits on:``): it waits on something no tracker knows;
- ``Held: allowed <words>``: the lead lets this task into a held file;
- ``Where: MAIN checkout``: it is the lead's.

Each open agent task has one state, the first that applies: ``in progress``;
``blocked on <what>`` (a ``Depends`` not met); ``waits: <words>``; ``held: <path>``
(its ``Owns`` overlaps the held list of ``AGENTS.md``, "The re-architecture");
``for the lead``; else ``READY``: a worker with the card can start now.
READY tasks whose ``Owns`` don't overlap can run in parallel worktrees. Human
tasks that are neither blocked nor waiting are listed apart, as waiting on the
user (``AGENTS.md``, "Validation never blocks other work"). Slices in the older
free-form format are summarised as open/done counts only.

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
- every open-item ID (``P-<n>-<k>``) a follow-up names exists in the root ``OPEN.md``;
- in a slice with an open task, every ``Depends`` is one of the three forms and names
  a task, slice or step that exists;
- every item row of an ``OPEN.md`` that is "in flight" names a step with an open task;
- every bullet of ``ROADMAP.md``'s "In flight" links a slice with an open task.

``--ready`` lists every READY task, the most important first: by the priority in its
slice's ``Serves:`` line, then by step.

Usage::

    python scripts/task_status.py                         # slices with open tasks
    python scripts/task_status.py --all                   # every slice
    python scripts/task_status.py outdoor-area            # one slice
    python scripts/task_status.py outdoor-area --note 2-11
    python scripts/task_status.py --ready
    python scripts/task_status.py --check
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

_TASK = re.compile(r"^- \[([ x~\-])\]\*? (\d+)\. (.+?)\s*$")
_META = re.compile(r"^\s+- (Card|Type|Owns|Depends|Size|Where|Reqs|Waits|Held)\b")
_ANY_BOX = re.compile(r"^\s*- \[([ x~\-])\]")
_STATE = {" ": "open", "-": "doing", "x": "done", "~": "dropped"}
SETTLED = ("done", "dropped")
_SLICE_DIR = re.compile(r"^S-(?:(M\d+|\d+[a-z]?)-)?(.+)$")
_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?")
_OPEN_ID = re.compile(r"\bP-\d-\d+\b")
_STEP = r"(?:M\d+|\d+[a-z]?)"
_TASK_REF = re.compile(rf"^S-({_STEP})/(\d+)$")
_STEP_REF = re.compile(rf"^step ({_STEP})$")
_SERVES = re.compile(r"^>?\s*Serves:.*?Priority (\d+)", re.M)
_HELD = re.compile(r"Held now((?:`[^`]*`|\.(?!\s)|[^`.])*)")
# Steps a status cell names: "S-397" (also inside a link's path), "steps 397, 401 and 402".
_NAMED_STEP = re.compile(rf"\bS-({_STEP})\b")
_NAMED_STEPS = re.compile(rf"\bsteps?\s+\[?({_STEP}(?:(?:,\s*|\s+and\s+|\s+to\s+){_STEP})*)", re.I)
# Spec names from before the move that don't follow zone-generator-<name>.
_LEGACY = {"S-1b-true-layout-artifacts": "zone-generator-m2-true-layout-artifacts"}


@dataclass
class Task:
    num: int
    title: str
    state: str
    meta: dict = field(default_factory=dict)
    met: set = field(default_factory=set)   # other slices' Depends parts that are met
    line: int = 0                           # of the Depends bullet, else of the task

    @property
    def kind(self) -> str:
        return self.meta.get("Type", "agent")

    @property
    def depends_parts(self) -> list[int | str]:
        """``Depends`` as written: task numbers as ints, anything else as its words."""
        parts = (p.strip() for p in self.meta.get("Depends", "").split(","))
        return [int(p) if p.isdigit() else p for p in parts if p not in ("", "—", "-")]

    @property
    def depends(self) -> list[int | str]:
        """This slice's task numbers, and what else it needs that isn't met yet."""
        return [d for d in self.depends_parts if d not in self.met]

    @property
    def owns(self) -> list[str]:
        """The paths in ``Owns``, without backticks, bracketed notes or plain words."""
        raw = self.meta.get("Owns", "")
        while (shorter := re.sub(r"\([^()]*\)", " ", raw)) != raw:
            raw = shorter
        words = (w.rstrip(".:") for w in re.split(r"[\s,;`]+", raw))
        return [w.rstrip("/") for w in words if "/" in w or re.search(r"\w\.\w", w)]

    @property
    def waits(self) -> str:
        return self.meta.get("Waits") or self.meta.get("Waits on") or ""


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


def _step_of(s: Slice) -> str | None:
    """The ``<step>`` of a slice folder ``S-<step>-<name>``, if it has one."""
    m = _SLICE_DIR.match(s.name)
    return m.group(1) if m else None


def _boxes(lines: list[str]) -> list[str]:
    """The mark of every checkbox, at any depth."""
    return [m.group(1) for line in lines if (m := _ANY_BOX.match(line))]


class Tree:
    """One reading of a repo's docs: each ``tasks.md`` is read once."""

    def __init__(self, root: Path = ROOT):
        self.root = root
        self._lines: dict[Path, list[str]] = {}

    def lines(self, path: Path) -> list[str]:
        """A file's lines; none when it doesn't exist."""
        if path not in self._lines:
            self._lines[path] = (path.read_text(encoding="utf-8").splitlines()
                                 if path.exists() else [])
        return self._lines[path]

    @cached_property
    def slices(self) -> list[Slice]:
        """Every slice folder."""
        return slices(self.root)

    @cached_property
    def by_step(self) -> dict[str, list[Slice]]:
        """The slices of each step."""
        out: dict[str, list[Slice]] = {}
        for s in self.slices:
            if step := _step_of(s):
                out.setdefault(step, []).append(s)
        return out

    @cached_property
    def held(self) -> list[str]:
        """The backticked paths of ``AGENTS.md``'s "Held now ..." sentence."""
        m = _HELD.search("\n".join(self.lines(self.root / "AGENTS.md")))
        return [p.rstrip("/") for p in re.findall(r"`([^`]+)`", m.group(1))] if m else []

    def has_open(self, s: Slice) -> bool:
        """Whether any box of the slice is neither ticked nor dropped."""
        return any(b not in "x~" for b in _boxes(self.lines(s.path / "tasks.md")))

    def step_is_open(self, step: str) -> bool:
        """False too for a step with no slice."""
        return any(self.has_open(s) for s in self.by_step.get(step, []))

    def named(self, part: str) -> list[bool] | None:
        """Whether each task a ``Depends`` part names is settled; None when it names none."""
        if m := _TASK_REF.match(part):
            found = [box.group(1) for s in self.by_step.get(m.group(1), [])
                     for line in self.lines(s.path / "tasks.md")
                     if (box := _TASK.match(line)) and box.group(2) == m.group(2)]
        elif m := _STEP_REF.match(part):
            found = [b for s in self.by_step.get(m.group(1), [])
                     for b in _boxes(self.lines(s.path / "tasks.md"))]
        else:
            return None
        return [b in "x~" for b in found] or None


def parse(path: Path, tree: Tree | None = None) -> tuple[list[Task], bool]:
    """Top-level tasks of a ``tasks.md`` and whether it is in card format."""
    tasks: list[Task] = []
    card_format = False
    lines = tree.lines(path) if tree else path.read_text(encoding="utf-8").splitlines()
    for number, line in enumerate(lines, 1):
        m = _TASK.match(line)
        if m:
            tasks.append(Task(int(m.group(2)), m.group(3), _STATE[m.group(1)], line=number))
            continue
        if tasks and _META.match(line):
            card_format = True
            body = line.strip()[2:]
            for part in body.split(" · "):
                key, _, value = part.partition(":")
                tasks[-1].meta[key.strip()] = value.strip()
                if key.strip() == "Depends":
                    tasks[-1].line = number
    for t in tasks:
        for d in t.depends_parts:
            if isinstance(d, str):
                # <root>/docs/pillars/<pillar>/slices/<slice>/tasks.md
                tree = tree or Tree(path.resolve().parents[5])
                states = tree.named(d)
                if states and all(states):
                    t.met.add(d)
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
    """:meth:`Tree.has_open` for a single question."""
    return Tree().has_open(s)


def state(t: Task, done: set[int], held: list[str]) -> str:
    """What an unsettled task is doing or waits for; ``READY`` if a worker can start it."""
    if t.state == "doing":
        return "in progress"
    if unmet := [d for d in t.depends if d not in done]:
        return "blocked on " + ", ".join(map(str, unmet))
    if t.waits:
        return f"waits: {t.waits}"
    if t.kind == "human":
        return "waiting on the user"
    if not t.meta.get("Held", "").startswith("allowed"):
        for path in t.owns:
            if _overlaps([path], held):
                return f"held: {path}"
    if t.meta.get("Where", "").startswith("MAIN checkout"):
        return "for the lead"
    return "READY"


def _settled(tasks: list[Task]) -> set[int]:
    """The numbers of the tasks that are done or dropped."""
    return {t.num for t in tasks if t.state in SETTLED}


def report(s: Slice, tree: Tree | None = None) -> list[tuple[str, Task]]:
    """Print one slice; return its ready human tasks as (slice, task)."""
    tree = tree or Tree(s.path.parents[4])   # <root>/docs/pillars/<pillar>/slices/<slice>
    path = s.path / "tasks.md"
    label = f"{s.name} ({s.pillar.name})"
    if not path.exists():
        print(f"{label}: no tasks.md")
        return []
    tasks, card_format = parse(path, tree)
    if not card_format:
        boxes = _boxes(tree.lines(path))
        print(f"{label}: legacy format — {boxes.count('x')} done, "
              f"{boxes.count(' ') + boxes.count('-')} open (all checkboxes)")
        return []

    done = _settled(tasks)
    print(f"{label}: {len(done)}/{len(tasks)} done")
    ready_agent: list[Task] = []
    waiting_user: list[tuple[str, Task]] = []
    for t in tasks:
        if t.state in SETTLED:
            note = "dropped" if t.state == "dropped" else ""
        else:
            note = state(t, done, tree.held)
        if note == "READY":
            ready_agent.append(t)
        elif note == "waiting on the user":
            waiting_user.append((s.name, t))
        mark = {"done": "x", "doing": "-", "open": " ", "dropped": "~"}[t.state]
        print(f"  [{mark}] {t.num:>2}. {t.title}  ({t.kind}){'  — ' + note if note else ''}")

    if ready_agent:
        print("  Agent tasks that can run now: " + ", ".join(str(t.num) for t in ready_agent))
    if len(ready_agent) > 1:
        print("  Can run in parallel (disjoint Owns):")
        for g in parallel_groups(ready_agent):
            print("    - " + " + ".join(str(t.num) for t in g))
    return waiting_user


# --- --ready -----------------------------------------------------------------

def priority(s: Slice, tree: Tree) -> int | None:
    """The ``n`` of the slice's ``Serves: Priority <n>`` line, if it has one."""
    m = _SERVES.search("\n".join(tree.lines(s.path / "requirements.md")))
    return int(m.group(1)) if m else None


def _step_order(s: Slice) -> tuple:
    """Milestones first, then steps by number and letter, then slices without one."""
    m = re.match(r"^(M?)(\d+)([a-z]?)$", _step_of(s) or "")
    return (0 if m[1] else 1, int(m[2]), m[3]) if m else (2, 0, s.name)


def ready_lines(tree: Tree) -> list[str]:
    """One line for each READY task over every slice, the most important first."""
    found: list[tuple[tuple, str, Task]] = []
    for s in tree.slices:
        if not tree.has_open(s):
            continue
        tasks, card_format = parse(s.path / "tasks.md", tree)
        if not card_format:
            continue
        done = _settled(tasks)
        ready = [t for t in tasks if t.kind != "human" and t.state not in SETTLED
                 and state(t, done, tree.held) == "READY"]
        if ready:
            n = priority(s, tree)
            key = (n is None, n or 0, _step_order(s))
            found += [(key + (t.num,), s.name, t) for t in ready]
    found.sort(key=lambda f: f[0])

    out = []
    for key, name, t in found:
        others = [f"{n}/{o.num}" for _, n, o in found
                  if o is not t and _overlaps(t.owns, o.owns)]
        label = "no priority" if key[0] else f"Priority {key[1]}"
        line = f"{label}  {name} task {t.num}. {t.title}  (size {t.meta.get('Size', '?')})"
        out.append(line + (f"  — overlaps {', '.join(others)}" if others else ""))
    return out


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
    """The targets of ``md``'s relative links, and every folder above each.

    Worked out from the text alone: asking the disk (``resolve``) for each link took
    half a minute over the real docs."""
    out: set[Path] = set()
    if not md.exists():
        return out
    for m in _LINK.finditer(md.read_text(encoding="utf-8")):
        target = unquote(m.group(1).split("#", 1)[0])
        if target and not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            path = Path(os.path.normpath(md.parent / target))
            out.add(path)
            out.update(path.parents)
    return out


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


def depends_problems(tree: Tree) -> list[str]:
    """``Depends`` parts that name nothing, in slices with an open task."""
    problems: list[str] = []
    for s in tree.slices:
        if not tree.has_open(s):
            continue
        tasks, _ = parse(s.path / "tasks.md", tree)
        nums = {t.num for t in tasks}
        rel = (s.path / "tasks.md").relative_to(tree.root).as_posix()
        for t in tasks:
            for d in t.depends_parts:
                if isinstance(d, int):
                    why = "" if d in nums else "names no task of this slice"
                elif not (_TASK_REF.match(d) or _STEP_REF.match(d)):
                    why = "is not a task number, S-<step>/<n> or step <step>"
                else:
                    why = "" if tree.named(d) else "names no task in any tasks.md"
                if why:
                    problems.append(f"{rel}:{t.line}: task {t.num}: Depends '{d}' {why}")
    return problems


def _cells(line: str) -> list[str]:
    """A table row's cells; an escaped pipe doesn't split."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def item_problems(tree: Tree) -> list[str]:
    """Item rows that are "in flight" although no step they name has an open task."""
    problems: list[str] = []
    pillars = sorted((tree.root / "docs" / "pillars").glob("*/OPEN.md"))
    for f in [tree.root / "OPEN.md", *pillars]:
        rel = f.relative_to(tree.root).as_posix()
        column = None               # of "Status", in the table being read
        for number, line in enumerate(tree.lines(f), 1):
            if not line.startswith("|"):
                column = None
                continue
            cells = _cells(line)
            if "Status" in cells:
                column = cells.index("Status")
                continue
            if column is None or column >= len(cells):
                continue
            status, item = cells[column], _OPEN_ID.search(cells[0])
            if not item or not status.lower().startswith("in flight"):
                continue
            steps = _NAMED_STEP.findall(status)
            for names in _NAMED_STEPS.findall(status):
                steps += re.findall(_STEP, names)
            steps = list(dict.fromkeys(steps))
            if any(tree.step_is_open(step) for step in steps):
                continue
            plural = "s" if len(steps) > 1 else ""
            why = (f"no open task in step{plural} {', '.join(steps)}" if steps
                   else "it names no step")
            problems.append(f"{rel}:{number}: {item[0]} is in flight, but {why}")
    return problems


def _in_flight_bullets(lines: list[str]) -> list[tuple[int, str]]:
    """(line number, text) of each bullet under "## In flight", continuations joined."""
    bullets: list[tuple[int, str]] = []
    inside = False
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            inside = line[3:].strip().lower() == "in flight"
        elif inside and line.startswith("- "):
            bullets.append((number, line[2:]))
        elif inside and bullets and line.startswith(" "):
            bullets[-1] = (bullets[-1][0], bullets[-1][1] + " " + line.strip())
    return bullets


def roadmap_problems(tree: Tree) -> list[str]:
    """Bullets of ROADMAP.md's "In flight" that link no slice with an open task."""
    problems: list[str] = []
    by_name = {s.name: s for s in tree.slices}
    for number, text in _in_flight_bullets(tree.lines(tree.root / "ROADMAP.md")):
        linked = [m[1] for link in _LINK.findall(text)
                  if (m := re.search(r"slices/([^/#]+)", link))]
        if any(n in by_name and tree.has_open(by_name[n]) for n in linked):
            continue
        lead = re.match(r"\*\*(.+?)\*\*", text)
        name = lead[1] if lead else text[:60]
        problems.append(f"ROADMAP.md:{number}: \"{name}\" is in flight, "
                        "but links no slice with an open task")
    return problems


def check(root: Path = ROOT) -> list[str]:
    """Problems found; empty when the docs agree."""
    problems: list[str] = []
    root = root.resolve()
    roadmap = _link_targets(root / "ROADMAP.md")
    open_files = [root / "OPEN.md", *sorted((root / "docs" / "pillars").glob("*/OPEN.md"))]
    open_links: set[Path] = set()
    for f in open_files:
        open_links |= _link_targets(f)
    root_open = (root / "OPEN.md").read_text(encoding="utf-8") if (root / "OPEN.md").exists() else ""
    known_ids = set(re.findall(r'id="(p-\d-\d+)"', "".join(
        f.read_text(encoding="utf-8") for f in open_files[1:]))) | {
        i.lower() for i in _OPEN_ID.findall(root_open)}

    plans: dict[Path, set[Path]] = {}
    for s in slices(root):
        rel = s.path.relative_to(root).as_posix()
        if s.pillar not in plans:
            plans[s.pillar] = _link_targets(s.pillar / "PLAN.md")
        if s.path not in plans[s.pillar]:
            problems.append(f"{rel}: not linked from {s.pillar.name}/PLAN.md")
        if s.path not in roadmap:
            problems.append(f"{rel}: not linked from ROADMAP.md")
        archive = s.path / "archive.md"
        if not archive.exists():
            continue
        items = follow_ups(archive)
        if items and archive not in open_links:
            problems.append(f"{rel}/archive.md: {len(items)} follow-up(s), but no OPEN.md "
                            "links to this archive")
        for item in items:
            for oid in _OPEN_ID.findall(item):
                if oid.lower() not in known_ids:
                    problems.append(f"{rel}/archive.md: follow-up names {oid}, "
                                    "which is in no OPEN.md")
    tree = Tree(root)
    return problems + depends_problems(tree) + item_problems(tree) + roadmap_problems(tree)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("specs", nargs="*", help="slice names (default: slices with open tasks)")
    ap.add_argument("--all", action="store_true", help="report every slice")
    ap.add_argument("--note", metavar="RANGE",
                    help="print an integration note for tasks, e.g. 2-11 or 2,5")
    ap.add_argument("--ready", action="store_true",
                    help="list every READY task, the most important first")
    ap.add_argument("--check", action="store_true",
                    help="check the slices' and trackers' docs agree")
    args = ap.parse_args(argv)

    if args.check:
        problems = check()
        for p in problems:
            print(p)
        print(f"task_status --check: {len(slices())} slices, {len(problems)} problem(s)")
        return 1 if problems else 0

    tree = Tree()
    if args.ready:
        for line in ready_lines(tree):
            print(line)
        return 0

    if args.specs:
        chosen = []
        for name in args.specs:
            s = find(name)
            if s is None:
                ap.error(f"no slice named {name!r}")
            chosen.append(s)
    else:
        chosen = [s for s in tree.slices if args.all or tree.has_open(s)]
    if args.note:
        if len(chosen) != 1 or not args.specs:
            ap.error("--note needs exactly one slice")
        note(chosen[0], _task_range(args.note))
        return 0

    waiting: list[tuple[str, Task]] = []
    for s in chosen:
        waiting += report(s, tree)
    if not args.specs and not args.all:
        closed = len(tree.slices) - len(chosen)
        print(f"({closed} slices with every task ticked not shown; --all shows them)")
    if waiting:
        print()
        print("Waiting on the user (validations; other work goes on meanwhile):")
        for name, t in waiting:
            print(f"  - {name} task {t.num}. {t.title}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
