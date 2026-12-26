"""S-453: an ossuary's wall is one flat wall painted in bands (brick, a moulding course, bones);
the cut that splits a face at a band's line keeps its pieces on the face's plane and covers it."""

import numpy as np
import pytest

from core.ter import Vertex
from generators.geometry import _clip_z


def _v(x, z, u=0.0, v=0.0):
    return Vertex(x=x, y=2.0, z=z, nx=0.0, ny=-1.0, nz=0.0, u=u, v=v)


def _area(vs):
    # The face stands in y = 2: its area is the shoelace in x, z.
    return abs(sum(a.x * b.z - b.x * a.z for a, b in zip(vs, vs[1:] + vs[:1]))) / 2


def test_a_wall_face_cut_at_the_band_lines_keeps_its_plane_and_its_area():
    face = [_v(0, 0, 0, 0), _v(4, 0, 4, 0), _v(0, 10, 0, -10)]
    pieces = [_clip_z(face, lo, hi) for lo, hi in ((-1e9, 3.5), (3.5, 5.0), (5.0, 1e9))]
    assert all(len(p) >= 3 for p in pieces)
    assert abs(sum(_area(p) for p in pieces) - _area(face)) < 1e-9
    for p in pieces:
        assert all(abs(v.y - 2.0) < 1e-12 for v in p)
        for v in p:
            # The mapping is carried along the cut: u follows x, v follows -z, as on the face.
            assert abs(v.u - v.x) < 1e-9 and abs(v.v + v.z) < 1e-9
    assert max(v.z for v in pieces[0]) == 3.5 and min(v.z for v in pieces[2]) == 5.0


def test_a_face_wholly_above_a_band_leaves_that_band_empty():
    face = [_v(0, 6), _v(4, 6), _v(0, 9)]
    assert len(_clip_z(face, -1e9, 5.0)) < 3
    assert len(_clip_z(face, 5.0, 1e9)) == 3


def test_a_block_texture_counts_its_courses_and_others_count_none():
    from generators.geometry import _courses_per_tile
    assert _courses_per_tile("tomb_wall") > 0          # the dungeon's brick: bands snap to it
    assert _courses_per_tile("craft_ossuary_wall") == 0


def test_a_cut_a_hair_from_a_corner_adds_no_corner():
    from generators.geometry import _clip_keep
    face = [_v(0, 0), _v(4, 0), _v(0, 10)]
    # A line 0.001 u under the top corner: the corner counts as on it, no sliver is cut off.
    assert len(_clip_keep(face, lambda v: 9.999 - v.z)) == 3


#: Step 487's look: a tomb at these seeds has its ossuaries' three walls, level and curved ceilings.
LOOK_SEEDS = [3, 5, 6, 15]
#: The least height of bones (u) an ossuary keeps under its band, however low its ceiling dips.
LEAST_BONES = 5.0
#: The most a carved skull's length may differ from the band's own scale (a wall holds whole skulls).
SCALE_BOUND = 0.05


def _wall_columns(room, faces, step=1.0):
    """Every ``step`` u along *room*'s walls: the place on the wall, the ceiling's height there,
    and the faces the column crosses as ``(foot, head, material, v at the head)``."""
    (x0, y0, _), (x1, y1, z1) = room.bounds
    if room.outline is None:
        c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        edges = [(c[k], c[(k + 1) % 4], z1, z1) for k in range(4)]
    else:
        o = room.outline
        edges = [(o.verts[i], o.verts[j], z1 - o.drop_at(i), z1 - o.drop_at(j))
                 for loop in o.wall_loops() for i, j in zip(loop, loop[1:] + loop[:1])]
    for a, b, za, zb in edges:
        a, b = np.array(a), np.array(b)
        length = np.hypot(*(b - a))
        if length < 0.05:
            continue
        way = (b - a) / length
        off = faces[1][:, :, :2] - a
        near = np.abs(off @ np.array([-way[1], way[0]])).max(axis=1) <= 0.06
        mats, tris, runs = faces[0][near], faces[1][near], (off @ way)[near]
        for s in np.arange(step / 4, length, step):
            column = []
            for k in np.flatnonzero((runs.min(axis=1) < s) & (runs.max(axis=1) > s)):
                ends = [tris[k, i, 2:] + (s - runs[k, i]) / (runs[k, j] - runs[k, i]) * (tris[k, j, 2:] - tris[k, i, 2:])
                        for i, j in ((0, 1), (1, 2), (2, 0)) if (runs[k, i] - s) * (runs[k, j] - s) < 0]
                if len(ends) == 2:
                    lo, hi = sorted(ends, key=lambda p: p[0])
                    column.append((lo[0], hi[0], mats[k], hi[2]))
            yield a + way * s, za + (zb - za) * s / length, sorted(column, key=lambda c: c[0])


def _band_faults(spec, ter) -> dict:
    """What is wrong with the stone band of each room that has one, on the mesh: by fault, how much."""
    from generators.geometry import WALL_CAP, _corridor_openings
    from generators.textures.recipes import resolve
    from generators.textures.sheet import ossuary_rules
    names = [m.name for m in ter.materials]
    every = [(names[p.material], [(v.x, v.y, v.z, v.u, v.v) for v in (ter.vertices[i] for i in (p.v1, p.v2, p.v3))])
             for p in ter.polygons if 0 <= p.material < len(names)]
    mats, tris = np.array([m for m, _ in every], dtype=object), np.array([t for _, t in every])
    faults = {}

    def fault(room, what, much):
        faults[room.id, what] = faults.get((room.id, what), 0) + much

    banded = [r for r in spec.rooms if r.wall_cap]
    assert banded
    for room in banded:
        lo, hi = np.array(room.bounds[0]) - 0.1, np.array(room.bounds[1]) + 0.1
        inside = ((tris[:, :, :3] >= lo) & (tris[:, :, :3] <= hi)).all(axis=(1, 2))
        faces = mats[inside], tris[inside]
        band = faces[1][faces[0] == room.wall_cap]
        assert len(band)
        # The picture on the band's own faces: how long and how upright a skull comes out.
        ends = {}
        for t in band:
            n = np.cross(t[1, :3] - t[0, :3], t[2, :3] - t[0, :3])
            if np.hypot(*n[:2]) < 2e-3:
                continue
            nx, ny = n[:2] / np.hypot(*n[:2])
            place = np.c_[t[:, :2] @ [-ny, nx], t[:, 2]]
            du, dv = np.linalg.solve(place[1:] - place[0], t[1:, 3:] - t[0, 3:])[0] * WALL_CAP
            if abs(abs(du) - 1) > SCALE_BOUND:
                fault(room, "a skull is stretched", 1)
            if abs(dv) > 0.01:
                fault(room, "the band leans", 1)
            for x, y, _z, u, _v in t:
                ends.setdefault((round(x, 1), round(y, 1)), []).append(((nx, ny), u * 4 % 1))
        # At a corner of the room the band ends between two skulls (four to its picture).
        for at in ends.values():
            if min(np.dot(at[0][0], n) for n, _ in at) < 0.98 and any(0.1 < u < 0.9 for _, u in at):
                fault(room, "a skull is folded round a corner", 1)
        foot = band[:, :, 2].min()
        clear = ossuary_rules()["clear"][resolve(room.wall_material).params["layout"]]
        pitch = 256 / clear["rows"]

        def cut(v):
            """Whether a level cut at *v* of the bones' picture may cross a skull: its row is off the
            sheet's clear ones (``test_texture_structure`` holds those to the picture)."""
            return (v * 256 - clear["from"] + 0.5) % pitch > clear["to"] - clear["from"] + 1
        doors = [(side, c0 - 6.0, c1 + 6.0) for _c, _e, side, c0, c1, _t, _f in _corridor_openings(room, spec)]
        (x0, y0, _), (x1, y1, _) = room.bounds
        plane = {"W": (0, x0), "E": (0, x1), "S": (1, y0), "N": (1, y1)}

        def in_doorway(at):                             # an opening and the splay of its mouth
            return any(abs(at[plane[s][0]] - plane[s][1]) < 0.1 and c0 <= at[1 - plane[s][0]] <= c1
                       for s, c0, c1 in doors)
        for at, ceiling, column in _wall_columns(room, faces):
            here = [m for zlo, zhi, m, _ in column if zlo <= foot + 0.5 * WALL_CAP <= zhi]
            if room.wall_cap not in here and not any(m.endswith("_doorframe_wall") for m in here) \
                    and (here or not in_doorway(at)):
                fault(room, "u of wall without its band", 1)
            for zlo, zhi, m, v in column:
                over = [c for c in column if abs(c[0] - zhi) < 0.03 and c[1] > zhi + 0.01]
                if m != room.wall_material or zhi - zlo < 0.02 or any(c[2] == m for c in over):
                    continue
                if (any(c[2] == room.wall_cap for c in over) or zhi > ceiling - 0.05) and cut(v):
                    fault(room, "u of skulls cut by the band or the ceiling", 1)
    return faults


def _lost_lintels(spec, ter) -> list:
    """The framed doorways of the rooms with a stone band where less than half a stone of lintel
    stands over the opening's middle with wall left above it: ``(room, side, lintel, wall over it)``."""
    from generators.geometry import _corridor_openings, breach_rim_end
    names, lost, seen = [m.name for m in ter.materials], [], 0
    for room in (r for r in spec.rooms if r.wall_cap):
        lo, hi = np.array(room.bounds[0]), np.array(room.bounds[1])
        for cor, end, side, c0, c1, _top, floor in _corridor_openings(room, spec):
            if cor.transition is not None and cor.transition.form == "breach" and breach_rim_end(cor, spec) == end:
                continue
            axis, at = {"W": (0, lo[0]), "E": (0, hi[0]), "S": (1, lo[1]), "N": (1, hi[1])}[side]
            mid, column = (c0 + c1) / 2 + 0.013, []
            for p in ter.polygons:
                t = np.array([(v.x, v.y, v.z) for v in (ter.vertices[i] for i in (p.v1, p.v2, p.v3))])
                if np.abs(t[:, axis] - at).max() > 0.06 or t[:, 2].min() < floor - 0.1 or t[:, 2].max() > hi[2] + 0.1:
                    continue
                s = t[:, 1 - axis] - mid
                ends = [t[i, 2] + (t[j, 2] - t[i, 2]) * s[i] / (s[i] - s[j])
                        for i, j in ((0, 1), (1, 2), (2, 0)) if s[i] * s[j] < 0]
                if len(ends) == 2:
                    column.append((names[p.material] == room.door_surround, max(ends) - min(ends)))
            stone, over = (sum(h for framed, h in column if framed is k) for k in (True, False))
            seen += 1
            if stone < 4.0 and over > 0.05:
                lost.append((room.id, side, round(float(stone), 2), round(float(over), 2)))
    assert seen
    return lost


def _bone_heights(spec, ter) -> dict:
    """How high the bones stand under the stone band of each room that has one: over the middle
    column of the wall that shows its band, bare of a doorway's stone."""
    names, out = [m.name for m in ter.materials], {}
    mats = np.array([names[p.material] for p in ter.polygons], dtype=object)
    tris = np.array([[(v.x, v.y, v.z, v.u, v.v) for v in (ter.vertices[i] for i in (p.v1, p.v2, p.v3))]
                     for p in ter.polygons])
    for room in (r for r in spec.rooms if r.wall_cap):
        lo, hi = np.array(room.bounds[0]) - 0.1, np.array(room.bounds[1]) + 0.1
        inside = ((tris[:, :, :3] >= lo) & (tris[:, :, :3] <= hi)).all(axis=(1, 2))
        tall = []
        for _at, _ceiling, column in _wall_columns(room, (mats[inside], tris[inside])):
            here = [m for _lo, _hi, m, _ in column]
            if room.wall_cap in here and not any(m.endswith("_doorframe_wall") for m in here):
                spans = [(a, b) for a, b, m, _ in column if m == room.wall_material]
                tall.append(max(b for _, b in spans) - min(a for a, _ in spans) if spans else 0.0)
        assert tall, room.id
        out[room.id] = round(float(np.median(tall)), 2)
    return out


def _tomb(seed):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.backends import backend_for
    from generators.builder import assign_texel_densities
    spec = plan_to_spec(ZonePlan(name="bands", zone_type="dungeon", dungeon_theme="tomb", layout="graph",
                                 room_count=12, size="medium").validate(), seed=seed)
    assign_texel_densities(spec)
    return spec, backend_for(spec.zone_type).build(spec, "ter_bands", 2)


@pytest.mark.parametrize("seed", LOOK_SEEDS)
def test_the_stone_band_runs_whole_round_the_room(seed):
    """S-487-Req-7, S-487-Req-8, on the mesh of the look's zones: the band stops only at a doorway
    and its stone, stands level and at its own scale, turns a corner between two skulls, and
    neither it nor the ceiling cuts a skull of the wall; and no doorway loses its lintel to it.
    No shared build has these seeds; only the mesh is built, not the textures."""
    spec, ter = _tomb(seed)
    assert _band_faults(spec, ter) == {}
    assert _lost_lintels(spec, ter) == []
    assert min(_bone_heights(spec, ter).values()) >= LEAST_BONES


@pytest.mark.parametrize("seed", [4, 17])
def test_a_low_band_leaves_a_doorway_its_lintel(seed):
    """Tombs whose ``room_1`` ceiling dips so low that the level band crosses the doorways: the
    lintel stands through the band into the brick over it (S-487 task 8)."""
    spec, ter = _tomb(seed)
    assert _lost_lintels(spec, ter) == []
    assert min(_bone_heights(spec, ter).values()) >= LEAST_BONES


def test_a_low_ossuary_stands_its_bones_on_the_floor():
    """``districts_switchback``'s ossuary is 16 u high under a dipping ceiling: no shelf leaves
    enough bones, so it has none, and the band still runs whole. Only the mesh is built."""
    from scripts import equiv
    from generators.backends import backend_for
    from generators.builder import assign_texel_densities
    case = next(c for c in equiv.full_list() if c.name == "districts_switchback")
    spec = equiv._factory(case)(case.seed)
    assign_texel_densities(spec)
    ter = backend_for(spec.zone_type).build(spec, "ter_bands", 2)
    assert min(_bone_heights(spec, ter).values()) > 9.0         # with a shelf under them, 7 u at most
    assert _band_faults(spec, ter) == {}
