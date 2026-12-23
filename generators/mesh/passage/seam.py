"""The Seam: a modifier per leg, which splits the leg it sits on.

Its functions: ``_seam``, ``seam_route`` and ``split_at_seam`` (task 4).

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..context import NO_PASSAGE

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, ZoneSpec


def _seam(mb, cor: CorridorSpec, spec: ZoneSpec):
    """Where a corridor's look changes: ((x, y), the materials past it, the break past it).
    A stair or bridge has no Seam: its change stands at a door."""
    t = cor.transition
    if t is None or not t.floor_material or cor.steps != 0 or cor.bridge:
        return None
    return ((t.x, t.y),
            tuple(mb.material_id(spec.materials[m]) for m in (t.floor_material, t.wall_material,
                                                              t.ceiling_material)),
            t.rough)


def seam_route(mb, path, seam, from_z, to_z, hw, height, rough, floor_mat, wall_mat,
               ceiling_mat, angled, passage=None) -> bool:
    """A route with a Seam on its ``path``, cut there and each part built as a winding strip
    in its own look (``MeshBuilder._emit_route``): True when built (the funnel returns), False
    to build the legs."""
    from ...geometry import path_zs, split_path, strip_corners
    cut = split_path(path, path_zs(path, from_z, to_z, hw), seam[0])
    if cut is not None and strip_corners(path, hw) is not None:
        _, past, past_rough = seam
        mb._add_winding_leg(cut[0], from_z, to_z, hw, height, rough, floor_mat, wall_mat,
                            ceiling_mat, zs=cut[1], passage=passage)
        mb._add_winding_leg(cut[2], from_z, to_z, hw, height, past_rough, *past, zs=cut[3],
                            passage=passage)
        return True
    # An angled corridor's line (``angled``, random placement task 10) with its seam
    # on an angled run: one look, as its doors were cut for the angle.
    return angled and mb._add_winding_leg(path, from_z, to_z, hw, height, rough, floor_mat,
                                          wall_mat, ceiling_mat, flat_ends=True,
                                          passage=passage)


def split_at_seam(mb, seam, ends, z0, z1, along_x, hw, height, steps, rough,
                  floor_mat, wall_mat, ceiling_mat, passage=None) -> None:
    """The Seam's leg (``ends``, from ``_leg_ends``) as two ``_add_leg``s, split at the Seam:
    the first in the route's own look, the second in the Seam's."""
    from ...geometry import slope_share, slope_z
    if passage is None:
        passage = NO_PASSAGE
    (x0, y0), (x1, y1) = ends
    (sx, sy), past, past_rough = seam
    # A near-straight route's ends can differ across it. One line for both parts,
    # or their sections wouldn't meet.
    sx, sy = (sx, y0) if along_x else (x0, sy)
    ex, ey = (x1, y0) if along_x else (x0, y1)
    # On the leg's slope as built: flat to a door's wall plane (step 256).
    share = slope_share(passage.doors, along_x, ((x0, y0), (ex, ey)))                     if steps >= 0 else (0.0, 1.0)
    sz = slope_z(z0, z1, share,
                 (abs(sx - x0) + abs(sy - y0)) / (abs(ex - x0) + abs(ey - y0)))
    mb._add_leg(x0, y0, z0, sx, sy, sz, along_x, hw, height, steps, rough,
                floor_mat, wall_mat, ceiling_mat, passage=passage)
    mb._add_leg(sx, sy, sz, ex, ey, z1, along_x, hw, height, steps, past_rough, *past,
                passage=passage)
