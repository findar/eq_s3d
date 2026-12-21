"""ruff over the repository and mypy over core/ and scene/, failing on new findings only (S-461-Req-5).

What was there when the check began is in ``scripts/lint_baseline.json``: how many times each
file has each finding, by its rule and message, not its line, so moving code inside a file
changes nothing. A finding beyond its count fails. One that is gone is reported; ``--record``
then takes it out of the baseline.

    pip install -r requirements-dev.txt     # the pinned packages: their types decide mypy's findings
    python scripts/lint.py             # exit 0: nothing new
    python scripts/lint.py --record    # after a fix, or a split that moved old findings
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "scripts" / "lint_baseline.json"
_MYPY = re.compile(r"^(?P<file>.+?):(?P<line>\d+): error: (?P<text>.*)$")


def _run(*args: str) -> str:
    done = subprocess.run([sys.executable, "-m", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if done.returncode not in (0, 1):       # 1: it has findings
        sys.exit(f"{args[0]} did not run:\n{done.stdout}{done.stderr}")
    return done.stdout


def findings() -> dict:
    """Each finding's key and the lines it is on."""
    missing = [name for name in ("ruff", "mypy") if importlib.util.find_spec(name) is None]
    if missing:
        sys.exit(f"{' and '.join(missing)} not installed: pip install -r requirements-dev.txt")
    out: dict = {}
    for item in json.loads(_run("ruff", "check", ".", "--output-format", "json")):
        file = Path(item["filename"]).relative_to(ROOT).as_posix()
        out.setdefault(f"{file} | {item['code']} | {item['message']}", []).append(item["location"]["row"])
    for line in _run("mypy", "--no-error-summary").splitlines():
        m = _MYPY.match(line)
        if m:
            key = f"{Path(m['file']).as_posix()} | mypy | {m['text']}"
            out.setdefault(key, []).append(int(m["line"]))
    return out


def main() -> int:
    now = findings()
    if "--record" in sys.argv[1:]:
        counts = {k: len(v) for k, v in sorted(now.items())}
        BASELINE.write_text(json.dumps(counts, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"recorded {sum(counts.values())} findings")
        return 0
    old = Counter(json.loads(BASELINE.read_text(encoding="utf-8")))
    new = {k: v for k, v in now.items() if len(v) > old[k]}
    for key, lines in sorted(new.items()):
        file, rule, text = key.split(" | ", 2)
        was = f" ({old[key]} of {len(lines)} known)" if old[key] else ""
        print(f"{file}:{','.join(map(str, lines))}: {rule} {text}{was}")
    gone = sum(max(0, n - len(now.get(k, ()))) for k, n in old.items())
    if gone:
        print(f"{gone} old findings are gone: run with --record to drop them")
    print(f"lint: {len(new)} new, {sum(old.values()) - gone} known")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
