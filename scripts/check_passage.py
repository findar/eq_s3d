"""
scripts/check_passage.py
------------------------
Which of a passage's parts are in their module under ``generators/mesh/passage/``, and whether
the funnel holds any part's code (re-architecture phase 5, step 4:
``docs/pillars/P-9-engineering/slices/S-471-passage-parts``).

The table of parts is held here, as the slice's ``design.md`` ("The layout") gives it: each
part's module and role, the functions that move into it (``MeshBuilder`` members, and the
module-level helpers that move with them), the functions made from the funnel's inline code,
and what the funnel calls of it. A part is in place when:

- each of its functions has one top-level ``def`` (or ``class``), in
  ``generators/mesh/passage/<module>.py``, and none of that name is left in
  ``generators/geometry.py`` (at its top or in ``MeshBuilder``'s body) or in another module
  under ``generators/mesh/`` (AST reads);
- every ``MeshBuilder`` attribute of that name is that module's function (a ``staticmethod``
  unwrapped; imported and compared), and each name that is a ``MeshBuilder`` member at the
  step's start still is one.

``route`` (the funnel) is also held to **the funnel rule**, on ``add_corridor``, ``_emit_route``
and ``_add_leg`` wherever they are defined (on ``MeshBuilder`` until task 13): every call names
a function in :data:`ALLOWED` or one defined inside it (``look``, ``at``); no attribute in
:data:`NO_TOUCH` is read, nor ``polygons`` but as ``len(mb.polygons)``; and no field of
``passage`` is read.

With no part it checks every part and also that ``mesh/corridors.py`` and ``mesh/openings.py``
are gone, that each module in the package imports at load only the standard library,
``typing``, ``..context`` and (``route.py``) its siblings (an ``if TYPE_CHECKING:`` block does
not run at load), and that ``MeshBuilder``'s body defines only the store's eight methods.

The AST reads come first; the repo is imported only for the alias comparison, so a broken import
shows as one line.

Usage::

    python scripts/check_passage.py            # every part, the funnel rule and the package:
                                               # exit 0 is the step's "done"
    python scripts/check_passage.py straight   # one part: exit 0 when all of it is in place

Exits 1 and names what fails; 2 for a part it doesn't know.
"""

from __future__ import annotations

import ast
import importlib
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEOMETRY = ROOT / "generators" / "geometry.py"
MESH_DIR = ROOT / "generators" / "mesh"
PACKAGE = MESH_DIR / "passage"
PACKAGE_MODULE = "generators.mesh.passage"
MESH = "MeshBuilder"
#: The family modules the step empties and deletes (task 14).
OLD_MODULES = (MESH_DIR / "corridors.py", MESH_DIR / "openings.py")


@dataclass(frozen=True)
class Part:
    module: str                     # its module in ``generators/mesh/passage/``
    role: str
    moves: tuple[str, ...]          # ``MeshBuilder`` members that move in (each keeps its alias)
    helpers: tuple[str, ...]        # module-level helpers that move with them (no alias)
    made: tuple[str, ...]           # made from the funnel's inline code (no alias)
    calls: tuple[str, ...]          # what the funnel calls of it


#: Part -> its row of ``design.md``'s layout table, in its order.
PARTS: dict[str, Part] = {
    "route": Part("route", "the funnel", ("add_corridor", "_emit_route", "_add_leg"), (), (), ()),
    "straight": Part("straight", "straight leg, ramped or stepped (body)",
                     ("_add_straight_leg", "_seg_quad", "_add_ramp_corridor",
                      "_add_stepped_corridor"), (), (), ("_add_straight_leg",)),
    "rough": Part("rough", "rough leg (body)", ("_add_rough_leg",), ("_two_anchor_runs",), (),
                  ("_add_rough_leg",)),
    "winding": Part("winding", "winding leg or route (body)", ("_add_winding_leg",), (), (),
                    ("_add_winding_leg",)),
    "stair": Part("stair", "planned stair (body)", ("_add_planned_stair", "_shaft_water"), (),
                  ("build_stair",), ("_shaft_water", "build_stair")),
    "ladder": Part("ladder", "ladder leg (body; its mesh stays in ladders.py)", ("_ladder_leg",),
                   (), (), ("_ladder_leg",)),
    "bridge": Part("bridge", "Bridge leg (body)",
                   ("_add_bridge_leg", "_add_bridge_span", "_facing_quad", "_bridged_wall"), (),
                   (), ("_bridged_wall", "_add_bridge_leg")),
    "bends": Part("bends", "bend squares (the route's)",
                  ("_add_corner_fill", "_add_corner_walls", "_add_bend_wall"), (), (),
                  ("_add_corner_fill", "_add_corner_walls")),
    "seam": Part("seam", "Seam (per leg)", ("_seam",), (), ("seam_route", "split_at_seam"),
                 ("_seam", "seam_route", "split_at_seam")),
    "junction": Part("junction", "junction (between passages)",
                     ("_junctions", "_junction_cuts", "add_junction"), (), ("split_at_junction",),
                     ("_junction_cuts", "split_at_junction", "_junctions", "add_junction")),
    "mouth": Part("mouth", "mouth (per end)",
                  ("_corridor_mouths", "_room_mouths", "_room_flares", "_flared_door",
                   "_close_mouth", "_leg_mouthed"), (), ("close_mouths", "flared_mouths"),
                  ("_corridor_mouths", "_leg_mouthed", "close_mouths", "flared_mouths")),
    "door_ends": Part("door_ends", "the doors' planes (per end)",
                      ("_door_runout", "_door_at", "_trim_door_ends", "_trim_at_door"), (), (),
                      ("_trim_door_ends",)),
    "corners": Part("corners", "a rock passage's cut top corners (per end, and along long edges)",
                    (), (), ("cut_corners", "keep_roof_picture"),
                    ("cut_corners", "keep_roof_picture")),
    "reveal": Part("reveal", "a framed door's reveal (per end)", ("_wrap_reveals",), (), (),
                   ("_wrap_reveals",)),
    "opening": Part("opening", "frame or breach (per end)",
                    ("_add_opening", "_trim_breach_head", "_add_breach_rim", "add_breach_break",
                     "_wall_beside", "_break_wall", "_put_tri", "_add_broken_piece",
                     "_add_breach_spill"),
                    ("_ring_triangles", "_det3", "_clip_half", "_tri_normal", "_RimStrip",
                     "_unit", "_cross", "_dot"),
                    ("opening_jambs",), ("opening_jambs", "_trim_breach_head", "_add_opening")),
    "hidden": Part("hidden", "hidden wall (per end)", ("add_hidden_wall",), (), (), ()),
    "frames": Part("frames", "a long passage's frames (over its length)",
                   ("_add_passage_frames",), (), (), ("_add_passage_frames",)),
    "end_wall": Part("end_wall", "the entryway's dead end (per end)", ("add_end_wall",), (), (),
                     ()),
}

#: The funnel's three functions.
FUNNEL = PARTS["route"].moves
#: The shared planners, the other families' passes and the builder's own calls the funnel may make.
PLANNERS = ("corridor_route", "_room_rects", "bridge_layout", "winding_legs", "tunnel_for",
            "built_line", "angled", "_door_planes", "_waypoint_zs", "_seam_leg", "_leg_ends",
            "_bend_square", "build_leg",                    # ladders.build_leg
            "_lay_corridor_grid", "_lay_door_sills", "_cover_hall",     # the floors' passes
            "_add_corridor_flood",                                      # the liquids' pass
            "_rail_look", "_bridge_rails",                              # the rails' passes
            "passage_frames",     # shapes.passage_frames: where the frames stand
            "drop_end",     # shapes.doors: a pure reader of which end of a drop is the lower one
            "material_id", "PassageContext")
BUILTINS = ("len", "list", "set", "range", "abs", "bool", "getattr")
#: Every function the funnel may call (beside one defined inside it).
ALLOWED = frozenset(FUNNEL + PLANNERS + BUILTINS
                    + tuple(n for part in PARTS.values() for n in part.calls))
#: The builder's store and primitives, which the funnel never touches.
NO_TOUCH = ("vertices", "add_quad", "_add_face", "_uv_scale")
#: What ``MeshBuilder``'s body defines once the step is done: the store's eight.
STORE = ("__init__", "material_id", "add_quad", "_add_face", "_faces_up", "_edge_cut",
         "_close_cuts", "to_ter")


def _tree(path: Path) -> ast.Module:
    return ast.parse(path.read_bytes(), filename=str(path))


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _names(part: Part) -> tuple[str, ...]:
    return part.moves + part.helpers + part.made


def _mesh_class(tree: ast.Module) -> ast.ClassDef | None:
    return next((n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == MESH), None)


DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


class Reader:
    """Where each name is defined: ``geometry.py``'s top and ``MeshBuilder``'s body, and the top
    of every module under ``generators/mesh/``; each file parsed once."""

    def __init__(self) -> None:
        self.trees: dict[Path, ast.Module] = {}
        self._where: dict[str, list[tuple[Path, int, bool]]] | None = None

    def tree(self, path: Path) -> ast.Module:
        if path not in self.trees:
            self.trees[path] = _tree(path)
        return self.trees[path]

    def where(self) -> dict[str, list[tuple[Path, int, bool]]]:
        """name -> each (file, line, on ``MeshBuilder``) defining it."""
        if self._where is None:
            out: dict[str, list[tuple[Path, int, bool]]] = {}
            geo = self.tree(GEOMETRY)
            for node in geo.body:
                if isinstance(node, DEFS):
                    out.setdefault(node.name, []).append((GEOMETRY, node.lineno, False))
            cls = _mesh_class(geo)
            for node in (cls.body if cls is not None else []):
                if isinstance(node, DEFS):
                    out.setdefault(node.name, []).append((GEOMETRY, node.lineno, True))
            for path in sorted(MESH_DIR.rglob("*.py")):
                for node in self.tree(path).body:
                    if isinstance(node, DEFS):
                        out.setdefault(node.name, []).append((path, node.lineno, False))
            self._where = out
        return self._where

    def mesh_body(self) -> list[str]:
        cls = _mesh_class(self.tree(GEOMETRY))
        return [n.name for n in (cls.body if cls is not None else [])
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]

    def funnel_def(self, name: str) -> tuple[Path, ast.FunctionDef] | None:
        """A funnel function's ``def``: on ``MeshBuilder``, else the one top-level ``def`` of
        that name under ``generators/mesh/``."""
        cls = _mesh_class(self.tree(GEOMETRY))
        for node in (cls.body if cls is not None else []):
            if isinstance(node, ast.FunctionDef) and node.name == name:
                return GEOMETRY, node
        found = [(p, line) for p, line, on in self.where().get(name, []) if p != GEOMETRY]
        if len(found) != 1:
            return None
        path = found[0][0]
        fn = next(n for n in self.tree(path).body
                  if isinstance(n, ast.FunctionDef) and n.name == name)
        return path, fn


def _place(path: Path, line: int, on_class: bool) -> str:
    return f"{_rel(path)}:{line}" + (f" ({MESH})" if on_class else "")


def ast_problems(part: str, reader: Reader) -> dict[str, str]:
    """Name -> why it isn't in place, by the AST reads alone."""
    p = PARTS[part]
    home = PACKAGE / f"{p.module}.py"
    out: dict[str, str] = {}
    for name in _names(p):
        spots = reader.where().get(name, [])
        here = [s for s in spots if s[0] == home]
        others = [s for s in spots if s[0] != home]
        if not spots and name in p.made:
            out[name] = f"not made yet ({_rel(home)})"
        elif not here:
            out[name] = f"in {', '.join(_place(*s) for s in others)}, not {_rel(home)}"
        elif len(here) > 1:
            out[name] = f"defined {len(here)} times in {_rel(home)}"
        elif others:
            out[name] = f"also in {', '.join(_place(*s) for s in others)}"
    return out


def alias_problems(part: str, names: list[str]) -> list[str]:
    """One line for each name whose ``MeshBuilder`` attribute isn't the module's function."""
    p = PARTS[part]
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    where = f"{PACKAGE_MODULE}.{p.module}"
    try:
        geometry = importlib.import_module("generators.geometry")
        module = importlib.import_module(where)
    except Exception as exc:  # one clear line, not a traceback
        return [f"import failed: {type(exc).__name__}: {exc}"]
    mb = geometry.MeshBuilder
    out = []
    for name in names:
        if not hasattr(mb, name):
            if name in p.moves:
                out.append(f"{name}: {MESH}.{name} is gone (it must still resolve)")
        elif getattr(mb, name) is not getattr(module, name, None):
            out.append(f"{name}: {MESH}.{name} is not {where}.{name}")
    return out


def part_problems(part: str, reader: Reader) -> list[str]:
    by_ast = ast_problems(part, reader)
    lines = [f"{name}: {why}" for name, why in by_ast.items()]
    rest = [n for n in _names(PARTS[part]) if n not in by_ast]
    return lines + (alias_problems(part, rest) if rest else [])


def _callee(node: ast.Call) -> str:
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return "<an expression>"


def funnel_problems(reader: Reader) -> list[str]:
    """The funnel rule: one line per call outside :data:`ALLOWED`, per read of the store, and
    per read of a field of ``passage``, in each of the funnel's functions."""
    out = []
    for name in FUNNEL:
        found = reader.funnel_def(name)
        if found is None:
            out.append(f"{name}: no def on {MESH} nor one under generators/mesh/")
            continue
        path, fn = found
        inner = {n.name for n in ast.walk(fn)
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n is not fn}
        parents = {id(c): n for n in ast.walk(fn) for c in ast.iter_child_nodes(n)}
        lines: list[tuple[int, str]] = []
        for node in ast.walk(fn):
            line = getattr(node, "lineno", fn.lineno)
            at = f"{_rel(path)}:{line}: {name}"
            if isinstance(node, ast.Call):
                callee = _callee(node)
                if callee not in ALLOWED and callee not in inner:
                    lines.append((line, f"{at} calls {callee}"))
            elif isinstance(node, ast.Attribute):
                up = parents.get(id(node))
                is_func = isinstance(up, ast.Call) and up.func is node
                if isinstance(node.value, ast.Name) and node.value.id == "passage":
                    lines.append((line, f"{at} reads passage.{node.attr}"))
                elif node.attr in NO_TOUCH and not is_func:
                    lines.append((line, f"{at} reads .{node.attr}"))
                elif node.attr == "polygons" and not (
                        isinstance(up, ast.Call) and isinstance(up.func, ast.Name)
                        and up.func.id == "len" and up.args == [node]):
                    lines.append((line, f"{at} reads .polygons (only len(mb.polygons) is allowed)"))
        out += [text for _, text in sorted(lines, key=lambda t: t[0])]
    return out


def _is_type_checking(node: ast.If) -> bool:
    t = node.test
    return (isinstance(t, ast.Name) and t.id == "TYPE_CHECKING") or \
        (isinstance(t, ast.Attribute) and t.attr == "TYPE_CHECKING")


def _load_statements(tree: ast.Module):
    """The statements that run at load: the body, into ``if`` and ``try`` blocks, but not an
    ``if TYPE_CHECKING:`` block's body."""
    todo = list(tree.body)
    while todo:
        node = todo.pop(0)
        yield node
        if isinstance(node, ast.If):
            todo += (node.orelse if _is_type_checking(node) else node.body + node.orelse)
        elif isinstance(node, ast.Try):
            todo += node.body + node.orelse + node.finalbody
            for handler in node.handlers:
                todo += handler.body


def import_problems(reader: Reader) -> list[str]:
    """Each import a package module makes at load beyond the standard library, ``typing``,
    ``..context`` and (``route.py``) its siblings."""
    std = set(sys.stdlib_module_names) | {"__future__"}
    out = []
    for path in sorted(PACKAGE.glob("*.py")):
        for node in _load_statements(reader.tree(path)):
            if isinstance(node, ast.Import):
                bad = [a.name for a in node.names if a.name.split(".")[0] not in std]
            elif isinstance(node, ast.ImportFrom):
                mod = "." * node.level + (node.module or "")
                if node.level == 0:
                    ok = mod.split(".")[0] in std
                elif node.level == 2:
                    ok = node.module == "context"
                elif node.level == 1:
                    ok = path.stem == "route"
                else:
                    ok = False
                bad = [] if ok else [mod]
            else:
                continue
            out += [f"{_rel(path)}:{node.lineno} imports {m} at load" for m in bad]
    return out


def package_problems(reader: Reader) -> list[str]:
    """The whole check's own lines: the old modules, the package's imports, the class body."""
    out = [f"{_rel(p)} is still there" for p in OLD_MODULES if p.exists()]
    out += import_problems(reader)
    extra = [m for m in reader.mesh_body() if m not in STORE]
    if extra:
        out.append(f"{MESH}'s body defines more than the store's eight ({len(extra)}): "
                   f"{', '.join(extra)}")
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
            names = _names(PARTS[part])
            placed = sum(not any(line.startswith(f"{n}: ") for line in problems) for n in names)
            print(f"{part}: {placed} of {len(names)} in place")
            if part == "route":
                rule = funnel_problems(reader)
                problems += rule
                print(f"route: the funnel rule, {len(rule)} problem(s)")
            bad += len(problems)
            for line in problems:
                print(f"    {line}")
        return 1 if bad else 0
    left = total = 0
    for part, p in PARTS.items():
        problems = part_problems(part, reader)
        names = _names(p)
        total += len(names)
        not_placed = [n for n in names if any(line.startswith(f"{n}: ") for line in problems)]
        left += len(not_placed)
        if problems:
            print(f"{part} ({len(not_placed)} of {len(names)} not in place):")
            for line in problems:
                print(f"    {line}")
    rule = funnel_problems(reader)
    if rule:
        print(f"the funnel rule ({len(rule)}):")
        for line in rule:
            print(f"    {line}")
    others = package_problems(reader)
    for line in others:
        print(line)
    print(f"{total - left} of {total} functions in place; {len(rule)} funnel problem(s); "
          f"{len(others)} other problem(s)")
    return 1 if left or rule or others else 0


if __name__ == "__main__":
    sys.exit(main())
