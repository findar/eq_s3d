"""Measure the stock game's texture fidelity and add it to the style profiles (S-475).

    python scripts/measure_fidelity.py            # every profile under styles/ that has a look

For each ``styles/<profile>.json`` with a measured look, reads the same zones from the stock
install (``EQ_PATH``) and writes ``textures.fidelity``: the colours a texture uses and the size
of its finest detail, each p10/p50/p90 (``analyzer.style_builder.fidelity_stats``). Nothing
else in a file changes. With no install it writes nothing and says so.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

PROFILES = ("dungeon", "cave", "city", "outdoor")


def main() -> int:
    from analyzer.style_builder import StyleBuilder
    eq = os.environ.get("EQ_PATH", "")
    if not eq or not Path(eq).is_dir():
        print("EQ_PATH is not set to a stock install: nothing measured, nothing written")
        return 1
    builder = StyleBuilder(eq, ROOT / "styles")
    for name in PROFILES:
        found = builder.update_fidelity(name)
        print(name, found if found else "no look, or no zone could be read: left alone")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
