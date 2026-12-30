"""No strip of passage wall between two doors' linings (step 506, S-506-Req-3).

A framed door's stone runs a little way into its passage. In a passage 8 u long between its two
doors, the two left a stripe of the passage's own wall, about 1 to 2.5 u wide, between them.
"""
from __future__ import annotations

import numpy as np

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.geometry import build_mesh
from generators.mesh.passage.reveal import LEAST_WALL_BETWEEN

#: A tomb with a passage whose two linings left 1.07 u of wall between them.
TOMB_SEED = 5


def _facing_doors(mb, spec):
    """Each passage with two framed doors facing each other, as (id, the two ``reveals``, the
    way between their planes)."""
    for corridor in spec.corridors:
        near, far = (mb.ctx.reveals.get((corridor.id, end)) for end in ("from", "to"))
        if not near or not far or near["axis"] != far["axis"] or near["out"] == far["out"]:
            continue
        between = near["out"] * (far["at"] - near["at"])
        if between > 0 and max(near["c0"], far["c0"]) < min(near["c1"], far["c1"]):
            yield corridor, near, far, between


def _wall_between(mb, corridor, near, far, between) -> float:
    """How much of the way between the two doors has a side face in the passage's own wall."""
    axis = near["axis"]
    low, high = max(near["c0"], far["c0"]) - 0.5, min(near["c1"], far["c1"]) + 0.5
    spans = []
    for polygon in mb.polygons:
        if mb.materials[polygon.material].name != corridor.wall_material:
            continue
        points = np.array([(v.x, v.y, v.z) for v in (mb.vertices[i] for i in
                                                     (polygon.v1, polygon.v2, polygon.v3))])
        normal = np.cross(points[1] - points[0], points[2] - points[0])
        normal /= np.linalg.norm(normal) or 1.0
        depth, across = near["out"] * (points[:, axis] - near["at"]), points[:, 1 - axis]
        side = abs(normal[2]) < 0.3 and abs(normal[axis]) < 0.5
        within = depth.min() > -0.01 and depth.max() < between + 0.01
        if side and within and across.min() >= low and across.max() <= high \
                and corridor.from_z - 1.0 < points[:, 2].min() < corridor.from_z + corridor.height:
            spans.append((depth.min(), depth.max()))
    reached, wide = -1.0, 0.0
    for start, end in sorted(spans):
        wide += max(0.0, end - max(start, reached))
        reached = max(reached, end)
    return wide


def test_no_narrow_strip_of_wall_stands_between_two_linings():
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme="tomb", layout="graph",
                    verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=TOMB_SEED)
    mb = build_mesh(spec)
    walls = {corridor.id: _wall_between(mb, corridor, near, far, between)
             for corridor, near, far, between in _facing_doors(mb, spec)}
    assert len(walls) >= 4
    assert not {name: wide for name, wide in walls.items() if 0.05 < wide < LEAST_WALL_BETWEEN}
    assert walls["corr_1"] == 0.0                     # its two linings meet
    assert any(wide >= LEAST_WALL_BETWEEN for wide in walls.values())    # a longer one keeps its wall
