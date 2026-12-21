"""
scripts/install_hooks.py
------------------------
Set up this clone's git hooks: ``commit-msg`` runs ``scripts/check_commits.py``.

Worktrees share one hooks folder, so the hook runs the script of the checkout the commit is
made in, and does nothing in a checkout from before the script existed. A ``commit-msg`` hook
this script didn't write is left alone.

    python scripts/install_hooks.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

MARK = "# written by scripts/install_hooks.py"
HOOK = f"""#!/bin/sh
{MARK}
script="$(git rev-parse --show-toplevel)/scripts/check_commits.py"
[ -f "$script" ] || exit 0
exec python "$script" --message "$1"
"""


def install(root: Path) -> tuple[bool, str]:
    """Write the hook; whether it is in place, and what happened."""
    out = subprocess.run(["git", "rev-parse", "--git-path", "hooks"], cwd=root,
                         capture_output=True, text=True, check=True).stdout.strip()
    path = (root / out) / "commit-msg"
    if path.exists() and MARK not in path.read_text(encoding="utf-8", errors="replace"):
        return False, f"{path} is not ours: left alone. Add a call to scripts/check_commits.py to it."
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(HOOK, encoding="utf-8", newline="\n")
    path.chmod(0o755)
    return True, f"wrote {path}"


def main() -> int:
    ok, said = install(Path(__file__).resolve().parent.parent)
    print(said)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
