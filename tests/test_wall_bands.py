"""S-453: an ossuary's wall is one flat wall painted in bands (brick, a moulding course, bones);
the cut that splits a face at a band's line keeps its pieces on the face's plane and covers it."""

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
