"""The heavy-run lock: places, the queue and what a dead run leaves behind.

Every run here is a real ``scripts/heavy.py`` process with a lock folder of its
own and a short poll. The command it runs writes "start" to a file, waits to be
told to end and writes "end", so the order of events proves what overlapped and
nothing depends on how fast the machine is.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
PATIENCE_S = 30.0
# Long enough for a queued run to have polled many times over.
SETTLE_S = 0.15

HEAVY = """
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import heavy
folder = Path(sys.argv[2])
heavy.lock_dir = lambda: folder
heavy.POLL_S = 0.02
heavy._branch = lambda: "test"  # spares a git call in every run
sys.exit(heavy.main(sys.argv[3:]))
"""

WORK = """
import sys, time
from pathlib import Path
folder, name = Path(sys.argv[1]), sys.argv[2]
def note(event):
    with open(folder / "events", "a") as events:
        events.write(event + " " + name + "\\n")
note("start")
while not (folder / ("end-" + name)).exists():
    time.sleep(0.01)
note("end")
"""


def wait_until(condition, what):
    """Poll until the condition holds, failing the test if it never does."""
    deadline = time.monotonic() + PATIENCE_S
    while not condition():
        assert time.monotonic() < deadline, f"never happened: {what}"
        time.sleep(0.01)


class Machine:
    """The runs of one test, all sharing one lock folder."""

    def __init__(self, folder: Path):
        self.folder = folder
        (folder / "work.py").write_text(WORK)
        self.runs: dict[str, subprocess.Popen] = {}

    def heavy(self, *arguments) -> list[str]:
        """The command that calls ``heavy.py`` with this test's lock folder."""
        return [sys.executable, "-S", "-c", HEAVY, str(SCRIPTS), str(self.folder), *arguments]

    def start(self, name: str, small: bool = False) -> None:
        """Ask for the machine, and wait until the run either has it or queues."""
        work = [sys.executable, "-S", str(self.folder / "work.py"), str(self.folder), name]
        size = ["--small"] if small else []
        self.runs[name] = subprocess.Popen(self.heavy("run", *size, "--", *work),
                                           stdout=subprocess.DEVNULL)
        wait_until(lambda: f"start {name}" in self.events() or self.queued(name),
                   f"{name} starts or queues")

    def end(self, name: str) -> None:
        """Tell a run's command to finish and wait for the run to be gone."""
        (self.folder / f"end-{name}").touch()
        assert self.runs[name].wait(PATIENCE_S) == 0

    def events(self) -> list[str]:
        """Every start and end so far, in order."""
        path = self.folder / "events"
        return path.read_text().splitlines() if path.exists() else []

    def started(self, name: str) -> None:
        """Wait for a run's command to start."""
        wait_until(lambda: f"start {name}" in self.events(), f"{name} starts")

    def held_back(self, *names: str) -> None:
        """Give the runs time to start wrongly, then check they haven't."""
        time.sleep(SETTLE_S)
        for name in names:
            assert f"start {name}" not in self.events()

    def tickets(self) -> list[Path]:
        """The tickets in the queue, oldest first."""
        return sorted((self.folder / "heavy.queue").glob("*-*"))

    def queued(self, name: str) -> bool:
        """Whether the run's ticket is in the queue."""
        for ticket in self.tickets():
            try:
                if json.loads(ticket.read_text())["command"].endswith(f" {name}"):
                    return True
            except (OSError, ValueError):  # gone, or not yet written
                pass
        return False

    def status(self) -> list[str]:
        """The lines ``status`` prints."""
        return subprocess.run(self.heavy("status"), capture_output=True, text=True,
                              check=True, timeout=PATIENCE_S).stdout.splitlines()

    def stop(self) -> None:
        """End whatever a test left running."""
        for name, process in self.runs.items():
            (self.folder / f"end-{name}").touch()
        for process in self.runs.values():
            try:
                process.wait(PATIENCE_S)
            except subprocess.TimeoutExpired:
                process.kill()


@pytest.fixture
def machine(tmp_path):
    runs = Machine(tmp_path)
    yield runs
    runs.stop()


def test_runs_start_in_the_order_they_came(machine):
    for name in ("first", "second", "third", "fourth"):
        machine.start(name)
    for name, following in (("first", "second"), ("second", "third"), ("third", "fourth")):
        machine.end(name)
        machine.started(following)
    machine.end("fourth")
    assert [e for e in machine.events() if e.startswith("start")] == [
        "start first", "start second", "start third", "start fourth"]


def test_two_small_runs_share_and_a_big_one_is_never_beside_anything(machine):
    """Also what ``status`` and ``log`` say of it, to save starting the runs twice."""
    machine.start("small1", small=True)
    machine.start("small2", small=True)
    machine.started("small1")
    machine.started("small2")  # beside the first: neither has been told to end
    machine.start("big1")
    machine.start("big2")
    machine.start("small3", small=True)  # a place will be free, but big runs came first
    lines = machine.status()  # the holders, then the queue in order
    assert [line.split()[1] for line in lines] == ["held"] * 2 + ["waiting"] * 3
    for line, name in zip(lines, ("small1", "small2", "big1", "big2", "small3")):
        assert line.endswith(name)
        assert (", small:" in line) == name.startswith("small")
    machine.end("small1")
    machine.held_back("big1", "small3")
    machine.end("small2")
    machine.started("big1")
    machine.held_back("big2", "small3")
    machine.end("big1")
    machine.started("big2")
    machine.held_back("small3")
    machine.end("big2")
    machine.started("small3")
    log = (machine.folder / "heavy.log").read_text(encoding="utf-8").splitlines()
    assert ", small) after 0 s:" in log[0]
    assert any("exit 0 after" in line and line.endswith("(small)") for line in log)


def test_a_run_that_dies_waiting_holds_up_nobody(machine):
    machine.start("holder")
    machine.start("doomed")
    machine.start("next")
    machine.runs["doomed"].kill()
    machine.runs["doomed"].wait(PATIENCE_S)
    machine.end("holder")
    machine.started("next")
    assert "start doomed" not in machine.events()
    assert machine.tickets() == []


def test_a_run_that_dies_holding_gives_its_places_back(machine):
    machine.start("doomed")
    machine.started("doomed")
    machine.start("next")
    machine.runs["doomed"].kill()
    machine.started("next")
    [line] = machine.status()  # one holder, nobody waiting
    assert "held by" in line and line.endswith("next")


@pytest.mark.skipif(sys.platform != "win32", reason="the older copy locked a byte on Windows")
def test_an_older_copy_in_the_first_place_keeps_a_big_run_waiting(machine):
    import msvcrt
    with open(machine.folder / "heavy.lock", "a+b") as older:
        older.seek(0)
        msvcrt.locking(older.fileno(), msvcrt.LK_NBLCK, 1)
        machine.start("big")
        machine.held_back("big")
        older.seek(0)
        msvcrt.locking(older.fileno(), msvcrt.LK_UNLCK, 1)
    machine.started("big")


@pytest.mark.parametrize("arguments", [
    ["-n", "auto"], ["-n", "5"], ["-n9"], ["-qn", "logical"], ["--numprocesses=8"],
    ["-n", "2", "-n", "6"], [],
])
def test_small_refuses_more_than_four_processes(arguments, monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    monkeypatch.delenv("PYTEST_ADDOPTS", raising=False)
    import heavy
    monkeypatch.setattr(heavy, "lock_dir", lambda: pytest.fail("refused at once"))
    assert heavy.run([sys.executable, "-m", "pytest", "tests/", *arguments], small=True) == 2
    assert "at most 4 processes" in capsys.readouterr().err


@pytest.mark.parametrize("command", [
    ["pytest", "-n", "4"], ["python", "-m", "pytest", "-n0"], ["pytest", "-n=1"],
    ["pytest", "-n", "8", "--numprocesses", "3"], ["python", "build.py", "-n", "9"],
])
def test_small_lets_through_four_processes_or_fewer(command, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    monkeypatch.delenv("PYTEST_ADDOPTS", raising=False)
    import heavy
    assert heavy.small_refusal(command) is None
