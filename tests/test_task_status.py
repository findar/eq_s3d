"""scripts/task_status.py: slices found under the pillars, ready human tasks
listed as waiting on the user, and ``--check`` flagging a slice no pillar
links and follow-ups no OPEN.md rolled up (project-docs task 5)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "task_status", Path(__file__).resolve().parent.parent / "scripts" / "task_status.py")
task_status = importlib.util.module_from_spec(_SPEC)
sys.modules["task_status"] = task_status   # dataclasses look the module up
_SPEC.loader.exec_module(task_status)

TASKS = """# Tasks

- [x] 1. Measure
  - Card: [cards/01.md](cards/01.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/a.py
- [ ] 2. HUMAN: look at it
  - Card: [cards/02.md](cards/02.md)
  - Type: human · Depends: 1
- [ ] 3. Build it
  - Card: [cards/03.md](cards/03.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: generators/b.py
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Two slices in P-7: S-40-linked (linked everywhere, follow-up rolled up)
    and S-41-orphan (linked nowhere, follow-up not rolled up)."""
    pillar = tmp_path / "docs" / "pillars" / "P-7-engaging"
    for name in ("S-40-linked", "S-41-orphan"):
        _write(pillar / "slices" / name / "tasks.md", TASKS)
        _write(pillar / "slices" / name / "archive.md",
               "# Archive\n\n## Decisions\n\n1. One.\n\n## Follow-ups\n\n"
               "- Something left over (P-7-1).\n- And a second thing that\n  wraps.\n")
    _write(pillar / "PLAN.md", "| [step 40](slices/S-40-linked/tasks.md) |\n")
    _write(pillar / "OPEN.md", '| <a id="p-7-1"></a>P-7-1 | x | '
           "[step 40 archive](slices/S-40-linked/archive.md) |\n")
    _write(tmp_path / "OPEN.md", "| [P-7-1](docs/pillars/P-7-engaging/OPEN.md#p-7-1) |\n")
    _write(tmp_path / "ROADMAP.md",
           "| 40 | [linked](docs/pillars/P-7-engaging/slices/S-40-linked/tasks.md) |\n")
    return tmp_path


def test_finds_slices_under_pillars_by_any_name(repo: Path) -> None:
    found = task_status.slices(repo)
    assert [s.name for s in found] == ["S-40-linked", "S-41-orphan"]
    assert found[0].pillar.name == "P-7-engaging"
    for name in ("S-40-linked", "linked", "zone-generator-linked"):
        assert task_status.find(name, repo).name == "S-40-linked"
    assert task_status.find("nope", repo) is None


def test_ready_human_task_is_waiting_on_the_user(repo: Path, capsys) -> None:
    waiting = task_status.report(task_status.find("linked", repo))
    out = capsys.readouterr().out
    assert [(n, t.num) for n, t in waiting] == [("S-40-linked", 2)]
    assert "waiting on the user" in out
    assert "Agent tasks that can run now: 3" in out


def test_check_flags_unlinked_slice_and_unrolled_follow_ups(repo: Path) -> None:
    problems = task_status.check(repo)
    orphan = [p for p in problems if "S-41-orphan" in p]
    assert any("not linked from P-7-engaging/PLAN.md" in p for p in orphan)
    assert any("not linked from ROADMAP.md" in p for p in orphan)
    assert any("2 follow-up(s), but no OPEN.md links" in p for p in orphan)
    assert not [p for p in problems if "S-40-linked" in p]


def test_check_flags_an_unknown_open_item_id(repo: Path) -> None:
    archive = repo / "docs" / "pillars" / "P-7-engaging" / "slices" / "S-40-linked" / "archive.md"
    archive.write_text(archive.read_text(encoding="utf-8") + "- Gone (P-7-99).\n",
                       encoding="utf-8")
    assert any("P-7-99" in p for p in task_status.check(repo))


def test_a_dropped_task_is_settled_not_waiting(repo: Path, capsys) -> None:
    """``[~]``: no longer waiting on the user, and what depends on it can run."""
    found = next(s for s in task_status.slices(repo) if s.name == "S-40-linked")
    text = TASKS.replace("- [ ] 2.", "- [~] 2.").replace(
        "Size: S · Depends: 1\n  - Owns: generators/b.py", "Size: S · Depends: 2\n  - Owns: generators/b.py")
    (found.path / "tasks.md").write_text(text, encoding="utf-8")
    assert task_status.report(found) == []
    out = capsys.readouterr().out
    assert "[~]  2. HUMAN: look at it  (human)  — dropped" in out
    assert "3. Build it  (agent)  — READY" in out
