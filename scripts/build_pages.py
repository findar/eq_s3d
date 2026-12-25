"""
scripts/build_pages.py
----------------------
Build the GitHub Pages site: the viewer and rule editor with no server, answered in the
browser by this repository's Python running under Pyodide.

    python scripts/build_pages.py              # web/dist, served from any folder
    python scripts/build_pages.py --base /eq_s3d/

It runs the frontend build in its "pages" mode (``web/vite.config.ts`` injects
``web/src/browser/boot.ts``), then writes ``web/dist/py/eq_s3d.zip``: the Python packages the
server imports, the rule and style data they read, the licence, credits and README, and
``build.json`` (the commit), which ``web/src/browser/worker.ts`` unpacks into Pyodide. Nothing is
ported or copied by hand, so the page always runs the code in this tree. It also writes
``web/dist/licence.html``, the page behind the viewer's "Licence and credits" button.

To try it locally: ``python -m http.server -d web/dist 8080`` and open http://localhost:8080/.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
DIST = WEB / "dist"

# What the server imports and reads at run time. Tests, docs and scripts stay out.
PY_DIRS = ("ai", "analyzer", "core", "exporters", "generators", "packs", "scene", "server", "rules", "styles", "assets")
SKIP_DIRS = {"__pycache__", "generated"}            # styles/generated: built from an install
SKIP_SUFFIXES = {".pyc", ".pyo"}

# Whoever gets the code gets these with it.
TOP_FILES = ("LICENSE", "CREDITS.md", "README.md")
# The viewer's script is built with three.js, whose licence asks for its notice to travel with it.
THREE_LICENCE = WEB / "node_modules" / "three" / "LICENSE"


def _git(*args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def build_web(base: str) -> None:
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if npx is None:
        sys.exit("npx not found: install Node.js, then `npm install` in web/")
    env = dict(os.environ, EQ_PAGES_BASE=base)
    subprocess.run([npx, "vite", "build", "--mode", "pages"], cwd=WEB, env=env, check=True)


def build_python_bundle(dest: Path) -> int:
    """Zip the Python and its data into ``dest``; the file count."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    info = {
        "commit": _git("rev-parse", "HEAD") or "unknown",
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD") or "unknown",
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    count = 0
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("build.json", json.dumps(info, indent=2))
        for name in TOP_FILES:
            zf.write(ROOT / name, name)
            count += 1
        for top in PY_DIRS:
            for path in sorted((ROOT / top).rglob("*")):
                rel = path.relative_to(ROOT)
                if path.is_dir() or SKIP_DIRS.intersection(rel.parts) or path.suffix in SKIP_SUFFIXES:
                    continue
                zf.write(path, rel.as_posix())
                count += 1
    return count


def write_licence_page(dest: Path) -> None:
    """Write the site's ``licence.html``: our licence, our credits and three.js's notice."""
    sections = (("The eq_s3d licence", ROOT / "LICENSE"), ("Credits", ROOT / "CREDITS.md"),
                ("three.js, which draws the viewer", THREE_LICENCE))
    body = "".join(f"<h2>{html.escape(title)}</h2>\n<pre>{html.escape(path.read_text(encoding='utf-8'))}"
                   "</pre>\n" for title, path in sections)
    dest.write_text('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
                    '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
                    "<title>eq_s3d: licence and credits</title>\n"
                    "<style>pre { white-space: pre-wrap; }</style>\n</head>\n<body>\n"
                    f"<h1>Licence and credits</h1>\n{body}</body>\n</html>\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--base", default="./",
                    help='the folder the site is served from, e.g. "/eq_s3d/" (default: relative)')
    ap.add_argument("--skip-web", action="store_true",
                    help="only rebuild the Python bundle in an existing web/dist")
    args = ap.parse_args(argv)
    if not args.skip_web:
        build_web(args.base)
    count = build_python_bundle(DIST / "py" / "eq_s3d.zip")
    write_licence_page(DIST / "licence.html")      # after the web build, which empties web/dist
    (DIST / ".nojekyll").write_text("")
    size = (DIST / "py" / "eq_s3d.zip").stat().st_size
    print(f"web/dist ready: py/eq_s3d.zip holds {count} files ({size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
