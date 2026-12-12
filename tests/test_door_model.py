"""
tests/test_door_model.py
------------------------
Our own door (step 423, S-423-Req-1, ``generators/door_model.py``): a low-poly board door the
build packs in the zone's ``.eqg`` under the name the ``doors`` row writes.
"""

from __future__ import annotations

import pytest

from core.ter import MAGIC_MODEL, TerFile
from generators import door_model as own
from generators import semantics


def test_a_row_names_the_packed_file_upper_cased_without_mod():
    """Stock: PEQ's arena rows name ``OBJ_ARENADOORRT`` for ``obj_arenadoorrt.mod`` in
    ``arena.eqg`` (the module docstring has the proof), and EQEmu holds 31 characters."""
    for a in (1, 84, 100, 800, 2500):
        stem = own.model_stem(a)
        assert own.model_file(a).upper() == stem + ".MOD"
        assert len(stem) <= own.MAX_NAME
    assert own.door_pick(18.0, 15.0).model == "OBJ_EQSDOOR_084"


def test_the_model_is_hinged_at_its_origin_low_poly_and_solid():
    """One leaf in BBDOOR1's frame (hinge on the Z axis, latch on -y, x in [-1, 0] plus the
    battens, foot at 0), under 100 triangles, every face solid, and it round-trips."""
    m = own.door_model(84, "lava_forge")
    got = own.measure(m)
    assert got["triangles"] < own.MAX_TRIANGLES and got["solid"]
    lo, hi = got["min"], got["max"]
    assert (lo[1], hi[1]) == pytest.approx((-own.WIDTH, 0.0))
    assert (lo[2], hi[2]) == pytest.approx((0.0, own.WIDTH * 0.84))
    assert lo[0] < -own.THICKNESS + 1e-6 and hi[0] > 0.0          # the battens stand proud
    assert m.magic == MAGIC_MODEL and m.name == own.model_file(84)
    assert [x.properties[0].value_s for x in m.materials] == [own.texture_name("lava_forge")]
    raw = m.to_bytes()
    assert TerFile.from_bytes(raw, name=m.name).to_bytes() == raw


#: Every doorway a race's corridor cuts (``semantics.corridor_size``), and some others.
DOORWAYS = sorted({semantics.corridor_size(r) for r in ("", *semantics.RACE_HEIGHT)}
                  | {(50.0, 50.0), (70.0, 50.0), (400.0, 50.0), (40.0, 320.0), (18.0, 15.0)})


@pytest.mark.parametrize("width, height", DOORWAYS)
def test_a_doorway_takes_a_door_that_fills_it(width, height):
    """The leaves span the width to half a per cent of a leaf, the top meets the lintel and
    under 1.5 % of the door is below the floor; a doorway more than 1.5 times as wide as tall
    takes two leaves."""
    p = own.door_pick(width, height)
    assert p.leaves == (2 if width > 1.5 * height else 1)
    leaf = own.WIDTH * p.scale
    assert abs(p.leaves * leaf - width) <= p.leaves * own.WIDTH * 0.005 + 1e-9
    tall = p.top * p.scale
    assert tall - p.sink == pytest.approx(height)
    assert 0.0 <= p.sink <= 0.015 * tall
    assert p.model == own.model_stem(round(100 * p.top / own.WIDTH))


def test_a_race_dungeon_packs_one_door_model_and_its_wood():
    """Every race's corridor has one shape, so its Gates share one model; no Gates, nothing."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.zone_spec import ZoneSpec

    assert not own.doors_for(ZoneSpec(name="x"), 1)
    spec = plan_to_spec(ZonePlan(name="d", zone_type="dungeon", room_count=8, layout="graph",
                                 dungeon_theme="lava_forge", dungeon_race="goblin",
                                 locks=2).validate(), seed=5)
    built = own.doors_for(spec, 5)
    assert len(built.models) == 1 and list(built.textures) == [own.texture_name("lava_forge")]
    rows = {own.door_pick(*wh).model for wh in own.gate_doorways(spec).values()}
    assert {f[:-4].upper() for f in built.models} == rows
