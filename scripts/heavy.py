"""
scripts/heavy.py
----------------
A machine-wide lock for heavy runs (the full suite, the gate tier, sweeps), so
agents in different worktrees take turns instead of running out of memory
together (``docs/LESSONS.md``, "Parallel agents must not ... run full suites
at once").

The machine has two places. ``run --small`` says the command uses at most four
processes and takes one place; any other run takes both. So two small runs go
side by side and nothing runs beside a big one. Runs get the machine in the
order they came: each one holds a ticket in ``heavy.queue/`` until it has its
places, and takes them only when no older ticket is held.

All of this is in the MAIN checkout's ``.git`` (``git rev-parse
--git-common-dir``, which every worktree shares). Places and tickets are OS file
locks, so a run that dies gives them back. A place is a byte of ``heavy.lock``
(on Linux, where ``flock`` takes a whole file, ``heavy.lock`` and
``heavy.lock2``). Who holds a place is written to ``heavy.holder.json`` or
``heavy.holder2.json``, and every start, wait and end goes to ``heavy.log``.

Usage::

    python scripts/heavy.py run -- python -m pytest tests/ -q
    python scripts/heavy.py run -- python -m pytest tests/ -q -m gate
    python scripts/heavy.py run --small -- python -m pytest tests/test_x.py -q -n 4
    python scripts/heavy.py status          # who holds the places, who waits
    python scripts/heavy.py log             # the last 20 log lines

``run`` waits its turn (printing the holders once a minute), runs the command,
and exits with the command's exit code. A small pytest run must say ``-n 0`` to
``-n 4``: without ``-n``, ``pytest.ini`` makes it ``-n auto``.

``run`` tells its command that it holds the machine (``EQ_S3D_HEAVY_HELD``), so
a ``run`` inside it on the same lock starts at once instead of waiting for
itself (``scripts/tier.py`` takes the lock this way, wrapped or not).
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLL_S = 5.0
REPORT_EVERY_S = 60.0
GUARD_POLL_S = 0.01
PLACES = (0, 1)
SMALL_MAX_PROCESSES = 4
#: Set for a run's command: ``<size>|<lock folder>``, size "small" or "whole".
HELD_VARIABLE = "EQ_S3D_HEAVY_HELD"
# Far past a ticket's text: Windows stops others reading a locked byte.
TICKET_LOCK_BYTE = 1 << 20


def lock_dir(cwd: Path = ROOT) -> Path:
    out = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=cwd,
                         capture_output=True, text=True, check=True).stdout.strip()
    path = Path(out)
    return path if path.is_absolute() else (cwd / path).resolve()


def _now() -> str:
    return _dt.datetime.now().isoformat(timespec="seconds")


class Lock:
    """An exclusive OS lock that the system drops when its process dies.

    On Windows it is one byte of the file (``msvcrt.locking``); elsewhere
    ``flock`` takes the whole file and ``byte`` means nothing. Both belong to
    the open file, so two ``Lock`` objects conflict even within one process.
    """

    def __init__(self, path: Path, byte: int = 0):
        self.path = path
        self.byte = byte
        self._fd: int | None = None

    def take(self) -> bool:
        """Lock without waiting; say whether it worked."""
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT)
        try:
            if os.name == "nt":
                import msvcrt
                os.lseek(fd, self.byte, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd)
            return False
        self._fd = fd
        return True

    def release(self) -> None:
        """Unlock and close a lock that ``take`` got."""
        try:
            if os.name == "nt":
                import msvcrt
                os.lseek(self._fd, self.byte, os.SEEK_SET)
                msvcrt.locking(self._fd, msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        finally:
            os.close(self._fd)  # closing the only descriptor ends a flock
            self._fd = None


def _place_lock(d: Path, place: int) -> Lock:
    """The lock of one of the two places; place 0 is what older copies hold."""
    if os.name == "nt":
        return Lock(d / "heavy.lock", byte=place)
    return Lock(d / ("heavy.lock" if place == 0 else "heavy.lock2"))


def _holder_file(d: Path, place: int) -> Path:
    """Where the run in a place says who it is."""
    return d / ("heavy.holder.json" if place == 0 else "heavy.holder2.json")


@contextlib.contextmanager
def _queue_guard(d: Path):
    """Let one process at a time read or change the queue and the places.

    Held for a moment only. Without it a ticket not yet locked would look dead,
    and ``status`` testing a place could turn away the run that was due it.
    """
    guard = Lock(d / "heavy.queue.lock")
    while not guard.take():
        time.sleep(GUARD_POLL_S)
    try:
        yield
    finally:
        guard.release()


def _read_json(path: Path) -> dict | None:
    """The record in a holder or ticket file, or None if there is none."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _delete(path: Path) -> None:
    """Delete a file, leaving it for later if the system won't let go of it."""
    with contextlib.suppress(OSError):
        path.unlink()


def _came_ns(ticket: Path) -> int:
    """When a ticket's run came, from the ticket's name."""
    return int(ticket.name.split("-")[0])


def _waiting(d: Path) -> list[Path]:
    """The tickets of the runs that wait, oldest first; dead ones are removed.

    A ticket nobody holds is a dead run's. Call under the queue guard.
    """
    alive = []
    for ticket in sorted((d / "heavy.queue").glob("*-*")):
        probe = Lock(ticket, byte=TICKET_LOCK_BYTE)
        if probe.take():
            probe.release()
            _delete(ticket)
        else:
            alive.append(ticket)
    return alive


def _join_queue(d: Path, me: dict) -> tuple[Path, Lock]:
    """Write this run's ticket at the end of the queue and hold it."""
    with _queue_guard(d):
        queue = d / "heavy.queue"
        queue.mkdir(exist_ok=True)
        newest = max((_came_ns(t) for t in _waiting(d)), default=0)
        came = max(time.time_ns(), newest + 1)  # in order even if the clock steps back
        ticket = queue / f"{came:020d}-{me['pid']}"
        ticket.write_text(json.dumps(me), encoding="utf-8")
        lock = Lock(ticket, byte=TICKET_LOCK_BYTE)
        lock.take()
    return ticket, lock


def _leave_queue(ticket: Path, lock: Lock) -> None:
    """Drop this run's ticket."""
    lock.release()
    _delete(ticket)


def _take_places(d: Path, small: bool) -> dict[int, Lock]:
    """Lock one free place for a small run, or both for any other; else none.

    A small run takes place 0 first, so that an older copy of this script,
    which knows that place only, waits for it.
    """
    taken: dict[int, Lock] = {}
    for place in PLACES:
        lock = _place_lock(d, place)
        if lock.take():
            taken[place] = lock
            if small:
                return taken
        elif not small:
            for other in taken.values():
                other.release()
            return {}
    return taken


def _claim(d: Path, me: dict, ticket: Path) -> dict[int, Lock]:
    """Take this run's places if it is first in the queue and they are free."""
    with _queue_guard(d):
        if _waiting(d)[0] != ticket:
            return {}
        places = _take_places(d, me["small"])
        if places:
            me["started"] = _now()
            for place in places:
                _holder_file(d, place).write_text(json.dumps(me), encoding="utf-8")
    return places


def _give_back(d: Path, places: dict[int, Lock]) -> None:
    """Remove this run's holder records and free its places."""
    with _queue_guard(d):
        for place, lock in places.items():
            _delete(_holder_file(d, place))
            lock.release()


def _holders(d: Path) -> list[dict | None]:
    """Who holds a place, each run once. Call under the queue guard."""
    held: list[dict | None] = []
    for place in PLACES:
        lock = _place_lock(d, place)
        if lock.take():
            lock.release()
            continue
        record = _read_json(_holder_file(d, place))
        if record is None or record not in held:
            held.append(record)
    return held


def _branch() -> str:
    r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT,
                       capture_output=True, text=True)
    return r.stdout.strip() or "?"


def _describe(h: dict | None) -> str:
    if not h:
        return "unknown holder"
    since = f", since {h['started']}" if h.get("started") else ""
    small = ", small" if h.get("small") else ""
    return (f"pid {h.get('pid')} on {h.get('branch')} in {h.get('worktree')}"
            f"{since}{small}: {h.get('command')}")


def _log(d: Path, line: str) -> None:
    with open(d / "heavy.log", "a", encoding="utf-8") as fh:
        fh.write(f"{_now()} {line}\n")


def _processes_asked(command: list[str]) -> str | None:
    """What a pytest command gives ``-n``; None if the command isn't pytest.

    The last ``-n`` wins, as in pytest, and ``PYTEST_ADDOPTS`` comes before the
    command line. With none at all, ``pytest.ini``'s ``-n auto`` applies.
    """
    start = next((i for i, word in enumerate(command)
                  if Path(word).stem.lower() == "pytest"), None)
    if start is None:
        return None
    words = os.environ.get("PYTEST_ADDOPTS", "").split() + command[start + 1:]
    asked = "auto"
    for i, word in enumerate(words):
        short = re.fullmatch(r"-[qvxsl]*n=?(.*)", word)
        long = re.fullmatch(r"--numprocesses(?:=(.*))?", word)
        match = short or long
        if match:
            asked = match.group(1) or "".join(words[i + 1:i + 2])
    return asked


def small_refusal(command: list[str]) -> str | None:
    """Why a command may not run as ``--small``, or None if it may."""
    asked = _processes_asked(command)
    if asked is None or (asked.isdigit() and int(asked) <= SMALL_MAX_PROCESSES):
        return None
    return (f"--small is for at most {SMALL_MAX_PROCESSES} processes, and this pytest "
            f"command asks for -n {asked} (pytest.ini adds -n auto when there is no "
            f"-n); give -n {SMALL_MAX_PROCESSES} or less, or leave out --small.")


def _wait_message(d: Path, ticket: Path, waited: float) -> str:
    """One line on what this run is waiting behind."""
    with _queue_guard(d):
        held = _holders(d)
        ahead = _waiting(d).index(ticket)
    holders = "; and ".join(_describe(h) for h in held) or "nobody"
    return (f"heavy: waiting {int(waited)} s; {ahead} ahead in the queue; "
            f"held by {holders}")


def _wait_for_places(d: Path, me: dict) -> tuple[dict[int, Lock], float]:
    """Queue up until this run has its places; also how many seconds that took."""
    size = ", small" if me["small"] else ""
    came = time.monotonic()
    next_report = 0.0
    ticket, ticket_lock = _join_queue(d, me)
    try:
        while not (places := _claim(d, me, ticket)):
            waited = time.monotonic() - came
            if waited >= next_report:
                print(_wait_message(d, ticket, waited), flush=True)
                if next_report == 0.0:
                    _log(d, f"WAIT pid {me['pid']} ({me['branch']}{size}): {me['command']}")
                next_report = waited + REPORT_EVERY_S
            time.sleep(POLL_S)
    finally:
        _leave_queue(ticket, ticket_lock)
    return places, time.monotonic() - came


def _held_size(d: Path) -> str | None:
    """"small" or "whole" if a run on the lock in ``d`` started this process, else None."""
    size, _, folder = os.environ.get(HELD_VARIABLE, "").partition("|")
    return size if size and folder == str(d) else None


def _call(command: list[str], held: str) -> int:
    """Run the command, telling it that the machine is held, and give its exit code."""
    # Below normal priority (inherited by the run's children), so the
    # user's look in the browser keeps its share of the CPU
    # (the user, 2026-12-09: "at least 20% of the cpu").
    flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    try:
        return subprocess.call(command, creationflags=flags,
                               env=dict(os.environ, **{HELD_VARIABLE: held}))
    except KeyboardInterrupt:
        return 130


def _run_inside(command: list[str], small: bool, holder: str, d: Path) -> int:
    """Run a command asked for from inside a run that already holds the machine."""
    if holder == "small" and not small:
        print("heavy: this is inside a --small run, which holds one of the two places; "
              "a whole run here would go beside another run. Start it without --small.",
              file=sys.stderr, flush=True)
        return 2
    return _call(command, f"{holder}|{d}")


def run(command: list[str], small: bool = False) -> int:
    """Wait for the machine, run the command and give its exit code."""
    refusal = small_refusal(command) if small else None
    if refusal:
        print(f"heavy: {refusal}", file=sys.stderr, flush=True)
        return 2
    d = lock_dir()
    holder = _held_size(d)
    if holder:
        return _run_inside(command, small, holder, d)
    me = {"pid": os.getpid(), "branch": _branch(), "worktree": str(ROOT),
          "command": " ".join(command), "small": small}
    places, waited = _wait_for_places(d, me)
    try:
        size = ", small" if small else ""
        _log(d, f"START pid {me['pid']} ({me['branch']}, {me['worktree']}{size}) after "
                f"{int(waited)} s: {me['command']}")
        print(f"heavy: lock taken after {int(waited)} s; running {me['command']}", flush=True)
        t0 = time.monotonic()
        code = _call(command, f"{'small' if small else 'whole'}|{d}")
        _log(d, f"END pid {me['pid']} exit {code} after {int(time.monotonic() - t0)} s"
                f"{' (small)' if small else ''}")
        return code
    finally:
        _give_back(d, places)


def status() -> int:
    """Print the runs that hold a place, then the runs that wait, oldest first."""
    d = lock_dir()
    with _queue_guard(d):
        held = _holders(d)
        waiting = [(_came_ns(t), _read_json(t)) for t in _waiting(d)]
    for record in held:
        print(f"heavy: held by {_describe(record)}")
    if not held:
        print("heavy: free")
    for came, record in waiting:
        seconds = max(0, (time.time_ns() - came) // 1_000_000_000)
        print(f"heavy: waiting {seconds} s: {_describe(record)}")
    return 0


def show_log(n: int = 20) -> int:
    path = lock_dir() / "heavy.log"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    print("\n".join(lines[-n:]) or "heavy: no runs logged")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="run a command under the lock: run -- <command>")
    p.add_argument("--small", action="store_true",
                   help=f"the command uses at most {SMALL_MAX_PROCESSES} processes")
    p.add_argument("command", nargs=argparse.REMAINDER)
    sub.add_parser("status", help="who holds the places and who waits")
    sub.add_parser("log", help="the last 20 log lines")
    args = ap.parse_args(argv)
    if args.cmd == "run":
        command = args.command[1:] if args.command[:1] == ["--"] else args.command
        if not command:
            ap.error("run needs a command after --")
        return run(command, small=args.small)
    if args.cmd == "status":
        return status()
    return show_log()


if __name__ == "__main__":
    sys.exit(main())
