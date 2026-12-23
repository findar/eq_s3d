"""List, for each table keyed by theme, what a theme with no row takes and which themes lean
on it (re-architecture phase 4d step 5; ``generators/theme_rules.py``).

    python scripts/theme_defaults.py

One line a table. It lists and exits 0: leaning on a default is allowed. The themes are those
that have a file, the folders the setting ``EQ_S3D_THEMES`` names included."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main(argv=None) -> int:
    from generators.theme_rules import THEME_TABLES, leaning
    who = leaning()
    for table in THEME_TABLES:
        where = "".join(f"[{k}]" for k in (".".join(table.rows),) if k) or "top level"
        names = ", ".join(who[table.name]) or "none"
        print(f"{table.name} (rules/{table.file} {where}): with no row, {table.no_row}. "
              f"Leaning on it: {names}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
