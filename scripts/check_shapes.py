"""
scripts/check_shapes.py
-----------------------
Which of the shared planners have moved to their module under ``generators/shapes/``
(re-architecture phase 5, step 2: ``docs/pillars/P-9-engineering/slices/S-468-shapes``).

The table of modules, the names each takes and each name's old home is held here, as the
slice's ``design.md`` ("What moves where") gives it. A name has moved when:

- it is defined at the top of ``generators/shapes/<module>.py`` (an AST read);
- its old home defines it no more: a top-level ``def``, ``class`` or assignment in the old
  module, or for a ``MeshBuilder`` static, a ``def`` in the class's body;
- the old name is the same object as the new one (imported and compared; a static through
  ``MeshBuilder``). A name the step makes new has no old home.

The AST reads come first; the repo's modules are imported only for the identity checks, so a
broken import shows as one line.

Usage::

    python scripts/check_shapes.py           # every module, the walk gate's imports from
                                             # geometry, and no shapes module importing geometry
                                             # at its top: exit 0 is the step's "done"
    python scripts/check_shapes.py routes    # one module: exit 0 when all of it has moved

Exits 1 and names what fails; 2 for a module it doesn't know.
"""

from __future__ import annotations

import ast
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHAPES = ROOT / "generators" / "shapes"
GATE = ROOT / "analyzer" / "traverse.py"

#: A name's old home: a module, or ``MESH`` for a static on ``geometry.MeshBuilder``.
GEO = "generators.geometry"
MESH = "MeshBuilder"
TRAVERSE = "analyzer.traverse"
EMBED = "generators.topology.embed"
SHAFTS = "generators.shafts"
BUILDER = "generators.builder"
NEW = None


def _all(home: str | None, *names: str) -> tuple[tuple[str, str | None], ...]:
    return tuple((name, home) for name in names)


#: Module -> (name, old home) for each name it takes, in task order (``design.md``).
MODULES: dict[str, tuple[tuple[str, str | None], ...]] = {
    "routes": _all(MESH, "_seg_len", "_waypoint_zs", "_leg_ends", "_seam_leg", "_bend_square",
                   "_wall_point") + _all(GEO, "SEAM_END"),
    "tops": _all(GEO, "_solid_ring", "_shows_top", "feature_tops", "feature_top_faces",
                 "WALL_ROW"),
    "measures": (("BODY_RADIUS", TRAVERSE), ("SLAB", EMBED), ("SHAFT_LANES", SHAFTS)),
    "flights": _all(GEO, "MAX_SEG_RISE", "RISER_CAP", "TREAD_DEPTH", "MIN_LANE",
                    "_vertical_block", "_stock", "_VERTICAL", "FLIGHT_RISE_H", "LANDING_H",
                    "corridor_body_h", "DIVIDER_H", "LANE_H", "LANE_MIN_H", "least_lane",
                    "wide_lane", "_well_share", "WELL_SHARE", "RAIL_H", "well_pick",
                    "closed_well_pick", "_route_draw", "stair_walls", "TOWER_SLAB_H",
                    "tower_clears", "tower_starts", "StairPlan", "share_risers", "_shared",
                    "stair_plan", "StairLayout", "lane_edges", "_uv_to_xy", "_uv_rect",
                    "LEG_TOUCH", "_overlap_depth", "_well_spans", "SAFE_FALL", "well_gaps",
                    "well_opening", "well_drop", "_part_open", "_overlap_area", "flight_levels",
                    "_lane_runs", "_fold_walk"),
    "doors": _all(GEO, "_corridor_openings", "_door_openings", "_strip_crossing", "_unit_xy")
    + _all(MESH, "_door_planes")
    + _all(GEO, "drop_end", "hidden_ends", "hidden_door", "hidden_line", "HIDDEN_BACK_DOORS",
           "DOOR_TRIM_REACH", "DOOR_FIT_TOL"),
    "spirals": _all(GEO, "NEWEL_H", "SPIRAL_SHARE", "SPIRAL_OVERLAP", "SPIRAL_FITS",
                    "SPIRAL_DRAW", "MAX_TURNS", "spiral_pick", "_spiral_axis", "_spiral_opening",
                    "_spiral_radius", "spiral_clears", "_sorted_index", "_lid_at",
                    "_layout_spiral", "_spiral_frame", "spiral_point", "_lid_knots",
                    "spiral_steps"),
    "bridges": _all(GEO, "RAIL_SHARE", "RAIL_MIN", "LEDGE", "MIN_MARGIN", "BridgeLayout",
                    "bridge_layout", "_bridge_slots"),
    "pits": _all(GEO, "PIT_VOID_H", "PIT_WIDTH_H", "PIT_GRADE", "PIT_WOBBLE_R_H",
                 "PIT_WOBBLE_W_H", "PIT_WOBBLE_G", "PIT_MARGIN_H", "PIT_DOOR_EASE", "PIT_SLOPE",
                 "PIT_LIP_H", "PIT_LIP_VARY", "PIT_RUN", "PIT_STEP", "PIT_GROW", "PIT_TRIES",
                 "PIT_ASPECT", "PIT_PATH_H", "PIT_PATH_LEAST", "PIT_NARROW_F",
                 "PIT_NARROW_EASE", "PIT_BREATHE", "PIT_SHAFT_KEEP_H", "_harmonics", "_wave",
                 "_door_gap", "_square_radius", "_PitDraw", "_pit_rings", "_screened_extreme",
                 "_pit_angles", "_knot_walk", "_pit_sections", "pit_clears", "_pit_slope",
                 "PIT_SCREEN_Z", "PIT_SCREEN_SLOPE", "PIT_SCREEN_FACE", "_pit_screen",
                 "_pit_passes", "_pit_fit", "_pit_shape", "_layout_pit", "DUG_RAMP_GRADE",
                 "_layout_dug_ramp", "pit_point", "pit_drop"),
    "stairs": _all(GEO, "AUTO_STAIRS", "is_auto_stair", "stair_layout", "tower_stairwells",
                   "_room_rects", "_layout_stair"),
    "passages": _all(BUILDER, "STAIR_SHAPES", "stair_shape") + _all(SHAFTS, "shaft_fits")
    + _all(NEW, "PassageShape", "passage_shape"),
}

#: The one name the walk gate still imports from ``generators.geometry`` after the step.
GATE_KEEPS = {"mouth_strips"}


def _file(module: str) -> Path:
    return ROOT.joinpath(*module.split(".")).with_suffix(".py")


def _tree(path: Path) -> ast.Module:
    return ast.parse(path.read_bytes(), filename=str(path))


def top_names(tree: ast.Module) -> set[str]:
    """The names a module's top level defines: ``def``, ``class`` and assignments."""
    out: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                for leaf in ast.walk(target):
                    if isinstance(leaf, ast.Name):
                        out.add(leaf.id)
    return out


def mesh_defs(tree: ast.Module) -> set[str]:
    """The methods with a ``def`` in ``MeshBuilder``'s body."""
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == MESH)
    return {n.name for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


class Reader:
    """AST reads of the old homes and the shapes modules, each parsed once."""

    def __init__(self) -> None:
        self._names: dict[str, set[str]] = {}

    def defined(self, home: str) -> set[str]:
        if home not in self._names:
            if home == MESH:
                self._names[home] = mesh_defs(_tree(_file(GEO)))
            else:
                path = SHAPES / f"{home}.py" if "." not in home else _file(home)
                self._names[home] = top_names(_tree(path)) if path.exists() else set()
        return self._names[home]


def ast_problems(module: str, reader: Reader) -> dict[str, str]:
    """Name -> why it hasn't moved, by the AST reads alone."""
    out: dict[str, str] = {}
    here = reader.defined(module)
    for name, home in MODULES[module]:
        if name not in here:
            out[name] = f"not defined at the top of generators/shapes/{module}.py"
        elif home == MESH and name in reader.defined(MESH):
            out[name] = "still has a def in MeshBuilder's body"
        elif home not in (MESH, NEW) and name in reader.defined(home):
            out[name] = f"still defined in {home}"
    return out


def identity_problems(module: str, names: list[tuple[str, str | None]]) -> list[str]:
    """One line for each name whose old home doesn't give the shapes module's object."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    out = []
    try:
        new = importlib.import_module(f"generators.shapes.{module}")
    except Exception as exc:  # one clear line, not a traceback
        return [f"import generators.shapes.{module} failed: {type(exc).__name__}: {exc}"]
    for name, home in names:
        if home is NEW:
            continue
        try:
            old = (importlib.import_module(GEO).MeshBuilder if home == MESH
                   else importlib.import_module(home))
        except Exception as exc:
            return out + [f"import {GEO if home == MESH else home} failed: "
                          f"{type(exc).__name__}: {exc}"]
        where = f"{GEO}.{MESH}" if home == MESH else home
        if not hasattr(old, name):
            out.append(f"{name}: {where}.{name} is gone (it must still resolve until phase 5's end)")
        elif getattr(old, name) is not getattr(new, name):
            out.append(f"{name}: {where}.{name} is not generators.shapes.{module}.{name}")
    return out


def module_problems(module: str, reader: Reader) -> list[str]:
    """One line for each of ``module``'s names that hasn't moved."""
    by_ast = ast_problems(module, reader)
    lines = [f"{name}: {why}" for name, why in by_ast.items()]
    rest = [(n, h) for n, h in MODULES[module] if n not in by_ast]
    return lines + (identity_problems(module, rest) if rest else [])


def _imported_module(node: ast.ImportFrom, package: str) -> str:
    """The dotted module an ``import from`` names, resolved against ``package``."""
    if not node.level:
        return node.module or ""
    up = package.split(".")
    base = up[:len(up) - (node.level - 1)]
    return ".".join(base + ([node.module] if node.module else []))


def gate_problems() -> list[str]:
    """What the walk gate imports from ``generators.geometry`` beyond :data:`GATE_KEEPS`."""
    names: set[str] = set()
    whole = False
    for node in ast.walk(_tree(GATE)):
        if isinstance(node, ast.ImportFrom) and _imported_module(node, "analyzer") == GEO:
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and _imported_module(node, "analyzer") == "generators":
            whole |= any(a.name == "geometry" for a in node.names)
        elif isinstance(node, ast.Import):
            whole |= any(a.name == GEO for a in node.names)
    extra = sorted(names - GATE_KEEPS)
    out = []
    if extra:
        out.append(f"analyzer/traverse.py imports {len(extra)} more from {GEO} than "
                   f"{', '.join(sorted(GATE_KEEPS))}: {', '.join(extra)}")
    if whole:
        out.append(f"analyzer/traverse.py imports {GEO} whole")
    return out


def _top_statements(tree: ast.Module):
    """The module's statements that run at load: its body, into ``if`` and ``try`` blocks."""
    todo = list(tree.body)
    while todo:
        node = todo.pop(0)
        yield node
        if isinstance(node, ast.If):
            todo += node.body + node.orelse
        elif isinstance(node, ast.Try):
            todo += node.body + node.orelse + node.finalbody
            for handler in node.handlers:
                todo += handler.body


def knot_problems() -> list[str]:
    """Each ``shapes`` module that imports ``generators.geometry`` at its top (a cycle: geometry
    imports them at load). An import inside a function body is the design's knot, and allowed."""
    out = []
    for module in MODULES:
        path = SHAPES / f"{module}.py"
        if not path.exists():
            continue
        for node in _top_statements(_tree(path)):
            hit = (isinstance(node, ast.ImportFrom)
                   and (_imported_module(node, "generators.shapes") == GEO
                        or (_imported_module(node, "generators.shapes") == "generators"
                            and any(a.name == "geometry" for a in node.names))))
            hit = hit or (isinstance(node, ast.Import) and any(a.name == GEO for a in node.names))
            if hit:
                out.append(f"generators/shapes/{module}.py imports {GEO} at its top "
                           f"(line {node.lineno})")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    reader = Reader()
    if args:
        unknown = [a for a in args if a not in MODULES]
        if unknown:
            print(f"unknown module {', '.join(unknown)}; the modules are {', '.join(MODULES)}",
                  file=sys.stderr)
            return 2
        bad = 0
        for module in args:
            problems = module_problems(module, reader)
            bad += len(problems)
            total = len(MODULES[module])
            print(f"{module}: {total - len(problems)} of {total} moved")
            for line in problems:
                print(f"    {line}")
        return 1 if bad else 0
    left = 0
    total = 0
    for module, names in MODULES.items():
        total += len(names)
        by_ast = ast_problems(module, reader)
        here = [n for n, _ in names if n in by_ast]
        left += len(here)
        if here:
            print(f"{module} ({len(here)} of {len(names)} to move): {', '.join(here)}")
    # The identity checks for the names the AST reads as moved.
    odd = []
    for module, names in MODULES.items():
        by_ast = ast_problems(module, reader)
        rest = [(n, h) for n, h in names if n not in by_ast]
        if rest:
            odd += [f"{module}: {line}" for line in identity_problems(module, rest)]
    others = gate_problems() + knot_problems()
    for line in odd + others:
        print(line)
    print(f"{total - left} of {total} names moved; {len(odd) + len(others)} other problem(s)")
    return 1 if left or odd or others else 0


if __name__ == "__main__":
    sys.exit(main())
