"""The work-flow scripts: task_status, open_summary, roadmap_slices and goal_check."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import goal_check  # noqa: E402
import open_summary  # noqa: E402
import roadmap_slices  # noqa: E402
import task_status  # noqa: E402


def test_status_classes():
    assert open_summary.status_class("open (waiting on the user)") == "Open"
    assert open_summary.status_class("parked (someday)") == "Someday"
    assert open_summary.status_class("parked (low value)") == "Parked"
    assert open_summary.status_class("in flight (S-12)") == "In flight"
    assert open_summary.status_class("moved to P-5-3") is None


def test_count_skips_fixed(tmp_path):
    f = tmp_path / "OPEN.md"
    f.write_text(
        "# P-1 Web — open items\n\n## Items\n\n| ID | Item | Source | Status | Checked |\n|---|---|---|---|---|\n"
        '| <a id="p-1-1"></a>P-1-1 | a | s | open | c |\n'
        '| <a id="p-1-2"></a>P-1-2 | b | s | parked (someday) | c |\n\n'
        "## Fixed (dropped from the list)\n\n| Item | Fixed by |\n|---|---|\n"
        '| <a id="p-1-3"></a>P-1-3: c | abc |\n', encoding="utf-8")
    counts = open_summary.count(f)
    assert counts["Open"] == 1 and counts["Someday"] == 1 and counts["Fixed"] == 1


@pytest.mark.slow
def test_repo_tables_are_current():
    assert open_summary.main(["--check"]) == 0
    assert roadmap_slices.main(["--check"]) == 0
    assert task_status.check() == []


def test_goal_buckets():
    assert goal_check.bucket("Priority 2; G-1, G-3") == "Priority 2"
    assert goal_check.bucket("G-1") == "none"
    assert goal_check.bucket(None) == "none"
    assert goal_check.serves("> STATUS: open.\n> Serves: Priority 0; G-3\n") == "Priority 0; G-3"
    assert goal_check.serves("A fix\n\nServes: Priority 1; G-1\n\nCo-Authored-By: x\n") == "Priority 1; G-1"


def test_step_order():
    keys = sorted(["10", "M1", "9a", "9", "S"], key=roadmap_slices._step_key)
    assert keys == ["M1", "9", "9a", "10", "S"]


# --- task_status: states, --ready and --check on a small tree of docs ----------

PILLAR = "docs/pillars/P-9-engineering"


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _entry(num: int, box: str = " ", depends: str = "—", owns: str = "`scripts/a.py`",
           kind: str = "agent", extra: str = "") -> str:
    return (f"- [{box}] {num}. Task {num}\n  - Card: c.md\n"
            f"  - Type: {kind} · Size: S · Depends: {depends}\n  - Owns: {owns}\n"
            + (f"  - {extra}\n" if extra else ""))


def _slice(root: Path, name: str, *entries: str, priority: int | None = None) -> None:
    folder = root / PILLAR / "slices" / name
    _write(folder / "tasks.md", "# Tasks\n\n" + "".join(entries))
    if priority is not None:
        _write(folder / "requirements.md", f"> Serves: Priority {priority}; G-1\n")


def _states(root: Path, name: str) -> dict[int, str]:
    tree = task_status.Tree(root)
    tasks, _ = task_status.parse(root / PILLAR / "slices" / name / "tasks.md", tree)
    done = {t.num for t in tasks if t.state in task_status.SETTLED}
    return {t.num: task_status.state(t, done, tree.held)
            for t in tasks if t.num not in done}


@pytest.fixture
def docs(tmp_path: Path) -> Path:
    _write(tmp_path / "AGENTS.md",
           "- **Held files.** Text. Held now, by phase 5 (note): `gen/geometry.py`,\n"
           "  `gen/mesh/` (with `gen/mesh/passage/`). If `gen/other.py` is needed, stop.\n")
    _slice(tmp_path, "S-1-done", _entry(1, "x"), _entry(2, "~"))
    _slice(tmp_path, "S-2-half", _entry(1, "x"), _entry(2))
    return tmp_path


def test_each_state(docs):
    _slice(docs, "S-3-states",
           _entry(1, "-"),
           _entry(2, depends="1", extra="Waits: the owner"),
           _entry(3, owns="`gen/mesh/rooms.py`", extra="Waits: a branch"),
           _entry(4, owns="`gen/mesh/rooms.py` (`add_room` only), `t.py`",
                  extra="Where: MAIN checkout"),
           _entry(5, owns="gen/geometry.py (new)", extra="Held: allowed by the lead"),
           _entry(6, owns="`gen/other.py`", extra="Where: MAIN checkout"),
           _entry(7, owns="its part of `gen/`; notes"),
           _entry(8),
           _entry(9, kind="human"),
           _entry(10, kind="human", extra="Waits on: a fix"))
    assert _states(docs, "S-3-states") == {
        1: "in progress", 2: "blocked on 1", 3: "waits: a branch",
        4: "held: gen/mesh/rooms.py", 5: "READY", 6: "for the lead", 7: "held: gen",
        8: "READY", 9: "waiting on the user", 10: "waits: a fix"}


def test_nothing_is_held_without_the_sentence(docs):
    _write(docs / "AGENTS.md", "No held files: `gen/geometry.py`.\n")
    assert task_status.Tree(docs).held == []


def test_each_depends_form(docs, capsys):
    _slice(docs, "S-4-deps",
           _entry(1, "x"),
           _entry(2, depends="1, S-1/2, step 1"),
           _entry(3, depends="1, S-2/2"),
           _entry(4, depends="step 2, 2"),
           _entry(5, depends="S-2/1"),
           _entry(6, depends="step 2 closed"))
    assert _states(docs, "S-4-deps") == {
        2: "READY", 3: "blocked on S-2/2", 4: "blocked on step 2, 2", 5: "READY",
        6: "blocked on step 2 closed"}
    slice_ = task_status.find("deps", docs)
    task_status.report(slice_)
    assert "Agent tasks that can run now: 2, 5" in capsys.readouterr().out
    # roadmap_slices reads the same: a met dependency on another slice doesn't hold it
    assert roadmap_slices.derive(slice_, docs) == "in flight"


@pytest.mark.parametrize("close, status", [("1, 2", "waiting on the user's look"),
                                           ("1, S-2/2", "in flight")])
def test_a_slice_waits_on_the_user_only_when_every_task_does(docs, close, status):
    """One that waits on another slice's work is still in flight, whatever look is open."""
    _slice(docs, "S-8-look", _entry(1, "x"), _entry(2, kind="human"), _entry(3, depends=close),
           _entry(4, depends="3"))
    assert roadmap_slices.derive(task_status.find("look", docs), docs) == status


def test_ready_is_ordered_by_priority_then_step(docs):
    _slice(docs, "S-10-late", _entry(1, owns="`scripts/b.py`"), priority=2)
    _slice(docs, "S-9-early", _entry(1, owns="`scripts/b.py`"), priority=2)
    _slice(docs, "S-30-first", _entry(1, owns="`scripts/c.py`"), priority=0)
    lines = task_status.ready_lines(task_status.Tree(docs))
    assert [line.split("  ")[:2] for line in lines] == [
        ["Priority 0", "S-30-first task 1. Task 1"],
        ["Priority 2", "S-9-early task 1. Task 1"],
        ["Priority 2", "S-10-late task 1. Task 1"],
        ["no priority", "S-2-half task 2. Task 2"]]
    assert lines[1].endswith("(size S)  — overlaps S-10-late/1")
    assert "overlaps" not in lines[0]


def test_check_depends_that_name_nothing(docs):
    _slice(docs, "S-5-bad", _entry(1, depends="7"), _entry(2, depends="S-2/9"),
           _entry(3, depends="step 99"), _entry(4, depends="step 1 closed"))
    _slice(docs, "S-6-closed", _entry(1, "x", depends="step 99"))
    found = task_status.depends_problems(task_status.Tree(docs))
    assert [p.split(": ", 2)[1:] for p in found] == [
        ["task 1", "Depends '7' names no task of this slice"],
        ["task 2", "Depends 'S-2/9' names no task in any tasks.md"],
        ["task 3", "Depends 'step 99' names no task in any tasks.md"],
        ["task 4", "Depends 'step 1 closed' is not a task number, S-<step>/<n> or step <step>"]]
    assert found[0].startswith(f"{PILLAR}/slices/S-5-bad/tasks.md:5: ")


def test_check_in_flight_items(docs):
    row = '| <a id="p-9-{0}"></a>P-9-{0} | x | s | {1} | c |\n'
    _write(docs / PILLAR / "OPEN.md",
           "| ID | Item | Source | Status | Checked |\n|---|---|---|---|---|\n"
           + row.format(1, "in flight") + row.format(2, "in flight (step 1)")
           + row.format(3, "in flight ([step 1](slices/S-1-done/tasks.md), "
                           "[2](slices/S-2-half/tasks.md))")
           + row.format(4, "in flight (steps 1 and 99)") + row.format(5, "in flight (S-2)")
           + row.format(6, "open"))
    _write(docs / "OPEN.md", "| ID | Item | Status | Source |\n|---|---|---|---|\n"
                             "| [P-9-7](x.md) | y | in flight (step 99) | z |\n")
    assert task_status.item_problems(task_status.Tree(docs)) == [
        "OPEN.md:3: P-9-7 is in flight, but no open task in step 99",
        f"{PILLAR}/OPEN.md:3: P-9-1 is in flight, but it names no step",
        f"{PILLAR}/OPEN.md:4: P-9-2 is in flight, but no open task in step 1",
        f"{PILLAR}/OPEN.md:6: P-9-4 is in flight, but no open task in steps 1, 99"]


def test_check_roadmap_in_flight(docs):
    done, half = (f"[{n}]({PILLAR}/slices/{n}/tasks.md)" for n in ("S-1-done", "S-2-half"))
    _write(docs / "ROADMAP.md",
           f"## In flight\n\n- **Step 1**: {done}.\n- **Both**: {done},\n  {half}.\n"
           f"- no link\n\n## Next\n\n- {done}\n")
    assert task_status.roadmap_problems(task_status.Tree(docs)) == [
        'ROADMAP.md:3: "Step 1" is in flight, but links no slice with an open task',
        'ROADMAP.md:6: "no link" is in flight, but links no slice with an open task']
    assert set(task_status.check(docs)) >= set(
        task_status.roadmap_problems(task_status.Tree(docs)))
