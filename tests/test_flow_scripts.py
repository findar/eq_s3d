"""The work-flow scripts: open_summary, roadmap_slices and goal_check."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import goal_check  # noqa: E402
import open_summary  # noqa: E402
import roadmap_slices  # noqa: E402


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


def test_goal_buckets():
    assert goal_check.bucket("Priority 2; G-1, G-3") == "Priority 2"
    assert goal_check.bucket("G-1") == "none"
    assert goal_check.bucket(None) == "none"
    assert goal_check.serves("> STATUS: open.\n> Serves: Priority 0; G-3\n") == "Priority 0; G-3"
    assert goal_check.serves("A fix\n\nServes: Priority 1; G-1\n\nCo-Authored-By: x\n") == "Priority 1; G-1"


def test_step_order():
    keys = sorted(["10", "M1", "9a", "9", "S"], key=roadmap_slices._step_key)
    assert keys == ["M1", "9", "9a", "10", "S"]
