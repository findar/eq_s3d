"""The ``EQTZ`` zones' reader (text zones step 185, task 1): ``core.zon.ZonText``
and ``core.terrain_dat``, on a hand-built tile, then on the stock cryptofshade
when ``EQ_PATH`` names an install."""

import math
import os
import struct
from pathlib import Path

import numpy as np
import pytest

from core.terrain_dat import EqtzZone, TerrainDat, parse_tog
from core.zon import ZonFile, ZonText, read_zon

HEADER = b"""EQTZP\r
*NAME tiny\r
*MINLNG -1 *MAXLNG 0\r
*MINLAT -1 *MAXLAT 0\r
*MIN_EXTENTS -20.000 -20.000 -5.000\r
*MAX_EXTENTS 20.000 20.000 5.000\r
*UNITSPERVERT 10.00\r
*QUADSPERTILE 2\r
*VERSION 4\r
"""

TOG = b"""*BEGIN_OBJECTGROUP
\t*BEGIN_OBJECT
\t\t*NAME     \tOBJ_Step
\t\t*POSITION \t1.0000 \t0.0000 \t2.0000
\t\t*ROTATION \t0.0000\t \t0.0000\t \t90.0000
\t\t*SCALE    \t2.0000\t
\t\t*FILE     \tLIT     \tstep01.lit
\t*END_OBJECT
*END_OBJECTGROUP
"""


def _s(text: str) -> bytes:
    return text.encode() + b"\x00"


def _tile(lng, lat, heights, flags, placeables=(), areas=(), togs=()) -> bytes:
    q = int(math.isqrt(len(flags)))
    nv = (q + 1) ** 2
    out = struct.pack("<iiI", lng, lat, 7)
    out += struct.pack(f"<{nv}f", *heights) + bytes(8 * nv) + bytes(flags)
    out += struct.pack("<fi", -1000.0, 1) + struct.pack("<b", 0) + struct.pack("<f", 0.0)
    out += struct.pack("<I", 2) + _s("grass") + _s("dirt") + struct.pack("<I", 2) + bytes(4)
    out += struct.pack("<I", len(placeables))
    for model, xyz, rot in placeables:
        out += _s(model) + _s("") + struct.pack("<ii", lng, lat)
        out += struct.pack("<9f", *xyz, *rot, 1.0, 1.0, 1.0) + b"\x00"
    out += struct.pack("<I", len(areas))
    for name, xyz, size, *more in areas:                 # more: rot, then the type
        rot, kind = (more + [(0, 0, 0), 1][len(more):])[:2]
        out += _s(name) + struct.pack("<i", kind) + _s("") + struct.pack("<ii", lng, lat)
        out += struct.pack("<12f", *xyz, *rot, 1, 1, 1, *size)
    out += struct.pack("<I", 1) + _s("torch") + _s("campfire") + struct.pack("<bii", 0, lng, lat)
    out += struct.pack("<10f", *([0.0] * 9), 25.0)
    out += struct.pack("<I", len(togs))
    for name, xyz, rot in togs:
        out += _s(name) + struct.pack("<ii", lng, lat)
        out += struct.pack("<10f", *xyz, *rot, 1.0, 1.0, 1.0, 0.0)
    return out


def _dat(tiles) -> bytes:
    return struct.pack("<III", 0, 0, 12) + _s("base.dds") + struct.pack("<I", len(tiles)) + \
        b"".join(tiles)


def _zone():
    # lat 100000 -> x 0..20; lng 99999 -> y -20..0. Heights rise with the row (x).
    heights = [0.0, 0.0, 0.0, 10.0, 10.0, 10.0, 20.0, 20.0, 20.0]
    t = _tile(99999, 100000, heights, [0, 1, 0, 0],
              placeables=[("OBJ_Rock", (5.0, 5.0, 1.0), (0.0, 0.0, 0.0))],
              areas=[("AWT_pool", (4.0, 6.0, -1.0), (8.0, 2.0, 4.0))],
              togs=[("tiny_hall", (3.0, 4.0, 5.0), (0.0, 0.0, 0.0))])
    files = {"tiny.dat": _dat([t]), "tiny_hall.tog": TOG}
    return EqtzZone.from_archive(HEADER, lambda n: files.get(n.lower()))


def test_header_reads_the_grid():
    h = ZonText.from_bytes(HEADER)
    assert (h.name, h.min_lng, h.max_lat, h.quads_per_tile) == ("tiny", -1, 0, 2)
    assert h.units_per_vert == 10.0 and h.tile_size == 20.0
    assert h.min_extents == (-20.0, -20.0, -5.0) and h.dat_name == "tiny.dat"
    assert isinstance(read_zon(HEADER), ZonText)
    assert isinstance(read_zon(ZonFile().to_bytes()), ZonFile)
    with pytest.raises(ValueError):
        ZonFile.from_bytes(HEADER)


def test_tog_objects():
    (o,) = parse_tog(TOG)
    assert (o.model, o.x, o.z, o.rot[2], o.scale) == ("obj_step", 1.0, 2.0, 90.0, 2.0)


def test_tile_reads_to_the_end_and_meshes_without_its_hole():
    z = _zone()
    (t,) = z.dat.tiles
    assert t.placeables[0].model == "obj_rock" and t.togs[0].name == "tiny_hall"
    assert t.areas[0].name == "AWT_pool"
    assert z.tile_origin(t) == (0.0, -20.0)
    v, f = z.terrain_mesh()
    assert len(f) == 2 * 3                     # four quads, one a hole
    assert v[:, 0].min() == 0.0 and v[:, 0].max() == 20.0
    assert v[:, 1].min() == -20.0 and v[:, 1].max() == 0.0
    # height follows the row, which steps x
    assert np.allclose(v[:, 2], v[:, 0])
    # faces wind up, as the server's
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    assert (n[:, 2] > 0).all()


def test_placements_sit_where_the_server_puts_them():
    z = _zone()
    (t,) = z.dat.tiles
    # a placeable's spot is lifted by the terrain under it: row = y / u, so 5 u up
    assert z.height_at(t, 5.0, 5.0) == pytest.approx(5.0)
    rock, step = z.placements()
    p = rock.transform(np.zeros((1, 3)))[0]
    # tile corner (start_y, start_x) plus the spot, then x and y swapped
    assert p == pytest.approx([0.0 + 5.0, -20.0 + 5.0, 1.0 + 5.0])
    # the tog object turned 90 deg about its own spot, scaled 2, in the group at (3, 4, 5)
    q = step.transform(np.array([[1.0, 0.0, 0.0]]))[0]
    assert q == pytest.approx([0.0 + 4.0 + 2.0, -20.0 + 3.0 + 1.0, 5.0 + 2.0], abs=1e-4)
    (r,) = z.regions()
    assert (r.center_x, r.center_y, r.center_z) == pytest.approx((6.0, -16.0, -1.0 + 6.0))
    assert (r.extend_x, r.extend_y, r.extend_z) == (1.0, 4.0, 2.0)



def _server_obb_contains(rec, p):
    """EQEmu's ``OrientedBoundingBox::ContainsPoint`` for a ``.wtr`` v2 record
    (type, pos[3], rot[3] deg, scale[3], extents[3]): inverse(T * S * Rz Ry Rx) * p."""
    k = 3.14159 / 180
    rz = rec[6] * k                                   # this record turns about z only
    m = np.diag(rec[7:10]) @ np.array([[math.cos(rz), -math.sin(rz), 0],
                                       [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    local = np.linalg.solve(m, np.asarray(p, float) - rec[1:4])
    return bool((np.abs(local) <= np.asarray(rec[10:13]) + 1e-3).all())


def _in_region(r, p):
    c, s = math.cos(r.rotation), math.sin(r.rotation)
    dx, dy, dz = p[0] - r.center_x, p[1] - r.center_y, p[2] - r.center_z
    lx, ly = c * dx + s * dy, -s * dx + c * dy
    return bool(abs(lx) <= r.extend_x + 1e-3 and abs(ly) <= r.extend_y + 1e-3 and
                abs(dz) <= r.extend_z + 1e-3)


def test_water_is_the_servers_box_mirrored_into_the_terrain_frame():
    """Commonlands' lake (S-206): its ``.dat`` area and the box the local server's
    ``maps/water/commonlands.wtr`` holds for it. The ``.wtr`` frame has x and y
    swapped against the terrain's, so the region is that box mirrored across x = y,
    its turn about z reversed; every point agrees, the lake's far corners included."""
    header = HEADER.replace(b"*UNITSPERVERT 10.00", b"*UNITSPERVERT 8.00") \
        .replace(b"*QUADSPERTILE 2", b"*QUADSPERTILE 16")
    q = 16
    t = _tile(100002, 100019, [-132.68498] * (q + 1) ** 2, [0] * q * q,
              areas=[("AWT_lake", (29.064096, 5.004360, 41.871208), (370.0, 640.0, 100.0),
                      (0.0, 0.0, -15.0))])
    files = {"tiny.dat": _dat([t])}
    z = EqtzZone.from_archive(header, lambda n: files.get(n.lower()))
    wtr = np.array([1, 285.06409, 2437.00439, -90.81378, 0, 0, -15, 1, 1, 1, 185, 320, 50])
    (r,) = z.regions()
    assert (r.center_x, r.center_y, r.center_z) == pytest.approx((2437.0044, 285.0641, -90.8138),
                                                                abs=1e-3)
    assert (r.extend_x, r.extend_y, r.extend_z) == pytest.approx((320.0, 185.0, 50.0))
    assert r.rotation == pytest.approx(math.radians(15.0))
    k = math.radians(-15.0)
    for lx, ly, lz, inside in [(0, 0, 0, True), (180, 310, 45, True), (-180, 310, -45, True),
                               (180, -310, 0, True), (195, 310, 0, False), (0, 330, 0, False)]:
        p = wtr[1:4] + [lx * math.cos(k) - ly * math.sin(k), lx * math.sin(k) + ly * math.cos(k), lz]
        assert _server_obb_contains(wtr, p) is inside
        assert _in_region(r, (p[1], p[0], p[2])) is inside        # mirrored into the terrain frame


def test_an_area_is_water_or_lava_by_its_type_where_its_name_says_neither():
    """Direwind's areas (S-210) and the types the local server's
    ``maps/water/direwind.wtr`` gives them: ``water_a`` (type 9) is water and
    ``lava`` (type 7) lava, as zone-utilities' ``awater`` reads a name without a
    known prefix; ``ATP_1`` keeps its name; a nameless area is none."""
    header = HEADER.replace(b"*UNITSPERVERT 10.00", b"*UNITSPERVERT 8.00") \
        .replace(b"*QUADSPERTILE 2", b"*QUADSPERTILE 16")
    nv, nq = 17 * 17, 16 * 16
    tiles = [_tile(99993, 99993, [200.0] * nv, [0] * nq,
                   areas=[("water_a", (5.0, 90.0, 3.7697606), (249.0, 290.0, 20.0), (0, 0, 0), 9)]),
             _tile(100022, 99995, [375.0] * nv, [0] * nq,
                   areas=[("lava", (65.359489, 79.737122, -18.0), (375.0, 375.0, 20.0), (0, 0, 0), 7),
                          ("ATP_1", (4.5, 73.4, 0.0), (100.0, 20.0, 250.0), (0, 0, 0), 0),
                          ("", (1.0, 1.0, 0.0), (10.0, 10.0, 10.0), (0, 0, 0), 10)])]
    files = {"tiny.dat": _dat(tiles)}
    z = EqtzZone.from_archive(header, lambda n: files.get(n.lower()))
    assert [a.type for t in z.dat.tiles for a in t.areas] == [9, 7, 0, 10]
    water, lava, line, nameless = z.regions()
    assert (water.name, lava.name, line.name, nameless.name) == \
        ("AWT_water_a", "ALV_lava", "ATP_1", "")
    # where the server's boxes are (type 1 water, 2 lava; centre y, x, z)
    for r, wtr in [(water, (-891.0, -806.0, 203.76976)), (lava, (2881.35938, -560.26288, 357.0))]:
        assert (r.center_y, r.center_x, r.center_z) == pytest.approx(wtr, abs=1e-3)


def test_ground_is_the_mesh_and_none_over_a_hole_or_off_the_tiles():
    z = _zone()
    v, f = z.terrain_mesh()
    c = v[f].mean(axis=1)
    assert np.allclose(z.ground_at(c[:, 0], c[:, 1]), c[:, 2])
    # quad (row 0, col 1) is the hole: x 0..10, y -10..0; (50, 50) is off the tile
    assert np.isnan(z.ground_at(np.array([5.0, 50.0]), np.array([-5.0, 50.0]))).all()


def test_a_dat_read_short_of_its_end_is_an_error():
    with pytest.raises(ValueError):
        TerrainDat.from_bytes(_dat([]) + b"\x00", 2)


EQ = Path(os.environ.get("EQ_PATH", r"F:\everquest_rof2"))


@pytest.mark.skipif(not (EQ / "cryptofshade.eqg").exists(), reason="no EQ install")
def test_stock_cryptofshade():
    from core.pfs import PfsArchive
    arc = PfsArchive.from_file(EQ / "cryptofshade.eqg")
    names = {f.name.lower(): f.name for f in arc.files}
    z = EqtzZone.from_archive(arc.get(names["hillsofshade.zon"]),
                              lambda n: arc.get(names[n.lower()]) if n.lower() in names else None)
    assert z.header.name == "hillsofshade" and len(z.dat.tiles) == 383
    pl = z.placements()
    assert len(pl) == 492 and all(p.model + ".mod" in names for p in pl)
    v, f = z.terrain_mesh()
    assert len(f) == 383 * 512 - 2 * 48         # 48 hole quads
    # the crypt is under the hills, its pieces within the zone's extents
    pts = np.concatenate([p.transform(np.zeros((1, 3))) for p in pl])
    lo, hi = v.min(0), v.max(0)
    assert (pts[:, :2] >= lo[:2]).all() and (pts[:, :2] <= hi[:2]).all()
