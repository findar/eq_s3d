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
import sys
import tomllib
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "scripts" / "parts.toml"

Edge = Tuple[str, str]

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


@dataclass
class Report:
    problems: List[str] = field(default_factory=list)   # faults in the map itself
    modules: Dict[str, str] = field(default_factory=dict)   # module -> part
    violations: Set[Edge] = field(default_factory=set)   # what the code does now
    recorded: Set[Edge] = field(default_factory=set)

    @property
    def new(self) -> List[Edge]:
        return sorted(self.violations - self.recorded)

    @property
    def gone(self) -> List[Edge]:
        return sorted(self.recorded - self.violations)

    @property
    def ok(self) -> bool:
        return not (self.problems or self.new or self.gone)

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
    return report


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
    if not report.ok:
        print(f"FAILED: {len(report.problems)} map problems, {len(report.new)} new violations, "
              f"{len(report.gone)} recorded ones gone")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
