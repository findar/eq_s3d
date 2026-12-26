"""
tests/test_edit_tint.py
-----------------------
The edit tint follows each edited room's and corridor's own shape (S-50-Req-2, P-6-3):
``generators.edit_tint.edit_tint`` gives a classic layout's and a city's room its box (not a
disc about its centre), a graph room its wall rings, and an edited corridor the floor it is
built along, door to door at each door's height. The edit route writes it into the version's
``edit`` block (``tests/test_edit_route.py``).
"""

from __future__ import annotations

import math

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.edit_tint import edit_tint
from generators.edits import apply_edits

#: label -> (ZonePlan fields, seed): a classic dungeon with height changes, a city, a graph one.
PLANS = {
    "classic": (dict(zone_type="dungeon", room_count=9, layout="classic", verticality="dramatic"), 11),
    # Seed 2: a widen there moves flat halls only. Seed 5's moves a ramp (step 489), and the
    # tint of a ramp stands up to a couple of units off its floor at a door.
    "city": (dict(zone_type="city"), 2),
    "graph": (dict(zone_type="dungeon", room_count=12, layout="graph"), 2),
}


@pytest.fixture(scope="module")
def docs():
    out = {}
    for label, (fields, seed) in PLANS.items():
        spec = plan_to_spec(ZonePlan(name=f"tint_{label}", **fields).validate(), seed=seed)
        out[label] = spec.to_dict()
    return out


def _inside(p, poly) -> bool:
    """``p`` in the polygon ``poly`` (or on its edge, within 1e-6)."""
    x, y = p
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        cross = (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)
        if abs(cross) < 1e-6 * max(1.0, math.dist((x0, y0), (x1, y1))) and \
                min(x0, x1) - 1e-6 <= x <= max(x0, x1) + 1e-6 and min(y0, y1) - 1e-6 <= y <= max(y0, y1) + 1e-6:
            return True
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def _quads(strips):
    """Each strip's floor as quads (left, right, next right, next left) in xy, with heights."""
    for strip in strips:
        for a, b in zip(strip, strip[1:]):
            yield [a[0][:2], a[1][:2], b[1][:2], b[0][:2]], (a[0][2], b[0][2])


def _on_floor(p, strips) -> bool:
    return any(_inside(p, q) for q, _z in _quads(strips))


@pytest.mark.parametrize("label", ["classic", "city"])
def test_a_box_room_is_tinted_as_its_box(docs, label):
    doc = docs[label]
    room = next(r for r in doc["rooms"] if r.get("role") != "entrance")
    res = apply_edits(doc, [{"op": "set_purpose", "target": room["id"], "type": "forge"}], 0, 0)
    assert res.affected_rooms == [room["id"]]
    tint = edit_tint(res.doc, res.affected_rooms, res.affected_corridors)
    assert list(tint["rooms"]) == [room["id"]] and tint["corridors"] == {}
    got = tint["rooms"][room["id"]]
    assert got["z"] == room["floor_z"]
    (ring,) = got["rings"]
    cx, cy, hw, hd = room["center_x"], room["center_y"], room["width"] / 2, room["depth"] / 2
    assert sorted(map(tuple, ring)) == sorted([(cx - hw, cy - hd), (cx + hw, cy - hd),
                                              (cx + hw, cy + hd), (cx - hw, cy + hd)])


def test_a_graph_room_is_tinted_as_its_wall_rings(docs):
    doc = docs["graph"]
    room = next(r for r in doc["rooms"] if r.get("role") != "entrance")
    traced = doc["layout"]["rooms"][room["id"]]["outline"]
    assert traced, "the graph layout traced no rings"
    got = edit_tint(doc, [room["id"]])["rooms"][room["id"]]
    assert got["rings"] == [[[float(x), float(y)] for x, y in ring] for ring in traced]


def _box_rooms(doc):
    """Each room tinted as its box (no traced rings): id -> ((x0, y0, x1, y1), floor_z)."""
    traced = (doc.get("layout") or {}).get("rooms") or {}
    return {r["id"]: ((r["center_x"] - r["width"] / 2, r["center_y"] - r["depth"] / 2,
                       r["center_x"] + r["width"] / 2, r["center_y"] + r["depth"] / 2), r["floor_z"])
            for r in doc["rooms"] if not (traced.get(r["id"]) or {}).get("outline")}


def _to_edge(p, box):
    """``p`` (inside ``box``) moved straight out to the box's nearest edge."""
    x, y = p
    x0, y0, x1, y1 = box
    return min([(x - x0, (x0, y)), (x1 - x, (x1, y)), (y - y0, (x, y0)), (y1 - y, (x, y1))])[1]


@pytest.mark.parametrize("label", ["classic", "city", "graph"])
def test_an_edited_corridor_is_tinted_along_its_floor(docs, label):
    """A widened room's corridors are edited (their ends move): each one's tint runs door to
    door at each door's height, no wider than the corridor. Where a door is in a box room's
    wall, the tint stops at that wall: no corridor tint lies on a box room's floor on its level,
    the slabs a short hall drew in its doorways (S-373-Req-2)."""
    doc = docs[label]
    res = next((r for r in (apply_edits(doc, [{"op": "widen_room", "target": x["id"], "by": 0.25}], 0, 0)
                            for x in doc["rooms"]) if r.affected_corridors), None)
    assert res is not None, "no resize touched a corridor"
    tint = edit_tint(res.doc, res.affected_rooms, res.affected_corridors)
    assert list(tint["corridors"]) == res.affected_corridors
    corridors = {c["id"]: c for c in res.doc["corridors"]}
    boxes = _box_rooms(res.doc)
    for cid, got in tint["corridors"].items():
        cor, strips = corridors[cid], got["strips"]
        assert all(len(s) >= 2 for s in strips)
        if not strips:
            # Nothing left between the two rooms: their boxes meet, the hall a door in one wall.
            (a, _), (b, _) = boxes[cor["from_room"]], boxes[cor["to_room"]]
            gap = max(a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3])
            assert gap < 0.5, (cid, gap)
            continue
        for end, z, room in (((cor["from_x"], cor["from_y"]), cor["from_z"], cor["from_room"]),
                             ((cor["to_x"], cor["to_y"]), cor["to_z"], cor["to_room"])):
            door = _to_edge(end, boxes[room][0]) if room in boxes else end
            assert _on_floor(door, strips), (cid, door)
            near = min((math.dist(door, sec[0][:2]) + math.dist(door, sec[1][:2]), sec[0][2])
                       for s in strips for sec in s)
            assert near[1] == pytest.approx(z), (cid, door)
        for quad, (za, zb) in _quads(strips):
            cx, cy = sum(p[0] for p in quad) / 4, sum(p[1] for p in quad) / 4
            for rid, ((x0, y0, x1, y1), floor) in boxes.items():
                on_level = min(za, zb) - 2.0 <= floor <= max(za, zb) + 2.0 and za == zb
                assert not (on_level and x0 + 1e-6 < cx < x1 - 1e-6 and y0 + 1e-6 < cy < y1 - 1e-6),                     (cid, rid, (cx, cy))
        for s in strips:
            for left, right in s:
                assert 0 < math.dist(left[:2], right[:2]) <= cor["width"] + 1e-6
                assert left[2] == right[2]
                assert min(cor["from_z"], cor["to_z"]) - 1e-6 <= left[2] <= max(cor["from_z"], cor["to_z"]) + 1e-6
