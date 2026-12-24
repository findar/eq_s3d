"""
scripts/check_parts.py
----------------------
Check every import between the repo's modules against the part map,
``scripts/parts.toml`` (``docs/REARCHITECTURE.md``, "Target shape"): each module
is in one part, and a part may import only itself and the parts its
``may_import`` names. Reads the source only; imports nothing from the repo.

Today's breaks are recorded in the map, as ``module -> module`` lines. The list
may only shrink, so all of these fail:

- a module in no part, in two parts, or in the map but not on disk;
- a folder of modules that is neither in the map's ``folders`` nor in its ``outside``;
- an import that breaks the table and isn't recorded;
- a recorded line that no longer breaks the table (delete it, or run ``--write``).

It also fails on a shipped theme's name written into code (phase 4d, step 7): a string
constant, in a module of the map's ``folders`` or in a file ``theme_also`` names, whose whole
value is a theme's name, or names and nothing else between spaces and commas. The names are
the file names of the folder the map's ``theme_files`` names; no theme file is read. A
docstring, any other string that is a statement of its own, a comment and a name inside
longer text are not such a constant. A constant that equals a theme's name and is the name of
something else (a room type, a style profile, a word a person types) is recorded in the map
as a ``[[theme_names]]`` table, with how many there are in the module and what the name is
there. That list is written by hand: one more than recorded fails, one fewer fails, a table
with no ``what`` fails, and no flag of this script writes it. A map with no ``theme_files``
gets no theme check.

An import inside a function or under ``TYPE_CHECKING`` counts like any other.
``from . import x`` counts as an import of ``x`` when ``x`` is a module, and of
the package when it is a name the package defines. Not seen: modules named in
strings (``rule_registry`` loads every module that declares a rule family), and
the package files Python runs on the way to a submodule.

Usage::

    python scripts/check_parts.py                # check; exits 1 on a problem
    python scripts/check_parts.py --list         # and list the recorded violations
    python scripts/check_parts.py --write        # drop lines that no longer happen; never adds
    python scripts/check_parts.py --record-new   # also ADD the new violations: a deliberate act
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
import tomllib
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "scripts" / "parts.toml"

Edge = Tuple[str, str]
Named = Tuple[str, str]   # (module, a theme's name)

# --write rewrites the file from this line down.
MARKER = "# ==== Recorded violations"


def find_modules(root: Path, folders: List[str]) -> Dict[str, Path]:
    """Dotted name -> file for every module under ``folders``; a package is its ``__init__``."""
    out: Dict[str, Path] = {}
    for folder in folders:
        for path in sorted((root / folder).rglob("*.py")):
            parts = path.relative_to(root).with_suffix("").parts
            out[".".join(parts[:-1] if parts[-1] == "__init__" else parts)] = path
    return out


def _resolve(name: str, modules: Dict[str, Path]) -> str:
    """The longest leading part of ``name`` that is a module of ours, or ''."""
    while name and name not in modules:
        name = name.rpartition(".")[0]
    return name


def imports_of(module: str, modules: Dict[str, Path]) -> Set[str]:
    """Our modules that ``module`` imports, anywhere in its source."""
    path = modules[module]
    package = module if path.name == "__init__.py" else module.rpartition(".")[0]
    names: List[str] = []
    for node in ast.walk(ast.parse(path.read_bytes(), filename=str(path))):
        if isinstance(node, ast.Import):
            names += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                up = package.split(".")
                up = up[:len(up) - (node.level - 1)]
                base = ".".join(up + ([base] if base else []))
            names += [f"{base}.{a.name}" for a in node.names]
    return {t for t in (_resolve(n, modules) for n in names) if t and t != module}


def theme_constants(path: Path, themes: Set[str]) -> Dict[str, List[int]]:
    """Theme name -> the lines of ``path``'s string constants that are that name.

    A constant counts when its whole value is a theme's name, or when its value split on
    spaces and commas is themes' names and nothing else (``"a b".split()`` is a list of themes
    too). A string that is a statement of its own (a docstring, a note under an assignment)
    is skipped; a comment is no constant; a name inside longer text does not count. The
    pieces of an f-string are constants like any other."""
    tree = ast.parse(path.read_bytes(), filename=str(path))
    statements = {id(node.value) for node in ast.walk(tree)
                  if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)}
    out: Dict[str, List[int]] = {}
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Constant) and isinstance(node.value, str)) or id(node) in statements:
            continue
        words = [w for w in re.split(r"[\s,]+", node.value) if w]
        if words and all(w in themes for w in words):
            for word in words:
                out.setdefault(word, []).append(node.lineno)
    return {name: sorted(lines) for name, lines in out.items()}


@dataclass
class Report:
    problems: List[str] = field(default_factory=list)   # faults in the map itself
    modules: Dict[str, str] = field(default_factory=dict)   # module -> part
    violations: Set[Edge] = field(default_factory=set)   # what the code does now
    recorded: Set[Edge] = field(default_factory=set)
    themes: Optional[Set[str]] = None   # the names looked for; None: the map asks for no theme check
    files: Dict[str, str] = field(default_factory=dict)   # module -> its file, as the map's root sees it
    names: Dict[Named, List[int]] = field(default_factory=dict)   # what the code holds now: the lines
    recorded_names: Dict[Named, Tuple[int, str]] = field(default_factory=dict)   # (count, what)

    @property
    def new_names(self) -> List[Named]:
        """More constants than recorded (none recorded is 0)."""
        return sorted(k for k, lines in self.names.items()
                      if len(lines) > self.recorded_names.get(k, (0, ""))[0])

    @property
    def gone_names(self) -> List[Named]:
        """Fewer constants than recorded."""
        return sorted(k for k, (count, _) in self.recorded_names.items()
                      if len(self.names.get(k, [])) < count)

    def where(self, key: Named) -> str:
        lines = self.names.get(key, [])
        at = f" line{'s' if len(lines) != 1 else ''} {', '.join(map(str, lines))}" if lines else ""
        return f"{self.files.get(key[0], key[0])}{at}"

    @property
    def new(self) -> List[Edge]:
        return sorted(self.violations - self.recorded)

    @property
    def gone(self) -> List[Edge]:
        return sorted(self.recorded - self.violations)

    @property
    def ok(self) -> bool:
        return not (self.problems or self.new or self.gone or self.new_names or self.gone_names)

    def group(self, edge: Edge) -> str:
        return " -> ".join(self.modules.get(m, "?") for m in edge)


def check(root: Path, map_file: Path) -> Report:
    data = tomllib.loads(map_file.read_text(encoding="utf-8"))
    report = Report()
    allowed: Dict[str, Set[str]] = {}
    for part, table in data["parts"].items():
        for name in table["may_import"]:
            if name not in allowed:
                report.problems.append(f"part {part} may import {name!r}, which is not a part above it")
        allowed[part] = {part, *table["may_import"]}
        for module in table.get("modules", []):
            if module in report.modules:
                report.problems.append(f"{module} is listed twice ({report.modules[module]} and {part})")
            report.modules[module] = part

    known = {*data["folders"], *data.get("outside", [])}
    for folder in sorted({p.parent.name for p in root.glob("*/*.py")} - known):
        report.problems.append(f"{folder}/ holds modules but is not in {map_file.name}: add it to "
                               "`folders`, or to `outside` if no part may import it")
    modules = find_modules(root, data["folders"])
    for module in sorted(modules.keys() - report.modules.keys()):
        report.problems.append(f"{module} has no part; add it to {map_file.name}")
    for module in sorted(report.modules.keys() - modules.keys()):
        report.problems.append(f"{module} is in the map but not on disk; delete its line")

    for module in modules.keys() & report.modules.keys():
        for target in imports_of(module, modules) & report.modules.keys():
            if report.modules[target] not in allowed[report.modules[module]]:
                report.violations.add((module, target))

    for line in data["violations"]:
        source, _, target = line.partition(" -> ")
        if (source, target) in report.recorded:
            report.problems.append(f"violation recorded twice: {line}")
        report.recorded.add((source, target))
    if "theme_files" in data:
        _check_theme_names(root, map_file, data, modules, report)
    return report


def _check_theme_names(root: Path, map_file: Path, data: dict, modules: Dict[str, Path],
                       report: Report) -> None:
    """Fill the report's theme side: the names, what the code holds, what the map records."""
    folder = root / data["theme_files"]
    report.themes = {p.stem for p in folder.glob("*.toml")}   # the files' names; none is read
    if not report.themes:
        report.problems.append(f"theme_files = {data['theme_files']!r} holds no theme file")
    read = dict(modules)
    for rel in data.get("theme_also", []):
        path = root / rel
        if not path.is_file():
            report.problems.append(f"theme_also names {rel!r}, which is not on disk")
            continue
        read[".".join(Path(rel).with_suffix("").parts)] = path
    for module, path in read.items():
        report.files[module] = path.relative_to(root).as_posix()
        for name, lines in theme_constants(path, report.themes).items():
            report.names[(module, name)] = lines

    for i, table in enumerate(data.get("theme_names", [])):
        module, name, count, what = (table.get(k) for k in ("module", "name", "count", "what"))
        label = f"[[theme_names]] table {i + 1} ({module} {name!r})"
        if not (isinstance(module, str) and isinstance(name, str)):
            report.problems.append(f"{label} needs a `module` and a `name`")
            continue
        if (module, name) in report.recorded_names:
            report.problems.append(f"{label} is recorded twice")
            continue
        if not (isinstance(count, int) and not isinstance(count, bool) and count > 0):
            report.problems.append(f"{label} needs a `count` of 1 or more; a name that went has no table")
            count = 0
        if not (isinstance(what, str) and what.strip()):
            report.problems.append(f"{label} has no `what`: a recorded name says what it is there "
                                   "(a room type, a style profile, a word a person types)")
            what = ""
        if module not in read:
            report.problems.append(f"{label}: {module} is not a module the check reads; delete its table")
        if name not in report.themes:
            report.problems.append(f"{label}: {name!r} is no theme's name in {data['theme_files']}/; "
                                   "delete its table")
        report.recorded_names[(module, name)] = (count, what)


def write_violations(map_file: Path, report: Report, edges: Set[Edge]) -> None:
    """Rewrite the recorded list, grouped by part pair; the rest of the file is kept."""
    text = map_file.read_text(encoding="utf-8")
    at = text.index(MARKER)
    header = []
    for line in text[at:].splitlines():
        if not line.startswith("#"):
            break
        header.append(line)
    out = [*header, "violations = ["]
    groups: Dict[str, List[Edge]] = {}
    for edge in sorted(edges):
        groups.setdefault(report.group(edge), []).append(edge)
    for name in sorted(groups):
        out.append(f"    # {name}")
        out += [f'    "{a} -> {b}",' for a, b in groups[name]]
    out.append("]")
    rest = text[at:].split("\n]\n", 1)[1] if "\n]\n" in text[at:] else ""
    map_file.write_text(text[:at] + "\n".join(out) + "\n" + rest, encoding="utf-8", newline="\n")


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="list the recorded violations")
    ap.add_argument("--write", action="store_true", help="drop recorded lines that no longer happen")
    ap.add_argument("--record-new", action="store_true", help="also add the new violations")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    ap.add_argument("--map", type=Path, default=MAP, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    report = check(args.root, args.map)
    if args.write or args.record_new:
        keep = report.recorded & report.violations
        if args.record_new:
            keep = report.violations
        if keep != report.recorded:
            write_violations(args.map, report, keep)
            print(f"{args.map.name}: {len(report.recorded - keep)} lines dropped, "
                  f"{len(keep - report.recorded)} added")
        report = check(args.root, args.map)

    for problem in report.problems:
        print(f"MAP   {problem}")
    for edge in report.new:
        print(f"NEW   {' -> '.join(edge)}  ({report.group(edge)} is not allowed)")
    for edge in report.gone:
        print(f"GONE  {' -> '.join(edge)}  no longer breaks the table: delete its line in "
              f"{args.map.name}, or run --write")

    if args.list:
        for edge in sorted(report.recorded, key=lambda e: (report.group(e), e)):
            print(f"{report.group(edge)}:  {' -> '.join(edge)}")
    counts = Counter(report.modules.values())
    print(f"{len(report.modules)} modules: " + ", ".join(f"{p} {n}" for p, n in counts.items()))
    print(f"{len(report.recorded)} recorded violations:")
    for name, n in Counter(map(report.group, report.recorded)).most_common():
        print(f"  {n:4d}  {name}")
    theme_part = ""
    if report.themes is not None:
        _print_theme_names(report, args.map.name, args.list)
        theme_part = (f", {len(report.new_names)} theme names not recorded, "
                      f"{len(report.gone_names)} recorded ones gone")
    if not report.ok:
        print(f"FAILED: {len(report.problems)} map problems, {len(report.new)} new violations, "
              f"{len(report.gone)} recorded ones gone{theme_part}")
        return 1
    return 0


def _print_theme_names(report: Report, map_name: str, listed: bool) -> None:
    """The theme lines, after the import check's own."""
    for key in report.new_names:
        module, name = key
        held, count = len(report.names[key]), report.recorded_names.get(key, (0, ""))[0]
        fix = (f"raise its count in {map_name}" if key in report.recorded_names else
               f"add a [[theme_names]] table to {map_name} that says what it is")
        print(f"NAME  {module} holds the theme name {name!r} {held} times, {count} recorded "
              f"({report.where(key)}): take the name out (ask the theme's file what the theme has), "
              f"or, if it is the name of something else there, {fix}")
    for key in report.gone_names:
        module, name = key
        held, count = len(report.names.get(key, [])), report.recorded_names[key][0]
        print(f"GONE  {module} holds the theme name {name!r} {held} times, {count} recorded "
              f"({report.where(key)}): lower its count in {map_name}, or delete its table")
    if listed:
        for key, (count, what) in sorted(report.recorded_names.items()):
            print(f"theme name {key[1]!r} in {key[0]}: {count} recorded ({report.where(key)}): {what}")
    tables = report.recorded_names
    under = [k for k in tables if k[0].split(".")[0] == "generators"]
    print(f"{len(report.themes)} theme names looked for; {len(tables)} recorded names "
          f"({sum(c for c, _ in tables.values())} constants), {len(under)} of them "
          f"({sum(tables[k][0] for k in under)} constants) under generators/")


if __name__ == "__main__":
    sys.exit(main())
