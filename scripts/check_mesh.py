"""
scripts/check_mesh.py
---------------------
Which of ``MeshBuilder``'s methods have moved to their family module under ``generators/mesh/``
(re-architecture phase 5, step 1: ``docs/pillars/P-9-engineering/slices/S-467-mesh-families``).

The family table and the list of methods that stay on the class are held here, as the slice's
``design.md`` gives them. A method has moved when ``MeshBuilder``'s body (an AST read of
``generators/geometry.py``) has no ``def`` for it and its name on the class is the family
module's function (imported and compared). The names step 2 moved on to ``generators/shapes/``
and step 4 to ``generators/mesh/passage/`` are only counted here (``TO_SHAPES``,
``TO_PASSAGE``); ``scripts/check_shapes.py`` and ``scripts/check_passage.py`` check them.

Usage::

    python scripts/check_mesh.py           # every method with a body that should move, by family
    python scripts/check_mesh.py pits      # one family: exit 0 when all of it has moved

Exits 1 and names what fails; 2 for a family it doesn't know.
"""

from __future__ import annotations

import ast
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEOMETRY = ROOT / "generators" / "geometry.py"

#: Family -> its module in ``generators.mesh`` and the methods that move there, in task order.
FAMILIES: dict[str, tuple[str, tuple[str, ...]]] = {
    "pits": ("pits", ("_add_pit_ramp", "_pit_poly", "_well_walls", "_well_face")),
    "bridges": ("bridges", ("_well_rail", "_bridge_rails", "_rail_look")),
    "floors": ("floors", ("_lay_floor_grid", "_floor_grids", "_grid_faces", "_grid_polys",
                          "_lay_corridor_grid", "_lay_door_sills", "_cut_sill", "_clip_poly",
                          "_covers_of", "_cover_hall", "_blend_id", "_fade_faces", "_refine_fade",
                          "lip_doors", "_lay_lips", "_bare_lips", "_cover_floor")),
    "liquids": ("liquids", ("_add_flood", "_add_corridor_flood", "_add_lava", "_lava_quad",
                            "_add_lavafall", "_add_vent", "_add_flat", "_add_fan",
                            "_add_quad_flags")),
    "features": ("features", ("_add_features", "_add_solid", "_add_sunken_steps",
                              "_add_cut_ramp", "_add_dais_steps")),
    "stairs": ("stairs", ("_stair_flight", "_stair_piece", "_stair_wall", "_stair_riser",
                          "_tower_lanes", "_switchback_lanes", "_add_spiral_stair", "_vwall",
                          "_vwall_sloped")),
    "rooms": ("rooms", ("add_room", "_add_room_shell", "_add_room_wall", "add_outline_room",
                        "_band_walls", "_cap_walls", "_set_walls", "_surround_doors",
                        "_drop_slivers", "_hole_edges", "_wall_courses", "_face_uv_fit",
                        "_wall_covers", "_on_course")),
}

#: Methods that keep their body on ``MeshBuilder``: the builder's own store and primitives
#: (phase 5's step 8).
STAYS: tuple[str, ...] = (
    "__init__", "material_id", "add_quad", "_add_face", "_faces_up", "_edge_cut", "_close_cuts",
    "to_ter",
)

#: The static planners other parts call as a library, which step 2 moves to ``generators/shapes/``
#: (S-468; ``scripts/check_shapes.py`` checks them there). ``MeshBuilder`` keeps each as an alias.
TO_SHAPES: tuple[str, ...] = (
    "_waypoint_zs", "_leg_ends", "_bend_square", "_seam_leg", "_wall_point", "_seg_len",
    "_door_planes",
)

#: A passage's parts, which step 4 moves to ``generators/mesh/passage/`` (S-471;
#: ``scripts/check_passage.py`` checks them there): the ``corridors`` and ``openings`` families
#: whole, three of ``bridges``, one of ``stairs``, and the funnel with what it kept per corridor.
#: ``MeshBuilder`` keeps each as an alias.
TO_PASSAGE: tuple[str, ...] = (
    # corridors
    "_add_straight_leg", "_add_ramp_corridor", "_add_stepped_corridor", "_seg_quad",
    "_add_rough_leg", "_add_winding_leg", "_add_corner_walls", "_add_bend_wall",
    "_add_corner_fill", "_junctions", "_junction_cuts", "add_junction", "add_end_wall",
    # openings
    "_corridor_mouths", "_room_mouths", "_room_flares", "_flared_door", "_close_mouth",
    "_wrap_reveals", "_door_runout", "_door_at", "_trim_door_ends", "_trim_at_door",
    "_trim_breach_head", "_add_opening", "_add_breach_rim", "add_breach_break", "_wall_beside",
    "_break_wall", "_put_tri", "_add_broken_piece", "_add_breach_spill", "add_hidden_wall",
    # bridges, stairs
    "_facing_quad", "_add_bridge_leg", "_add_bridge_span", "_add_planned_stair",
    # the funnel and what it kept per corridor
    "add_corridor", "_emit_route", "_add_leg", "_leg_mouthed", "_seam", "_shaft_water",
    "_bridged_wall", "_ladder_leg",
    # the frames of a long passage
    "_add_passage_frames",
)


def bodies(path: Path = GEOMETRY) -> list[str]:
    """The methods with a ``def`` in ``MeshBuilder``'s body, in source order."""
    tree = ast.parse(path.read_bytes(), filename=str(path))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "MeshBuilder")
    return [n.name for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def family_problems(family: str, defined: list[str]) -> list[str]:
    """One line for each of ``family``'s methods that hasn't moved."""
    module_name, methods = FAMILIES[family]
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from generators.geometry import MeshBuilder
    module = importlib.import_module(f"generators.mesh.{module_name}")
    out = []
    for name in methods:
        if name in defined:
            out.append(f"{name}: still has a body on MeshBuilder")
        elif not hasattr(module, name):
            out.append(f"{name}: not in generators/mesh/{module_name}.py")
        elif getattr(MeshBuilder, name, None) is not getattr(module, name):
            out.append(f"{name}: MeshBuilder.{name} is not generators.mesh.{module_name}.{name}")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    defined = bodies()
    if args:
        unknown = [a for a in args if a not in FAMILIES]
        if unknown:
            print(f"unknown family {', '.join(unknown)}; the families are {', '.join(FAMILIES)}",
                  file=sys.stderr)
            return 2
        bad = 0
        for family in args:
            problems = family_problems(family, defined)
            bad += len(problems)
            moved = len(FAMILIES[family][1]) - len(problems)
            print(f"{family}: {moved} of {len(FAMILIES[family][1])} moved")
            for line in problems:
                print(f"    {line}")
        return 1 if bad else 0
    placed = ({m for _, methods in FAMILIES.values() for m in methods} | set(STAYS)
              | set(TO_SHAPES) | set(TO_PASSAGE))
    left = 0
    for family, (_, methods) in FAMILIES.items():
        here = [m for m in methods if m in defined]
        left += len(here)
        if here:
            print(f"{family} ({len(here)}): {', '.join(here)}")
    unplaced = [m for m in defined if m not in placed]
    if unplaced:
        print(f"in no family and not staying ({len(unplaced)}): {', '.join(unplaced)}")
    kept = sum(m in defined for m in STAYS)
    print(f"{left} family methods still on MeshBuilder; {kept} of {len(STAYS)} staying")
    gone = sum(m not in defined for m in TO_SHAPES)
    print(f"moved to shapes: {gone} of {len(TO_SHAPES)} (python scripts/check_shapes.py)")
    gone = sum(m not in defined for m in TO_PASSAGE)
    print(f"moved to passage: {gone} of {len(TO_PASSAGE)} (python scripts/check_passage.py)")
    return 1 if left or unplaced else 0


if __name__ == "__main__":
    sys.exit(main())
