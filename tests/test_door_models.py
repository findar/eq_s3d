"""
tests/test_door_models.py
-------------------------
Door models in builds with Gates (export spec task 5; Requirements 3.3, 5; step 423).

- A build packs our own door (``generators.door_model``): its models and wood in the archive,
  not in the ZON, the same with or without an install, and no stock door model.
- A build with no Gates gets no Door model (its bytes are the goldens' in
  ``tests/test_layout_engine.py``).
"""

from __future__ import annotations

import hashlib

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.rof2check import check_eqg
from analyzer.traverse import validate
from core.pfs import PfsArchive
from core.zon import ZonFile
from generators.builder import ZoneBuilder
from tests.test_layout_engine import GOLDENS

#: A build with Locks 2 (``temple_locks``). Its no-install bytes are test_layout_engine's, read
#: from there: a copy kept here was twice left behind when that one was recaptured.
GATED = (dict(zone_type="dungeon", room_count=9, locks=2, dungeon_theme="temple",
              dungeon_race="troll", verticality="dramatic", layout="classic"), 11)


def _gated_spec(name="door"):
    fields, seed = GATED
    return plan_to_spec(ZonePlan(name=name, **fields).validate(), seed=seed)


def _hash(path) -> str:
    return hashlib.sha256(path.read_bytes()[:-4]).hexdigest()


def _zon(arc: PfsArchive) -> ZonFile:
    name = next(f for f in arc.list_files() if f.lower().endswith(".zon"))
    return ZonFile.from_bytes(arc.get(name))


@pytest.mark.slow
def test_no_install_build_packs_our_door(tmp_path, monkeypatch):
    """No install: the build with Gates packs our own door all the same (step 423), with no
    ``doors_none`` warning."""
    monkeypatch.setenv("EQ_PATH", str(tmp_path / "no_install_here"))
    result = ZoneBuilder(_gated_spec("g_temple_locks")).build(output_dir=tmp_path / "out",
                                                              write_glb=False)
    assert GOLDENS["temple_locks"][:2] == GATED
    assert _hash(result.eqg_path) == GOLDENS["temple_locks"][3]
    assert not any(w.startswith("doors_none") for w in result.warnings)


@pytest.mark.slow
def test_a_build_with_gates_packs_our_door_unlisted(tmp_path, monkeypatch):
    """Locks 2 (step 423): our door model of each Gate's doorway shape and its wood are packed,
    under the names the doors rows write, and the ZON doesn't list them (stock lists no door
    model it doesn't place); no stock door is packed; the build passes the format check and the
    gate, and with no install it is the same build."""
    from generators import door_model as own
    from generators.sqlexport import export_sql

    spec = _gated_spec()
    assert len(spec.gates) == 2
    result = ZoneBuilder(spec).build(output_dir=tmp_path / "with", write_glb=False)
    assert not any(w.startswith("doors_none") for w in result.warnings)
    arc = PfsArchive.from_file(result.eqg_path)
    names = {n.lower() for n in arc.list_files()}
    rows = {line.split(" VALUES (")[1].split(", ")[3].strip("'")
            for line in export_sql(spec, "arena", bounds_min_z=0.0).splitlines()
            if line.startswith("INSERT INTO doors")}
    assert rows and {r.lower() + ".mod" for r in rows} <= names
    assert own.texture_name("temple") in names
    assert all(n.startswith(own.PREFIX.lower()) for n in names               # no stock door
               if n.startswith("obj_") and n.endswith(".mod"))
    zon = _zon(arc)
    assert not any(own.PREFIX.lower() in m.lower() for m in zon.models)

    assert check_eqg(result.eqg_path, spec, sidecar_path=result.sidecar_path).passed
    rep = validate(result.eqg_path, spec=spec, check_corridors=True)
    assert rep.passed and rep.corridors_passed

    monkeypatch.setenv("EQ_PATH", str(tmp_path / "no_install_here"))
    plain = ZoneBuilder(_gated_spec()).build(output_dir=tmp_path / "without", write_glb=False)
    plain_arc = PfsArchive.from_file(plain.eqg_path)
    assert sorted(plain_arc.list_files()) == sorted(arc.list_files())
    assert all(plain_arc.get(n) == arc.get(n) for n in arc.list_files())
