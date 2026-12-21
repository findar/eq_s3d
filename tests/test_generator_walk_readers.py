"""Step 87 task 1 (S-87-Req-1): the readers in ``generators/`` that build a walk surface of their
own build it with the zone's spec, as the gate does, so a shown Feature top (step 43) is not
floor: ``mapgeom.extract_outline`` when no surface is handed in, the wilderness
``bowl.check_bowl``, and in ``analyzer.bowl_gate`` ``bowl_report``, which calls it, and
``_reached_faces``.

An outdoor dungeon carries both: the wilderness bowl and the rooms' Features on one TER. Each
reader's surface is caught where it seeds its flood.
"""

import pytest

import analyzer.traverse as traverse
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer import bowl_gate
from analyzer.traverse import AgentModel, build_walk_surface
from generators import mapgeom
from generators import outdoor_dungeon as od
from generators.geometry import feature_top_faces
from generators.wilderness import build as wbuild
from generators.wilderness.bowl import check_bowl


class _Caught(Exception):
    pass


def _top_floor(surf, spec) -> int:
    """How many of ``surf``'s standable faces are a shown Feature top of ``spec``."""
    tops = feature_top_faces(surf.verts[surf.faces], surf.normals[:, 2] > 0, spec)
    return int((surf.standable & tops).sum())


@pytest.fixture(scope="module")
def zone():
    """A hewn temple outdoor dungeon (seed 1) whose Features show tops, and its TER."""
    spec = plan_to_spec(ZonePlan(name="gr", zone_type="outdoor_dungeon", room_count=5, layout="graph",
                                 walls="hewn", dungeon_theme="temple", features="normal",
                                 verticality="flat").validate(), seed=1)
    ter = od.build_outdoor_dungeon_ter(spec, "gr.ter", 2)
    assert _top_floor(build_walk_surface(ter, AgentModel()), spec) > 0, \
        "without the spec a Feature top reads as floor"
    return spec, ter


@pytest.fixture
def caught(monkeypatch):
    """The surface each reader floods, caught at its seed face."""
    surfaces = []

    def catch(surf, *_a, **_k):
        surfaces.append(surf)
        raise _Caught

    monkeypatch.setattr(mapgeom, "seed_face_for", catch)
    monkeypatch.setattr(traverse, "_nearest_standable_face", catch)
    return surfaces


READERS = {
    "mapgeom.extract_outline": lambda spec, ter: mapgeom.extract_outline(ter, spec.safe_point, spec=spec),
    "bowl.check_bowl": lambda spec, ter: check_bowl(*_land(spec), ter=ter, spec=spec),
    "bowl_gate.bowl_report": lambda spec, ter: bowl_gate.bowl_report(spec, ter),
    "bowl_gate._reached_faces": lambda spec, ter: bowl_gate._reached_faces(spec, ter, AgentModel()),
}


def _land(spec):
    land = wbuild.landscape_for(spec)
    return land.bowl, land.synth, land.matrix


@pytest.mark.parametrize("name", sorted(READERS))
def test_a_feature_top_is_not_floor(zone, caught, name):
    spec, ter = zone
    with pytest.raises(_Caught):
        READERS[name](spec, ter)
    assert caught[0].standable.any()
    assert _top_floor(caught[0], spec) == 0
