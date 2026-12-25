"""
server/licence_page.py
----------------------
The page behind the viewer's "Licence and credits" button: our licence, our credits and
three.js's notice. ``scripts/build_pages.py`` writes it beside the published site and the
server answers ``/licence.html`` with it, so the button opens it either way.
"""

from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
#: The viewer's script is built with three.js, whose licence asks for its notice to travel
#: with it. It comes with the web libraries, so a checkout without them has none.
THREE_LICENCE = ROOT / "web" / "node_modules" / "three" / "LICENSE"
THREE_MISSING = ("three.js's notice is not here: install the web libraries "
                 "(npm install in web/). Its licence is the MIT licence.")


def _text(path: Path) -> str:
    """The text of licence file ``path``, or for three.js's a line saying it is not here."""
    if path == THREE_LICENCE and not path.is_file():
        return THREE_MISSING
    return path.read_text(encoding="utf-8")


def licence_page() -> str:
    """The "Licence and credits" page as HTML."""
    sections = (("The eq_s3d licence", ROOT / "LICENSE"), ("Credits", ROOT / "CREDITS.md"),
                ("three.js, which draws the viewer", THREE_LICENCE))
    body = "".join(f"<h2>{html.escape(title)}</h2>\n<pre>{html.escape(_text(path))}</pre>\n"
                   for title, path in sections)
    return ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            "<title>eq_s3d: licence and credits</title>\n"
            "<style>pre { white-space: pre-wrap; }</style>\n</head>\n<body>\n"
            f"<h1>Licence and credits</h1>\n{body}</body>\n</html>\n")
