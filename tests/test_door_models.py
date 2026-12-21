"""
tests/test_door_models.py
-------------------------
Door models in builds with Gates (export spec task 5; Requirements 3.3, 5; step 55).

- Each Gate's doorway takes the stock door of the zone's theme that fits it best
  (``doors.pick``), ``BBDOOR1`` the fallback.
- Since step 423 a build packs our own door instead (``generators.door_model``): its models
  and wood in the archive, not in the ZON, the same with or without an install, and the TER is
  the build's own either way. ``doors.doors_for`` (the stock import) is no longer called by the
  build; its tests below keep the catalogue's own behaviour.
- A build with no Gates gets no Door model (its bytes are the goldens' in
  ``tests/test_layout_engine.py``).

Builds that hold the client's art live in ``tmp_path`` only.
"""

from __future__ import annotations

import hashlib

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import VALID_DUNGEON_THEMES, ZonePlan
from analyzer.rof2check import check_eqg
from analyzer.traverse import validate
from core.pfs import PfsArchive
from core.ter import TerFile
from core.zon import ZonFile
from generators import doors, semantics
from generators.builder import ZoneBuilder
from generators.decor.stock import eq_path_from_env
from generators.zone_spec import GateSpec, ZoneSpec
from tests.test_layout_engine import GOLDENS

EQ = eq_path_from_env()
needs_install = pytest.mark.skipif(EQ is None, reason="EQ_PATH is not set (no EQ install to read)")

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


def test_the_names_the_sql_writes():
    """The doors rows name the packed file without ``.mod``, upper-cased (archive
    decision 8), and the width the SQL scales by is the model's."""
    assert doors.DOOR_MODEL == "OBJ_BBDOOR1"
    assert doors.DOOR_FILE.upper() == doors.DOOR_MODEL + ".MOD"
    assert doors.DOOR_WIDTH == 10.0
    assert doors.model_file(doors.DOOR_KEY) == doors.DOOR_FILE
    for key in doors.load_catalogue():
        assert doors.model_file(key).upper() == doors.model_name(key) + ".MOD"


def test_a_doorway_takes_its_themes_closest_fit():
    """Steps 55 and 105 (S-55-Req-1, S-105-Req-1): of the theme's stock doors, the one least
    stretched from its own shape (``doors.stretch``: its scale either way plus its sunk
    share) once it spans the width (one leaf or two); none of the theme fitting, BBDOOR1;
    BBDOOR1 not fitting, the least stretched of any theme."""
    cat = doors.load_catalogue()
    p = doors.pick(18.0, 15.0, "tomb")
    assert "tomb" in cat[p.key]["themes"] and 1.0 <= p.fit <= 1 / (1 - doors.MAX_SINK)
    for key, m in cat.items():                     # nothing of the theme fits better
        for n in doors.LEAVES:
            q = doors._fit(key, m, 18.0, 15.0, n, cat)
            if q is not None and "tomb" in m["themes"]:
                assert round(doors.stretch(q), 6) >= round(doors.stretch(p), 6)
    assert doors.pick(30.0, 25.0).key == doors.DOOR_KEY          # no theme: the fallback
    tall = doors.pick(70.0, 50.0)                                 # BBDOOR1 is too squat
    assert tall.key != doors.DOOR_KEY and tall.fit >= 1.0 and tall.leaves == 2
    assert doors.pick(70.0, 50.0, "no_such_theme") == tall


def test_a_giants_doorway_takes_a_wide_door_not_a_small_one_scaled_up():
    """Step 105 (S-105-Req-1): a fortress giant's 66 x 55 doorway took ``KNDOOR102`` (10 wide)
    at ``size`` 660; it now takes the theme's 20-wide ``CDDOOR102`` at 330, still spanning
    the width and standing floor to lintel."""
    w, h = semantics.corridor_size("giant")
    assert (w, h) == (66.0, 55.0)
    p = doors.pick(w, h, "fortress")
    assert (p.key, p.leaves, p.size) == ("CDDOOR102", 1, 330)
    assert p.fit <= 1 / (1 - doors.MAX_SINK)
    small = doors._fit("KNDOOR102", doors.load_catalogue()["KNDOOR102"], w, h, 1,
                       doors.load_catalogue())
    assert small is None                       # size 660: past doors.MAX_SCALE (step 171)


def test_no_door_is_scaled_far_past_its_own_width():
    """Step 171 (S-171-Req-1): at every doorway the layout cuts, in every theme, the door's
    ``size`` is at most ``MAX_SCALE`` times its model's own. Before, a lava_forge giant's
    66-wide doorway took the theme's 10-wide ``SOLDOOR1`` at ``size`` 660 (and tomb,
    corrupted_sanctum, mine_delve and sunken_ruin 14-wide doors at 471 to 549); the theme
    having no wide enough model, it now takes the nearest wide one of another theme, two
    leaves of the 32-wide ``KATDOOR303A`` at 103 (step 173 gave those themes wide doors of
    their own: ``test_a_giants_doorway_takes_its_themes_own_wide_door``)."""
    for theme in sorted(VALID_DUNGEON_THEMES):
        for w, h in DOORWAYS:
            p = doors.pick(w, h, theme)
            if p is None:                          # step 307: a mine's wide doorway, left open
                assert doors.leaves_open(theme), (theme, w, h)
                continue
            assert p.size <= 100 * doors.MAX_SCALE, (theme, w, h, p)
    p = doors.pick(66.0, 55.0, "temple")
    assert (p.key, p.leaves, p.size) == ("KATDOOR303A", 2, 103)
    assert doors.pick(66.0, 55.0, "no_such_theme") == p          # the nearest wide model


#: Step 173: the wide door each theme's giant and dragon doorways take, where step 171 gave
#: them all the temple's ``KATDOOR303A``, and the stock zone it comes from.
OWN_WIDE = {
    "corrupted_sanctum": ("HPCDRIN400", 2),      # hateplaneb, the Plane of Hate's cathedral
    "lava_forge": ("SOLTEMPDOOR101", 1),         # soltemple, the Temple of Solusek Ro
    "sunken_ruin": ("DKTEMPLEDRB400", 1),        # dulak, Dulak's Harbor's temple
    "tomb": ("DNDOOR202", 2),                    # necropolis, the Dragon Necropolis
}


@pytest.mark.parametrize("theme", sorted(OWN_WIDE))
def test_a_giants_doorway_takes_its_themes_own_wide_door(theme):
    """Step 173 (S-173-Req-1): a giant's 66 x 55 and a dragon's 63 x 52.5 doorway in
    corrupted_sanctum, lava_forge, sunken_ruin and tomb take a wide stock door of the theme's
    own (``rules/doors/themes.toml`` [wide]); not the temple's ``KATDOOR303A`` they took.
    (mine_delve took its kin cave's until step 307: ``test_a_mines_wide_doorway_is_left_open``.)"""
    cat = doors.load_catalogue()
    key, leaves = OWN_WIDE[theme]
    own = doors.kin(theme) or (theme,)
    for race in ("giant", "dragon"):
        w, h = semantics.corridor_size(race)
        p = doors.pick(w, h, theme)
        assert (p.key, p.leaves) == (key, leaves), (theme, race, p)
        assert any(t in cat[p.key]["themes"] for t in own), (theme, race, p.key)
        assert p.size <= 100 * doors.MAX_SCALE and p.fit <= 1 / (1 - doors.MAX_SINK)


def test_a_mines_wide_doorway_is_left_open():
    """Step 307 (S-307-Req-1): no stock mine zone, Classic to RoF2, holds a door that spans a
    giant's or dragon's doorway (the survey is in the step's commit), so mine_delve's are left
    open (``pick`` is ``None``) where they took cave's ``DOOR620X20``; its narrower doorways
    keep a door of its own, and no other theme leaves a doorway open."""
    cat = doors.load_catalogue()
    assert doors.leaves_open("mine_delve") and doors.kin("mine_delve") == ()
    assert [t for t in sorted(VALID_DUNGEON_THEMES) if doors.leaves_open(t)] == ["mine_delve"]
    for race in ("giant", "dragon"):
        assert doors.pick(*semantics.corridor_size(race), "mine_delve") is None, race
    for w, h in DOORWAYS:
        if w < 60:
            p = doors.pick(w, h, "mine_delve")
            assert p is not None and "mine_delve" in cat[p.key]["themes"], (w, h, p)


def test_a_doorway_no_stock_door_fits_is_left_open():
    """Step 171: a doorway too wide for every stock door within ``MAX_SCALE`` gets no door
    (``pick`` is ``None``), where it took ``BBDOOR1`` scaled to span it."""
    assert doors.pick(400.0, 330.0, "lava_forge") is None
    assert doors.pick(400.0, 330.0) is None


#: Every doorway the layout cuts: a corridor is its race's ``semantics.corridor_size``.
DOORWAYS = sorted({semantics.corridor_size(r) for r in ("", *semantics.RACE_HEIGHT)})


@pytest.mark.parametrize("theme", sorted(VALID_DUNGEON_THEMES))
def test_each_themes_door_fits_its_doorways_within_10_percent(theme):
    """Step 84 (S-84-Req-2): at every doorway size, the theme's door spans the doorway's width
    within 10% (S-84 decision 2), stands floor to lintel with at most ``MAX_SINK`` of it
    below the floor, is the theme's least-stretched fit (step 105), and is ``BBDOOR1`` only
    where nothing of the theme fits."""
    cat = doors.load_catalogue()
    themed = sorted(k for k, m in cat.items() if theme in m["themes"])
    assert themed, theme
    for w, h in DOORWAYS:
        p = doors.pick(w, h, theme)
        best = doors._best(themed, w, h, cat)
        if p is None:                                # step 307: left open, none of its own fits
            assert doors.leaves_open(theme) and best is None, (theme, w, h)
            continue
        if p.key == doors.DOOR_KEY:                  # the fallback: nothing of the theme fits
            assert best is None, (theme, w, h)
        if best is not None:
            assert p == best and theme in cat[p.key]["themes"], (theme, w, h, p.key)
        m = cat[p.key]
        span = p.leaves * m["width"] * p.scale
        assert abs(span - w) <= 0.10 * w, (theme, w, h, p.key, span)
        tall = (m["height"] - m["z0"]) * p.scale
        assert tall - p.sink == pytest.approx(h), (theme, w, h, p.key)
        assert 0.0 <= p.sink <= doors.MAX_SINK * tall + 1e-9, (theme, w, h, p.key)


def test_no_gates_no_door_and_no_warning():
    warnings: list = []
    assert doors.doors_for(ZoneSpec(name="x"), warnings, eq_path="unused") is None
    assert warnings == []


def test_gates_without_an_install_warn(tmp_path, monkeypatch):
    monkeypatch.setenv("EQ_PATH", str(tmp_path / "no_install_here"))
    spec = ZoneSpec(name="x", gates=[GateSpec(id="g0", corridor_id="c0", lock_x=0.0,
                                                  lock_y=0.0, lock_z=0.0, key_room_id="r0",
                                                  key_x=0.0, key_y=0.0, key_z=0.0)])
    warnings: list = []
    assert doors.doors_for(spec, warnings) is None
    assert warnings == [doors.NO_INSTALL]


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


@needs_install
def test_the_door_model_imports_as_the_decision_says():
    """``obj_bbdoor1.mod``: 12 triangles, DOOR_WIDTH wide, hinged at its origin, one
    texture, and it round-trips."""
    door = doors.door_model(EQ)
    assert door.model_file == doors.DOOR_FILE == door.model.name
    assert len(door.model.polygons) == 12 and len(door.textures) == 1
    pts = np.array([(v.x, v.y, v.z) for v in door.model.vertices])
    size = pts.max(axis=0) - pts.min(axis=0)
    np.testing.assert_allclose(size, [doors.DOOR_THICKNESS, doors.DOOR_WIDTH,
                                      doors.DOOR_HEIGHT], atol=0.1)
    raw = door.model.to_bytes()
    assert TerFile.from_bytes(raw, name=doors.DOOR_FILE).to_bytes() == raw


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
    assert not names & {doors.model_file(k) for k in doors.load_catalogue()}   # no stock door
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
