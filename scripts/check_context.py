"""
scripts/check_context.py
------------------------
Which of the builder's old state attributes have moved to the build context (re-architecture
phase 5, step 3: ``docs/pillars/P-9-engineering/slices/S-470-build-context``).

The table of old attributes, the part each belongs to and its new home (a field of
``BuildContext``, on the builder as ``mb.ctx``, or of ``PassageContext``, passed as
``passage``), and the passage funnel's 11 functions, are held here, as the slice's
``design.md`` ("The trace", "The context") gives them. A part is done when:

- no file under ``generators/``, ``analyzer/``, ``server/``, ``scripts/`` (but this one) or
  ``tests/``, nor ``main.py``, has an attribute node (``x.<old>``) with one of the part's old
  names, nor a ``getattr``, ``setattr``, ``hasattr`` or ``delattr`` naming one in a string
  (bare names are not read: ``geometry`` binds a module as ``_doors``). An alias line in
  ``MeshBuilder.__init__`` (``self.<old> = self.ctx.<field>``) is allowed until task 6;
- each new home is a field of its class (imported);
- for ``passage``: each of the 11 functions has a ``passage`` parameter defaulting to None,
  and every call from one of them, or from ``add_corridor``, to another passes ``passage=``.
  A funnel function is found on ``MeshBuilder``, else as the one top-level ``def`` of its name
  anywhere under ``generators/mesh/`` (step 4 moves them into ``generators/mesh/passage/``).
  The six functions step 4 makes from the funnel's inline code are planned rows: one not made
  yet is listed as such and fails nothing; once made, it is held to the same two rules.

With no part it checks all four and also that ``MeshBuilder.__init__`` sets only the mesh store
and ``ctx``; that no method of ``MeshBuilder`` sets ``self.<name>``, and no code under those
folders sets ``mb.<name>`` (or ``setattr`` on a builder), for another name; that
``generators/mesh/context.py`` imports only the standard library; and that ``NO_PASSAGE``'s
containers are read-only.

The AST reads come first; the repo is imported only for the field checks, so a broken import
shows as one line.

Usage::

    python scripts/check_context.py            # every part and the builder's own attributes:
                                               # exit 0 is the step's "done"
    python scripts/check_context.py passage    # one part: exit 0 when all of it has moved

Exits 1 and names what fails; 2 for a part it doesn't know.
"""

from __future__ import annotations

import ast
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEOMETRY = ROOT / "generators" / "geometry.py"
MESH_DIR = ROOT / "generators" / "mesh"
CONTEXT = MESH_DIR / "context.py"
CONTEXT_MODULE = "generators.mesh.context"
SCAN_DIRS = ("generators", "analyzer", "server", "scripts", "tests")
SCAN_FILES = ("main.py",)
MESH = "MeshBuilder"
BUILD = "BuildContext"
PASSAGE = "PassageContext"

#: Part -> (old attribute, its new home as (class, field)), in the trace's order.
PARTS: dict[str, tuple[tuple[str, tuple[str, str]], ...]] = {
    "handoffs": (
        ("_reveals", (BUILD, "reveals")),
        ("_plane_runs", (BUILD, "plane_runs")),
        ("_breach_rims", (BUILD, "breach_rims")),
    ),
    "memos": (
        ("_mouth_cache", (BUILD, "mouth_cache")),
        ("_grids_key", (BUILD, "grids_key")),
        ("_grids", (BUILD, "grids")),
        ("_covers_key", (BUILD, "covers_key")),
        ("_covers", (BUILD, "covers")),
        ("_halls_key", (BUILD, "halls_key")),
        ("_halls", (BUILD, "halls")),
    ),
    "stairs": (
        ("_fall_of", (BUILD, "fall_of")),
        ("_well_rec", (BUILD, "well_rec")),
        ("_well_last", (BUILD, "well_last")),
        ("_well_measure", (BUILD, "well_measure")),
    ),
    "passage": (
        ("_opening", (PASSAGE, "opening")),
        ("_doors", (PASSAGE, "doors")),
        ("_mouths", (PASSAGE, "mouths")),
        ("_mouths_done", (PASSAGE, "mouths_done")),
        ("_shaft_wall", (PASSAGE, "shaft_wall")),
        ("_cuts", (PASSAGE, "cuts")),
    ),
}

#: A planned row's home: a function phase 5's step 4 makes from the funnel's inline code
#: (S-471, ``design.md`` "The new functions").
PLANNED = "planned"
#: The passage funnel: each function that reads a corridor's values, or calls one that does,
#: with its module when step 3 closed (``geometry`` for a ``MeshBuilder`` method), or
#: :data:`PLANNED`. Only a planned row's home is read: the check finds a function wherever it
#: is (:func:`_funnel_defs`).
PASSAGE_FUNCS: dict[str, str] = {
    "_emit_route": "geometry",
    "_add_leg": "geometry",
    "_leg_mouthed": "geometry",
    "_add_straight_leg": "corridors",
    "_add_rough_leg": "corridors",
    "_add_winding_leg": "corridors",
    "_door_runout": "openings",
    "_door_at": "openings",
    "_add_bridge_leg": "bridges",
    "_add_bridge_span": "bridges",
    "_add_planned_stair": "stairs",
    "seam_route": PLANNED,
    "split_at_seam": PLANNED,
    "split_at_junction": PLANNED,
    "build_stair": PLANNED,
    "close_mouths": PLANNED,
    "flared_mouths": PLANNED,
}
#: Calls from this method to the funnel pass ``passage=`` too: it makes the passage.
MAKER = "add_corridor"

#: What may stay on a builder after the step: its mesh store and the context.
STORE = ("vertices", "polygons", "materials", "_material_index", "_uv_scale")
KEEPS = set(STORE) | {"ctx"}
#: The builder's name in a family module, and the names the check takes for a builder elsewhere.
BUILDER_NAMES = {"mb"}
ATTR_FUNCS = {"getattr", "setattr", "hasattr", "delattr"}

OLD = {old: part for part, rows in PARTS.items() for old, _ in rows}
HOME = {old: home for rows in PARTS.values() for old, home in rows}


def _tree(path: Path) -> ast.Module:
    return ast.parse(path.read_bytes(), filename=str(path))


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def scanned_files() -> list[Path]:
    """Every Python file the check reads, but itself."""
    me = Path(__file__).resolve()
    out = []
    for folder in SCAN_DIRS:
        out += sorted(p for p in (ROOT / folder).rglob("*.py") if p.resolve() != me)
    out += [ROOT / f for f in SCAN_FILES if (ROOT / f).exists()]
    return out


def _attr_call(node: ast.AST) -> str | None:
    """``getattr`` and kin (a bare name, or an attribute such as ``monkeypatch.setattr``)."""
    if not isinstance(node, ast.Call):
        return None
    f = node.func
    name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
    return name if name in ATTR_FUNCS else None


def _string_arg(node: ast.Call) -> str | None:
    """The attribute name a ``getattr``-like call names in a string (its second argument)."""
    if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) \
            and isinstance(node.args[1].value, str):
        return node.args[1].value
    return None


def _is_self_ctx(node: ast.AST, fld: str) -> bool:
    """``self.ctx.<fld>``."""
    return (isinstance(node, ast.Attribute) and node.attr == fld
            and isinstance(node.value, ast.Attribute) and node.value.attr == "ctx"
            and isinstance(node.value.value, ast.Name) and node.value.value.id == "self")


def _mesh_class(tree: ast.Module) -> ast.ClassDef | None:
    return next((n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == MESH), None)


def _method(cls: ast.ClassDef | None, name: str):
    if cls is None:
        return None
    return next((n for n in cls.body
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name),
                None)


def alias_nodes(tree: ast.Module) -> set[int]:
    """The ids of the attribute nodes of the allowed alias lines in ``MeshBuilder.__init__``:
    ``self.<old> = self.ctx.<field>`` with ``<field>`` the old name's ``BuildContext`` home."""
    init = _method(_mesh_class(tree), "__init__")
    out: set[int] = set()
    if init is None:
        return out
    for node in ast.walk(init):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target, value = node.targets[0], node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            target, value = node.target, node.value
        else:
            continue
        if (isinstance(target, ast.Attribute) and target.attr in OLD
                and isinstance(target.value, ast.Name) and target.value.id == "self"
                and HOME[target.attr][0] == BUILD and _is_self_ctx(value, HOME[target.attr][1])):
            out.add(id(target))
    return out


#: A method call on an attribute that changes it in place.
CHANGERS = {"add", "append", "extend", "setdefault", "update", "pop", "clear", "discard",
            "remove", "insert"}


class Use:
    """One read or write of an old attribute; ``how`` names it (``reads _cuts``)."""

    def __init__(self, path: Path, line: int, name: str, how: str) -> None:
        self.path, self.line, self.name, self.how = path, line, name, how

    def __str__(self) -> str:
        return f"{_rel(self.path)}:{self.line}: {self.how}"


def _how(node: ast.Attribute, parents: dict[int, ast.AST]) -> str:
    """``sets``, ``changes`` (in place: an item set, or a call such as ``.add``) or ``reads``."""
    if isinstance(node.ctx, (ast.Store, ast.Del)):
        return "sets"
    up = parents.get(id(node))
    if isinstance(up, ast.Subscript) and up.value is node \
            and isinstance(up.ctx, (ast.Store, ast.Del)):
        return "changes"
    if isinstance(up, ast.Attribute) and up.value is node and up.attr in CHANGERS \
            and isinstance(parents.get(id(up)), ast.Call):
        return "changes"
    return "reads"


class Reader:
    """The AST reads of every scanned file, each parsed once."""

    def __init__(self) -> None:
        self.trees: dict[Path, ast.Module] = {}
        self._uses: list[Use] | None = None

    def tree(self, path: Path) -> ast.Module:
        if path not in self.trees:
            self.trees[path] = _tree(path)
        return self.trees[path]

    def uses(self) -> list[Use]:
        """Every use of an old name, but the allowed alias lines, in file and line order."""
        if self._uses is None:
            out = []
            for path in scanned_files():
                tree = self.tree(path)
                allowed = alias_nodes(tree) if path == GEOMETRY else set()
                parents = {id(c): n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
                for node in ast.walk(tree):
                    if isinstance(node, ast.Attribute) and node.attr in OLD:
                        if id(node) in allowed:
                            continue
                        how = f"{_how(node, parents)} {node.attr}"
                        out.append(Use(path, node.lineno, node.attr, how))
                    else:
                        fn = _attr_call(node)
                        name = _string_arg(node) if fn else None
                        if name in OLD:
                            out.append(Use(path, node.lineno, name, f"{fn}(..., {name!r})"))
            out.sort(key=lambda u: (_rel(u.path), u.line, u.how))
            self._uses = out
        return self._uses


Found = tuple[Path, ast.FunctionDef]


def _find_def(reader: Reader, name: str) -> tuple[Found | None, list[str]]:
    """A function's ``def``: ``MeshBuilder``'s, else the one top-level ``def`` of that name
    under ``generators/mesh/`` (any depth). Also the places, when there is more than one."""
    method = _method(_mesh_class(reader.tree(GEOMETRY)), name)
    if method is not None:
        return (GEOMETRY, method), []
    found = []
    for path in sorted(MESH_DIR.rglob("*.py")):
        found += [(path, n) for n in reader.tree(path).body
                  if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(found) == 1:
        return found[0], []
    return None, [f"{_rel(p)}:{n.lineno}" for p, n in found]


def _funnel_defs(reader: Reader) -> dict[str, tuple[Found | None, list[str]]]:
    """Each funnel function's ``def`` and where it is (:func:`_find_def`)."""
    return {name: _find_def(reader, name) for name in PASSAGE_FUNCS}


def _passage_param(fn: ast.FunctionDef) -> bool:
    """``fn`` has a parameter ``passage`` defaulting to None."""
    args = fn.args
    pos = args.posonlyargs + args.args
    defaults = dict(zip([a.arg for a in pos][len(pos) - len(args.defaults):], args.defaults))
    defaults.update({a.arg: d for a, d in zip(args.kwonlyargs, args.kw_defaults) if d is not None})
    d = defaults.get("passage")
    return isinstance(d, ast.Constant) and d.value is None


def unmade(reader: Reader) -> list[str]:
    """The planned rows not made yet."""
    return [name for name, (found, places) in _funnel_defs(reader).items()
            if PASSAGE_FUNCS[name] == PLANNED and found is None and not places]


def funnel_problems(reader: Reader) -> tuple[list[str], list[str]]:
    """(functions with no ``passage=None`` parameter, funnel calls that don't pass ``passage=``).
    A planned row not made yet is in neither."""
    defs = _funnel_defs(reader)
    params = []
    for name, (found, places) in defs.items():
        if found is None and places:
            params.append(f"{name}: a def in {len(places)} places ({', '.join(places)})")
        elif found is None and PASSAGE_FUNCS[name] != PLANNED:
            params.append(f"{name}: not found on {MESH} nor under generators/mesh/")
        elif found is not None and not _passage_param(found[1]):
            params.append(f"{name} ({_rel(found[0])}:{found[1].lineno})")
    callers = {name: found for name, (found, _) in defs.items()}
    maker, places = _find_def(reader, MAKER)
    if maker is None and places:
        params.append(f"{MAKER}: a def in {len(places)} places ({', '.join(places)})")
    callers[MAKER] = maker
    calls = []
    for caller, found in callers.items():
        if found is None:
            continue
        where, fn = _rel(found[0]), found[1]
        for node in ast.walk(fn):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            callee = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) \
                else None
            if callee in PASSAGE_FUNCS and not any(k.arg == "passage" for k in node.keywords):
                calls.append(f"{where}:{node.lineno}: {caller} calls {callee}")
    calls.sort(key=lambda s: (s.split(":")[0], int(s.split(":")[1])))
    return params, calls


def field_problems(parts: list[str]) -> list[str]:
    """One line for each new home that isn't a field of its class (imported)."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    try:
        ctx = importlib.import_module(CONTEXT_MODULE)
    except Exception as exc:  # one clear line, not a traceback
        return [f"import {CONTEXT_MODULE} failed: {type(exc).__name__}: {exc}"]
    import dataclasses
    out = []
    for part in parts:
        for old, (cls_name, fld) in PARTS[part]:
            cls = getattr(ctx, cls_name, None)
            if cls is None or not dataclasses.is_dataclass(cls):
                out.append(f"{old}: {CONTEXT_MODULE}.{cls_name} is not a dataclass")
            elif fld not in {f.name for f in dataclasses.fields(cls)}:
                out.append(f"{old}: {cls_name} has no field {fld}")
    return out


def part_problems(part: str, reader: Reader) -> list[str]:
    """One line for each use of the part's old names, each missing field and, for ``passage``,
    each funnel function and call that doesn't take or pass the passage."""
    names = {old for old, _ in PARTS[part]}
    lines = [str(u) for u in reader.uses() if u.name in names]
    if part == "passage":
        params, calls = funnel_problems(reader)
        lines += [f"no passage=None parameter: {p}" for p in params]
        lines += [f"passes no passage=: {c}" for c in calls]
    return lines + field_problems([part])


def _builder_names(tree: ast.Module) -> set[str]:
    """``mb`` and every name the file binds to a ``MeshBuilder(...)`` call."""
    out = set(BUILDER_NAMES)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and isinstance(node.value, ast.Call):
            f = node.value.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) \
                else None
            if name == MESH:
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                out |= {t.id for t in targets if isinstance(t, ast.Name)}
    return out


def builder_problems(reader: Reader) -> list[str]:
    """What sets an attribute on a builder beyond its store and ``ctx``: in
    ``MeshBuilder.__init__`` any other name (the aliases too); elsewhere a name that is not one
    of the old ones, which the parts report."""
    out = []
    cls = _mesh_class(reader.tree(GEOMETRY))
    init = _method(cls, "__init__")
    if init is not None:
        sets = []
        for node in ast.walk(init):
            if (isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store)
                    and isinstance(node.value, ast.Name) and node.value.id == "self"
                    and node.attr not in KEEPS):
                sets.append(node.attr)
        if sets:
            out.append(f"MeshBuilder.__init__ sets more than the store and ctx: "
                       f"{', '.join(sets)}")
        made = {node.attr for node in ast.walk(init)
                if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store)
                and isinstance(node.value, ast.Name) and node.value.id == "self"}
        missing = [n for n in ("ctx",) + STORE if n not in made]
        if missing:
            out.append(f"MeshBuilder.__init__ doesn't set {', '.join(missing)}")
    for fn in (cls.body if cls is not None else []):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.name == "__init__":
            continue
        for node in ast.walk(fn):
            if (isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del))
                    and isinstance(node.value, ast.Name) and node.value.id == "self"
                    and node.attr not in KEEPS and node.attr not in OLD):
                out.append(f"generators/geometry.py:{node.lineno}: MeshBuilder.{fn.name} "
                           f"sets self.{node.attr}")
    for path in scanned_files():
        tree = reader.tree(path)
        names = _builder_names(tree)
        for node in ast.walk(tree):
            if (isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del))
                    and isinstance(node.value, ast.Name) and node.value.id in names
                    and node.attr not in KEEPS and node.attr not in OLD):
                out.append(f"{_rel(path)}:{node.lineno}: sets {node.value.id}.{node.attr}")
            elif _attr_call(node) in ("setattr", "delattr") and node.args \
                    and isinstance(node.args[0], ast.Name) and node.args[0].id in names:
                name = _string_arg(node)
                if name not in KEEPS and name not in OLD:
                    out.append(f"{_rel(path)}:{node.lineno}: {_attr_call(node)} on "
                               f"{node.args[0].id}, {name!r}")
    return out


def import_problems() -> list[str]:
    """Each import of ``generators/mesh/context.py`` outside the standard library."""
    if not CONTEXT.exists():
        return [f"{_rel(CONTEXT)} does not exist"]
    out = []
    std = set(sys.stdlib_module_names) | {"__future__"}
    for node in ast.walk(_tree(CONTEXT)):
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            mods = [node.module or ""] if not node.level else ["." * node.level + (node.module or "")]
        else:
            continue
        for mod in mods:
            if mod.startswith(".") or mod.split(".")[0] not in std:
                out.append(f"{_rel(CONTEXT)}:{node.lineno} imports {mod}, not the standard library")
    return out


def no_passage_problems() -> list[str]:
    """Each container of ``NO_PASSAGE`` that a write could change."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    try:
        ctx = importlib.import_module(CONTEXT_MODULE)
    except Exception as exc:
        return [f"import {CONTEXT_MODULE} failed: {type(exc).__name__}: {exc}"]
    import dataclasses
    from types import MappingProxyType
    np = getattr(ctx, "NO_PASSAGE", None)
    if np is None or not dataclasses.is_dataclass(np):
        return [f"{CONTEXT_MODULE}.NO_PASSAGE is not a PassageContext"]
    out = []
    for f in dataclasses.fields(np):
        value = getattr(np, f.name)
        if not isinstance(value, (type(None), tuple, frozenset, MappingProxyType, str, int, float)):
            out.append(f"NO_PASSAGE.{f.name} is a {type(value).__name__}, which a write can change")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    reader = Reader()
    if args:
        unknown = [a for a in args if a not in PARTS]
        if unknown:
            print(f"unknown part {', '.join(unknown)}; the parts are {', '.join(PARTS)}",
                  file=sys.stderr)
            return 2
        bad = 0
        for part in args:
            problems = part_problems(part, reader)
            bad += len(problems)
            names = {old for old, _ in PARTS[part]}
            left = sorted({u.name for u in reader.uses() if u.name in names},
                          key=[o for o, _ in PARTS[part]].index)
            total = len(PARTS[part])
            print(f"{part}: {total - len(left)} of {total} old names gone"
                  + (f"; left: {', '.join(left)}" if left else ""))
            planned = unmade(reader) if part == "passage" else []
            if planned:
                print(f"    planned, not made yet ({len(planned)}): {', '.join(planned)}")
            for line in problems:
                print(f"    {line}")
        return 1 if bad else 0
    left_total = 0
    total = 0
    for part, rows in PARTS.items():
        total += len(rows)
        used = {u.name for u in reader.uses()}
        left = [old for old, _ in rows if old in used]
        left_total += len(left)
        if left:
            print(f"{part} ({len(left)} of {len(rows)} left): {', '.join(left)}")
    params, calls = funnel_problems(reader)
    others = field_problems(list(PARTS))
    planned = unmade(reader)
    if planned:
        print(f"planned, not made yet ({len(planned)}): {', '.join(planned)}")
    if params:
        others.append(f"{len(params)} of {len(PASSAGE_FUNCS) - len(planned)} funnel functions "
                      f"take no passage=None: {', '.join(p.split(' ')[0] for p in params)}")
    if calls:
        others.append(f"{len(calls)} funnel calls pass no passage=")
    others += builder_problems(reader) + import_problems() + no_passage_problems()
    for line in others:
        print(line)
    print(f"{total - left_total} of {total} old names gone; {len(others)} other problem(s)")
    return 1 if left_total or others else 0


if __name__ == "__main__":
    sys.exit(main())
