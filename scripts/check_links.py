"""
scripts/check_links.py
----------------------
Check every relative link in the repo's Markdown files (``docs/STYLE.md``,
"Check links before committing"): the target must exist, and a ``#anchor`` must
match a heading slug (GitHub's rule) or an explicit ``id``/``name`` in the
target file.

``--mentions`` also checks doc paths written in plain text or backticks, in
Markdown and in code comments and docstrings (``.py``, ``.ps1``, ``.ts``,
``.toml``): a mention that starts ``docs/``, ``.kiro/`` or ``tasks/`` (such as
``docs/pillars/README.md``) must name a file or folder that exists.
Patterns with placeholders (``<n>``, ``*``, ``{}``) are skipped.

Prints one line per problem, then a summary line; exits 1 when anything is
broken.

Usage::

    python scripts/check_links.py              # Markdown links
    python scripts/check_links.py --mentions   # plus plain path mentions
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

_FENCE = re.compile(r"^\s*(```|~~~)")
_INLINE_CODE = re.compile(r"(`+)(.+?)\1")
_LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
_REFDEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(\S+)")
_HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
_EXPLICIT_ID = re.compile(r"""<a\s[^>]*?(?:id|name)\s*=\s*["']([^"']+)["']""", re.I)
_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")

# Top-level folders and files a plain mention can start with.
# Only doc locations: code paths in old specs often name modules since removed
# or planned, which is history, not a broken reference.
_MENTION_ROOTS = ("docs", ".kiro", "tasks")
_MENTION = re.compile(
    r"(?<![\w./\\-])((?:%s)/[\w./-]*[\w/])" % "|".join(re.escape(r) for r in _MENTION_ROOTS))
_MENTION_SUFFIXES = (".md", ".py", ".ps1", ".ts", ".toml", ".json", "/")
_MENTION_FILES = ("*.md", "*.py", "*.ps1", "*.ts", "*.toml")


def tracked(patterns: tuple[str, ...]) -> list[Path]:
    """Tracked plus untracked-not-ignored files matching ``patterns``."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", *patterns],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout.splitlines()
    return sorted({ROOT / p for p in out if (ROOT / p).is_file()})


def slugify(text: str) -> str:
    """GitHub's heading anchor: inline markup dropped, lower case, punctuation
    removed (letters, digits, ``_``, ``-`` and spaces kept), spaces to hyphens."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)   # links -> text
    text = re.sub(r"<[^>]+>", "", text)                       # html tags
    text = text.replace("`", "").replace("*", "")
    text = re.sub(r"(?<!\w)_+|_+(?!\w)", "", text)            # _emphasis_
    text = text.strip().lower()
    kept = []
    for ch in text:
        cat = unicodedata.category(ch)
        if ch in " -_" or cat[0] in "LNM":
            kept.append(ch)
    return "".join(kept).replace(" ", "-")


def _code_free_lines(text: str):
    """Lines outside fenced code blocks, with inline code spans blanked."""
    in_fence = False
    for n, line in enumerate(text.splitlines(), 1):
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        yield n, _INLINE_CODE.sub(lambda m: " " * len(m.group(0)), line)


_anchor_cache: dict[Path, set[str]] = {}


def anchors(path: Path) -> set[str]:
    if path not in _anchor_cache:
        found: set[str] = set()
        counts: dict[str, int] = {}
        text = path.read_text(encoding="utf-8", errors="replace")
        in_fence = False
        for line in text.splitlines():
            if _FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            found.update(m.group(1) for m in _EXPLICIT_ID.finditer(line))
            m = _HEADING.match(line)
            if m:
                base = slugify(m.group(2))
                k = counts.get(base, 0)
                counts[base] = k + 1
                found.add(base if k == 0 else f"{base}-{k}")
        _anchor_cache[path] = found
    return _anchor_cache[path]


def check_links(files: list[Path]) -> tuple[list[str], int]:
    problems: list[str] = []
    count = 0
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        for n, line in _code_free_lines(text):
            targets = [m.group(1) for m in _LINK.finditer(line)]
            m = _REFDEF.match(line)
            if m:
                targets.append(m.group(1))
            for raw in targets:
                target = raw[1:-1] if raw.startswith("<") else raw
                if not target or _SCHEME.match(target):
                    continue
                count += 1
                path_part, _, anchor = target.partition("#")
                path_part = unquote(path_part)
                dest = f if not path_part else (f.parent / path_part).resolve()
                rel = f.relative_to(ROOT).as_posix()
                if not dest.exists():
                    problems.append(f"{rel}:{n}: missing target {target}")
                    continue
                if anchor and dest.is_file() and dest.suffix == ".md":
                    if unquote(anchor).lower() not in {a.lower() for a in anchors(dest)}:
                        problems.append(f"{rel}:{n}: no anchor #{anchor} in "
                                        f"{dest.relative_to(ROOT).as_posix()}")
    return problems, count


def check_mentions(files: list[Path]) -> tuple[list[str], int]:
    problems: list[str] = []
    count = 0
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in _MENTION.finditer(line):
                mention = m.group(1).rstrip(".")
                if re.match(r"[-./]?[<*{]", line[m.end():]):
                    continue                                  # a pattern, not a path
                if line[:m.start()].endswith("]("):
                    continue                                  # a relative link: check_links
                if not (mention.endswith(_MENTION_SUFFIXES) or (ROOT / mention).suffix == ""):
                    continue
                count += 1
                if not (ROOT / mention).exists():
                    problems.append(f"{rel}:{n}: no such path {mention}")
    return problems, count


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--mentions", action="store_true",
                    help="also check plain path mentions in docs and code comments")
    args = ap.parse_args(argv)

    md = tracked(("*.md",))
    problems, links = check_links(md)
    summary = f"check_links: {len(md)} Markdown files, {links} relative links"
    if args.mentions:
        more, mentions = check_mentions(tracked(_MENTION_FILES))
        problems += more
        summary += f", {mentions} path mentions"
    for p in problems:
        print(p)
    print(f"{summary}, {len(problems)} broken")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
