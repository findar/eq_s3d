"""
scripts/heavy.py
----------------
A machine-wide lock for heavy runs (the full suite, the gate tier, sweeps), so
agents in different worktrees take turns instead of running out of memory
together (``docs/LESSONS.md``, "Parallel agents must not ... run full suites
at once").

The lock is a file in the MAIN checkout's ``.git`` (``git rev-parse
--git-common-dir``, which every worktree shares): ``heavy.lock``, held with an
OS file lock, so a crashed run releases it when its process dies. Who holds it
is written to ``heavy.holder.json`` beside it, and every start, wait and end is
appended to ``heavy.log``.

Usage::

    python scripts/heavy.py run -- python -m pytest tests/ -q
    python scripts/heavy.py run -- python -m pytest tests/ -q -m gate
    python scripts/heavy.py status          # who holds the lock now
    python scripts/heavy.py log             # the last 20 log lines

``run`` waits its turn (printing the holder once a minute), runs the command,
and exits with the command's exit code.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLL_S = 5.0
REPORT_EVERY_S = 60.0


def lock_dir(cwd: Path = ROOT) -> Path:
    out = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=cwd,
                         capture_output=True, text=True, check=True).stdout.strip()
    path = Path(out)
    return path if path.is_absolute() else (cwd / path).resolve()


def _now() -> str:
    return _dt.datetime.now().isoformat(timespec="seconds")


def _try_lock(fh) -> bool:
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock(fh) -> None:
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    except OSError:
        pass


def _branch() -> str:
    r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT,
                       capture_output=True, text=True)
    return r.stdout.strip() or "?"


def holder(d: Path) -> dict | None:
    try:
        return json.loads((d / "heavy.holder.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _describe(h: dict | None) -> str:
    if not h:
        return "unknown holder"
    return (f"pid {h.get('pid')} on {h.get('branch')} in {h.get('worktree')}, "
            f"since {h.get('started')}: {h.get('command')}")


def _log(d: Path, line: str) -> None:
    with open(d / "heavy.log", "a", encoding="utf-8") as fh:
        fh.write(f"{_now()} {line}\n")


def run(command: list[str]) -> int:
    d = lock_dir()
    me = {"pid": os.getpid(), "branch": _branch(), "worktree": str(ROOT),
          "command": " ".join(command)}
    fh = open(d / "heavy.lock", "a+b")
    try:
        waited = 0.0
        last_report = -REPORT_EVERY_S
        while not _try_lock(fh):
            if waited - last_report >= REPORT_EVERY_S:
                msg = f"heavy: waiting {int(waited)} s; held by {_describe(holder(d))}"
                print(msg, flush=True)
                if waited == 0:
                    _log(d, f"WAIT pid {me['pid']} ({me['branch']}): {me['command']}")
                last_report = waited
            time.sleep(POLL_S)
            waited += POLL_S
        me["started"] = _now()
        (d / "heavy.holder.json").write_text(json.dumps(me), encoding="utf-8")
        _log(d, f"START pid {me['pid']} ({me['branch']}, {me['worktree']}) after "
                f"{int(waited)} s: {me['command']}")
        print(f"heavy: lock taken after {int(waited)} s; running {me['command']}", flush=True)
        t0 = time.monotonic()
        try:
            # Below normal priority (inherited by the run's children), so the
            # user's look in the browser keeps its share of the CPU
            # (the user, 2026-12-09: "at least 20% of the cpu").
            flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
            code = subprocess.call(command, creationflags=flags)
        except KeyboardInterrupt:
            code = 130
        _log(d, f"END pid {me['pid']} exit {code} after {int(time.monotonic() - t0)} s")
        try:
            (d / "heavy.holder.json").unlink()
        except OSError:
            pass
        return code
    finally:
        _unlock(fh)
        fh.close()


def status() -> int:
    d = lock_dir()
    fh = open(d / "heavy.lock", "a+b")
    try:
        if _try_lock(fh):
            _unlock(fh)
            print("heavy: free")
        else:
            print(f"heavy: held by {_describe(holder(d))}")
    finally:
        fh.close()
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
    p.add_argument("command", nargs=argparse.REMAINDER)
    sub.add_parser("status", help="who holds the lock")
    sub.add_parser("log", help="the last 20 log lines")
    args = ap.parse_args(argv)
    if args.cmd == "run":
        command = args.command[1:] if args.command[:1] == ["--"] else args.command
        if not command:
            ap.error("run needs a command after --")
        return run(command)
    if args.cmd == "status":
        return status()
    return show_log()


if __name__ == "__main__":
    sys.exit(main())
