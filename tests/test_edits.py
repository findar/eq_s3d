"""
tests/test_edits.py
-------------------
Applying an edit (zone-generator-edits Req 2.1-2.6, task 3): ``generators.edits.apply_edits``.

Each spec-only op changes only its own fields of a copy (the input is unchanged), the same
arguments give the same result, and the Affected_Set is Req 2.2-2.3's. ``add_lock`` places its
lock and key by the layout's gating rule (``layout.gate_*``) and rejects a lock it can't place
solvably. And for each partial op, building the edited spec with the parent's saved stages
equals a full build of it, footer aside, on a Graph dungeon and a city (needs the install).
"""

from __future__ import annotations

import copy
import json

import pytest

import generators.edits as edits_mod
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import ZoneBuilder
from generators.decor.stock import eq_path_from_env
from generators.edits import FULL, PARTIAL, apply_edits, behind_panels, gate_graph, solvable
from generators.layout import LayoutGenerator
from generators.rebuild import saved_stages
from generators.zone_spec import ZoneSpec

#: label -> (ZonePlan fields, seed). The graph dungeon has a lock to remove.
PLANS = {
    "graph": (dict(zone_type="dungeon", room_count=12, layout="graph", locks=1), 2),
    "city": (dict(zone_type="city"), 5),
    "temple_locks": (dict(zone_type="dungeon", room_count=9, locks=2, dungeon_theme="temple",
                          dungeon_race="troll", verticality="dramatic", layout="classic"), 11),
}


def _doc(label: str) -> dict:
    fields, seed = PLANS[label]
    spec = plan_to_spec(ZonePlan(name=f"ed_{label}", **fields).validate(), seed=seed)
    spec.decor = "normal"
    return {**spec.to_dict(), "decor_layers": []}


@pytest.fixture(scope="module")
def docs():
    return {label: _doc(label) for label in PLANS}


def _diff(a: dict, b: dict) -> set:
    """The top-level keys whose values differ."""
    return {k for k in set(a) | set(b) if a.get(k) != b.get(k)}


def _room_diff(a: dict, b: dict) -> dict:
    """room id -> the room keys that differ."""
    out = {}
    for ra, rb in zip(a["rooms"], b["rooms"]):
        keys = {k for k in set(ra) | set(rb) if ra.get(k) != rb.get(k)}
        if keys:
            out[ra["id"]] = keys
    return out


def _not_entrance(doc: dict, n: int = 2) -> str:
    return next(r["id"] for r in doc["rooms"][n:] if r.get("role") != "entrance")


# ---------------------------------------------------------------------------
# Each op: only its own fields
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("label", ["graph", "city"])
def test_each_op_changes_only_its_fields(docs, label):
    doc = docs[label]
    before = copy.deepcopy(doc)
    room = _not_entrance(doc)
    every = [r["id"] for r in doc["rooms"]]
    cases = [
        ({"op": "set_purpose", "target": room, "type": "forge"},
         {"rooms"}, {room: {"semantic_type"}}, ["semantic_type"], [room]),
        ({"op": "reroll_room", "target": room},
         {"room_decor_seeds"}, {}, ["room_decor_seeds"], [room]),
        ({"op": "reroll_decor"}, {"decor_seed"}, {}, ["decor_seed"], every),
        ({"op": "set_decor_level", "level": "dense"}, {"decor"}, {}, ["decor"], every),
        ({"op": "add_lock", "target": room}, {"gates"}, {}, ["gates"], []),
    ]
    for op, keys, rooms, changed, affected in cases:
        res = apply_edits(doc, [op], seed=7, version=1)
        assert res.how == PARTIAL, (op, res.notes)
        assert _diff(doc, res.doc) == keys, op
        assert _room_diff(doc, res.doc) == rooms, op
        assert res.changed == changed and res.affected_rooms == affected, op
        assert res.affected_corridors == [] and not res.rejected, op
        # Every room and corridor keeps its id (Req 2.6).
        assert [r["id"] for r in res.doc["rooms"]] == every
        assert [c["id"] for c in res.doc["corridors"]] == [c["id"] for c in doc["corridors"]]
        # The same inputs, the same result (Req 2.1).
        assert apply_edits(doc, [op], seed=7, version=1) == res
    assert doc == before


def test_draws_are_salted_by_seed_version_and_index(docs):
    doc = docs["graph"]
    room = _not_entrance(doc)
    op = {"op": "reroll_room", "target": room}
    a = apply_edits(doc, [op], 7, 1).doc["room_decor_seeds"][room]
    assert apply_edits(doc, [op], 7, 1).doc["room_decor_seeds"][room] == a
    assert apply_edits(doc, [op], 8, 1).doc["room_decor_seeds"][room] != a
    assert apply_edits(doc, [op], 7, 2).doc["room_decor_seeds"][room] != a
    assert apply_edits(doc, [{"op": "set_decor_level", "level": "dense"}, op],
                       7, 1).doc["room_decor_seeds"][room] != a


def test_reroll_decor_clears_room_decor_seeds(docs):
    """Step 16's rule (``rebuild.room_seeds_after``): a new decor seed resets every room's."""
    doc = docs["graph"]
    room = _not_entrance(doc)
    res = apply_edits(doc, [{"op": "reroll_room", "target": room}, {"op": "reroll_decor"}], 7, 1)
    assert "room_decor_seeds" not in res.doc and res.doc["decor_seed"] != doc.get("decor_seed")
    assert res.changed == ["room_decor_seeds", "decor_seed"]
    assert [o["op"] for o in res.applied] == ["reroll_room", "reroll_decor"]
    assert all("decor_seed" in o for o in res.applied)          # the drawn seeds are recorded


def test_regenerate_is_full_with_a_new_seed_and_skips_the_rest(docs):
    doc = docs["graph"]
    res = apply_edits(doc, [{"op": "set_decor_level", "level": "dense"}, {"op": "regenerate"}],
                      7, 1)
    assert res.how == FULL and res.doc == doc and res.changed == ["seed"]
    assert isinstance(res.seed, int) and res.seed != doc["seed"]
    assert res.affected_rooms == [r["id"] for r in doc["rooms"]]
    assert res.affected_corridors == [c["id"] for c in doc["corridors"]]
    assert [r["op"]["op"] for r in res.rejected] == ["set_decor_level"]
    pinned = apply_edits(doc, [{"op": "regenerate", "seed": 42}], 7, 1)
    assert pinned.seed == 42 and pinned.applied == [{"op": "regenerate", "seed": 42}]


@pytest.mark.parametrize("label", ["graph", "city"])
def test_region_ops_change_only_the_regions(docs, label):
    from generators.semantics import FLOOD_MATERIAL, LAVA_MATERIAL
    doc = docs[label]
    before = copy.deepcopy(doc)
    room = _not_entrance(doc)
    wet = apply_edits(doc, [{"op": "add_region", "target": room, "kind": "water"}], 7, 1)
    assert wet.how == FULL and wet.changed == ["regions", "materials"], wet.notes
    assert _diff(doc, wet.doc) == {"regions", "materials"} and wet.affected_rooms == [room]
    assert set(wet.doc["materials"]) - set(doc["materials"]) == {FLOOD_MATERIAL}
    hot = apply_edits(doc, [{"op": "add_region", "target": room, "kind": "lava"}], 7, 1)
    # Lava is a pool sunk in the floor (step 246): its pit and material, so a full build.
    assert hot.how == FULL and _diff(doc, hot.doc) == {"regions", "materials"}, hot.notes
    assert set(hot.doc["materials"]) - set(doc["materials"]) == {LAVA_MATERIAL}
    # Taking the water out again gives the spec back; a second one is refused.
    dry = apply_edits(wet.doc, [{"op": "remove_region", "target": room},
                                {"op": "remove_region", "target": room}], 7, 2)
    assert dry.doc == doc and dry.how == FULL
    assert dry.notes[1] == f"remove_region: {room} has no region"
    again = apply_edits(wet.doc, [{"op": "add_region", "target": room, "kind": "water"}], 7, 2)
    assert again.how is None and again.notes == [f"add_region: {room} already has water"]
    assert doc == before


@pytest.mark.parametrize("label", ["graph", "city"])
def test_each_pool_kind_is_added_and_taken_out(docs, label):
    """S-332-Req-1: a basin, a slime pool and a fissure, each cut as the build cuts a room's
    feature pool (step 328), a full build; taking it out gives the spec back. A room takes one
    feature pool, so a second is refused."""
    from generators.edits import POOL_KINDS, _edit_kind, _in_room
    from generators.semantics import FLOOD_MATERIAL, LAVA_MATERIAL, SLIME_MATERIAL, is_pool
    doc = docs[label]
    before = copy.deepcopy(doc)
    room = _not_entrance(doc)
    box = next(r for r in doc["rooms"] if r["id"] == room)
    mats = {"basin": FLOOD_MATERIAL, "slime": SLIME_MATERIAL, "fissure": LAVA_MATERIAL}
    for kind in POOL_KINDS:
        res = apply_edits(doc, [{"op": "add_region", "target": room, "kind": kind}], 7, 1)
        assert res.how == FULL and res.affected_rooms == [room], (kind, res.notes)
        assert _diff(doc, res.doc) == {"regions", "materials"}
        new = res.doc["regions"][len(doc["regions"]):]
        assert new and res.doc["regions"][:len(doc["regions"])] == doc["regions"]
        spec = ZoneSpec.from_dict({k: v for k, v in res.doc.items() if k != "decor_layers"})
        assert all(_edit_kind(x) == kind and x["kind"] == POOL_KINDS[kind] and _in_room(x, box)
                   for x in new), kind
        assert all(is_pool(rg) for rg in spec.regions[len(doc["regions"]):])
        assert set(res.doc["materials"]) - set(doc["materials"]) == {mats[kind]}
        # Taken out by its kind: the spec again.
        out = apply_edits(res.doc, [{"op": "remove_region", "target": room, "kind": kind}], 7, 2)
        assert out.how == FULL and out.doc == doc, (kind, out.notes)
        for other in POOL_KINDS:
            again = apply_edits(res.doc, [{"op": "add_region", "target": room, "kind": other}], 7, 2)
            assert again.how is None and "already has" in again.notes[0], (kind, other)
    # Draining a room takes its basin and its slime with it.
    slimy = apply_edits(doc, [{"op": "add_region", "target": room, "kind": "slime"}], 7, 1).doc
    assert apply_edits(slimy, [{"op": "remove_region", "target": room, "kind": "water"}],
                       7, 2).doc == doc
    assert doc == before


@pytest.mark.parametrize("label", ["graph", "city"])
def test_pool_kinds_are_new_regions_on_their_own(docs, label):
    """A room holding a feature pool refuses water (it has some) as it refuses a second pool,
    and a flooded room refuses a basin or slime."""
    doc = docs[label]
    room = _not_entrance(doc)
    wet = apply_edits(doc, [{"op": "add_region", "target": room, "kind": "water"}], 7, 1).doc
    for kind in ("basin", "slime"):
        res = apply_edits(wet, [{"op": "add_region", "target": room, "kind": kind}], 7, 2)
        assert res.how is None and res.notes == [f"add_region: {room} already has water"]
    res = apply_edits(doc, [{"op": "remove_region", "target": room, "kind": "fissure"}], 7, 1)
    assert res.how is None and res.notes == [f"remove_region: {room} has no fissure"]


def test_set_verticality_asks_for_a_replan_of_the_plan(docs):
    doc = docs["graph"]
    every = [r["id"] for r in doc["rooms"]]
    res = apply_edits(doc, [{"op": "set_verticality", "delta": 1}], 7, 1,
                      plan={"verticality": "moderate"})
    assert res.how == FULL and res.doc == doc and res.changed == ["verticality"]
    assert res.plan == {"verticality": "dramatic"} and res.affected_rooms == every
    assert res.applied == [{"op": "set_verticality", "level": "dramatic"}]
    # No elevation builds flat: a level up is moderate, with the elevation turned on.
    res = apply_edits(doc, [{"op": "set_verticality", "delta": 1}], 7, 1,
                      plan={"verticality": "moderate", "elevation": False})
    assert res.plan == {"verticality": "moderate", "elevation": True}
    # Two steps in one edit read the level the first one left.
    res = apply_edits(doc, [{"op": "set_verticality", "delta": -1}] * 3, 7, 1,
                      plan={"verticality": "dramatic"})
    assert res.plan == {"verticality": "flat"}
    assert res.notes[2] == "set_verticality: the zone is already flat"
    for plan, op, note in [
        (None, {"op": "set_verticality", "level": "flat"}, "has no saved plan"),
        ({"verticality": "flat"}, {"op": "set_verticality", "level": "flat"}, "already flat"),
        ({"verticality": "dramatic"}, {"op": "set_verticality", "delta": 1}, "already dramatic"),
    ]:
        res = apply_edits(doc, [op], 7, 1, plan=plan)
        assert res.how is None and res.plan == {} and note in res.notes[0], res.notes


def test_bad_ops_are_rejected_and_nothing_applied(docs):
    doc = docs["city"]
    res = apply_edits(doc, [{"op": "nope"}, {"op": "set_purpose", "target": "room_99",
                                             "type": "forge"}, "x",
                            {"op": "set_decor_level", "level": doc["decor"]}], 7, 1)
    assert res.how is None and res.applied == [] and len(res.rejected) == 4
    assert res.doc == doc and res.changed == [] and res.affected_rooms == []


# ---------------------------------------------------------------------------
# Locks: the gating rule
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("label", ["graph", "temple_locks"])
def test_the_lifted_rule_reproduces_the_layouts_gates(docs, label):
    """The saved spec's graph (``gate_graph``) is the one the layout gated: running the
    layout's gating again on it gives the saved Gates."""
    doc = docs[label]
    spec = ZoneSpec.from_dict(copy.deepcopy(doc))
    saved = spec.to_dict()["gates"]
    spec.gates = []
    g = gate_graph(doc)
    LayoutGenerator._apply_gating(None, spec, spec.rooms, g.edges, g.entrance,
                                  n_locks=PLANS[label][0]["locks"])
    assert spec.to_dict()["gates"] == saved
    assert solvable(doc)


@pytest.mark.parametrize("label", ["graph", "city", "temple_locks"])
def test_add_lock_keeps_every_key_before_its_lock(docs, label):
    doc = docs[label]
    g = gate_graph(doc)
    placed = 0
    for room in g.ids:
        res = apply_edits(doc, [{"op": "add_lock", "target": room}], 7, 1)
        if res.how is None:
            assert len(res.notes) == 1 and res.notes[0].startswith("add_lock: ")
            continue
        placed += 1
        new = res.doc["gates"][-1]
        assert res.doc["gates"][:-1] == doc["gates"]
        assert solvable(res.doc)
        assert new["key_room_id"] != room
        assert res.affected_rooms == [] and res.affected_corridors == []
        assert new["tier"] == max([x["tier"] for x in doc["gates"]], default=-1) + 1
        assert new["id"] not in {x["id"] for x in doc["gates"]}
    assert placed >= 2
    # Every room locked in turn, one edit: still solvable.
    res = apply_edits(doc, [{"op": "add_lock", "target": r} for r in g.ids], 7, 1)
    assert solvable(res.doc) and len(res.doc["gates"]) > len(doc["gates"])


def test_add_lock_rejects_the_entrance_and_a_locked_way_in(docs):
    doc = docs["graph"]
    entrance = next(r["id"] for r in doc["rooms"] if r["role"] == "entrance")
    res = apply_edits(doc, [{"op": "add_lock", "target": entrance}], 7, 1)
    assert res.how is None and "entrance" in res.notes[0]
    gate = doc["gates"][0]
    behind = next(c for c in doc["corridors"] if c["id"] == gate["corridor_id"])
    g = gate_graph(doc)
    deeper = max((behind["from_room"], behind["to_room"]),
                 key=lambda r: g.depths[g.ids.index(r)])
    res = apply_edits(doc, [{"op": "add_lock", "target": deeper}], 7, 1)
    assert res.how is None and "already locked" in res.notes[0]


def test_an_unsolvable_lock_is_rejected(docs, monkeypatch):
    """A key rule that puts the key behind its own lock: the solvability check refuses it."""
    doc = docs["city"]
    monkeypatch.setattr(edits_mod._layout, "gate_key_room",
                        lambda depths, entrance, far, locked: min(far))
    room = _not_entrance(doc)
    res = apply_edits(doc, [{"op": "add_lock", "target": room}], 7, 1)
    assert res.how is None and res.doc == doc
    assert "keeps every key before its lock" in res.notes[0]


@pytest.fixture(scope="module")
def secret_doc():
    """A dungeon with a secret room behind a hidden wall (step 329, ``hidden_walls`` many).
    Seed 5: the first from 2 with a secret room once the rules tag the hidden walls (step 454
    task 3; seed 2 has none)."""
    spec = plan_to_spec(ZonePlan(name="ed_secret", zone_type="dungeon", room_count=12,
                                 hidden_walls="many").validate(), seed=5)
    doc = {**spec.to_dict(), "decor_layers": []}
    g = gate_graph(doc)
    behind = {g.ids[i] for i in behind_panels(doc, g)}
    assert behind, "the fixture needs a secret room"
    return doc, behind


def test_add_lock_never_seats_a_key_behind_a_secret_panel(secret_doc):
    """S-332-Req-2: no ``add_lock`` puts its key behind a secret room's panel, and
    ``solvable`` refuses a key there. The secret room is made the shallowest (so the
    layout's key rule alone would pick it) to show the rule bites."""
    doc, behind = secret_doc
    shallow = copy.deepcopy(doc)
    for r in shallow["rooms"]:
        if r["id"] in behind:
            r["graph_depth"] = 0
    g = gate_graph(shallow)
    parent, _order, children = edits_mod._tree(g)
    bites = placed = 0
    for d in (doc, shallow):
        for room in g.ids:
            res = apply_edits(d, [{"op": "add_lock", "target": room}], 7, 1)
            if res.how is None:
                continue
            placed += 1
            assert res.doc["gates"][-1]["key_room_id"] not in behind, room
            assert solvable(res.doc)
            far = edits_mod._layout.gate_subtree(children, g.ids.index(room))
            bites += d is shallow and g.ids[edits_mod._layout.gate_key_room(
                g.depths, g.entrance, far, set())] in behind
        # Every room locked in one edit: still no key behind it.
        res = apply_edits(d, [{"op": "add_lock", "target": r} for r in g.ids], 7, 1)
        assert res.applied and not any(x["key_room_id"] in behind for x in res.doc["gates"])
    assert placed >= 4 and bites >= 1
    # A key moved behind the panel: not solvable.
    res = apply_edits(doc, [{"op": "add_lock", "target": _not_entrance(doc)}], 7, 1)
    moved = copy.deepcopy(res.doc)
    moved["gates"][-1]["key_room_id"] = sorted(behind)[0]
    assert solvable(res.doc) and not solvable(moved)


def test_solvable_sees_a_deadlock(docs):
    doc = copy.deepcopy(docs["temple_locks"])
    assert solvable(doc)
    a, b = doc["gates"]
    # Each key behind the other's lock... or behind its own.
    g = gate_graph(doc)
    far_room = {}
    for gt in (a, b):
        c = next(c for c in doc["corridors"] if c["id"] == gt["corridor_id"])
        far_room[gt["id"]] = max((c["from_room"], c["to_room"]),
                                 key=lambda r: g.depths[g.ids.index(r)])
    a["key_room_id"] = far_room[a["id"]]
    assert not solvable(doc)


def test_remove_lock(docs):
    doc = docs["temple_locks"]
    every = apply_edits(doc, [{"op": "remove_lock"}], 7, 1)
    assert every.doc["gates"] == [] and every.changed == ["gates"] and every.how == PARTIAL
    gate = doc["gates"][0]
    cor = next(c for c in doc["corridors"] if c["id"] == gate["corridor_id"])
    g = gate_graph(doc)
    room = max((cor["from_room"], cor["to_room"]), key=lambda r: g.depths[g.ids.index(r)])
    one = apply_edits(doc, [{"op": "remove_lock", "target": room}], 7, 1)
    assert one.doc["gates"] == doc["gates"][1:] and one.affected_rooms == []
    assert _diff(doc, one.doc) == {"gates"}
    none = apply_edits(docs["city"], [{"op": "remove_lock"}], 7, 1)
    assert none.how is None and "no locks" in none.notes[0]


def _districts_true(doc: dict) -> bool:
    """Each District's ``room_ids`` are the rooms whose ``district`` is its id, in order."""
    return all(d["room_ids"] == [r["id"] for r in doc["rooms"] if r.get("district", 0) == d["id"]]
               for d in doc["districts"])


def test_an_edit_keeps_every_districts_room_ids_true():
    """S-80-Req-2 (P-6-5): a room taken out by hand (a spec saved before an op could): the
    next edit that applies rebuilds each District's ids from the rooms, and one that changes
    rooms keeps them. ``tests/test_edits_rooms.py`` checks ``add_room`` and ``remove_room``."""
    spec = plan_to_spec(ZonePlan(name="ed_districts", zone_type="dungeon", room_count=12,
                                 layout="classic", districts=True).validate(), seed=1)
    doc = spec.to_dict()
    assert len(doc["districts"]) >= 2 and _districts_true(doc)
    room = _not_entrance(doc)
    for op in ({"op": "set_purpose", "target": room, "type": "forge"},
               {"op": "widen_room", "target": room, "by": 0.25}):
        res = apply_edits(doc, [op], 7, 1)
        assert res.applied and _districts_true(res.doc)
        assert [d["room_ids"] for d in res.doc["districts"]] == \
               [d["room_ids"] for d in doc["districts"]]
    gone = next(r for r in doc["rooms"] if r["id"] not in (room, doc["rooms"][0]["id"]))
    stale = copy.deepcopy(doc)
    stale["rooms"] = [r for r in stale["rooms"] if r["id"] != gone["id"]]
    assert not _districts_true(stale)
    res = apply_edits(stale, [{"op": "set_purpose", "target": room, "type": "forge"}], 7, 1)
    assert res.applied and _districts_true(res.doc)
    assert all(gone["id"] not in d["room_ids"] for d in res.doc["districts"])


# ---------------------------------------------------------------------------
# A partial op built with the parent's stages equals a full build (needs the install)
# ---------------------------------------------------------------------------

def _ops(doc: dict) -> dict:
    room = _not_entrance(doc)
    lockable = next(r for r in gate_graph(doc).ids
                    if apply_edits(doc, [{"op": "add_lock", "target": r}], 7, 1).how)
    ops = {
        "set_purpose": {"op": "set_purpose", "target": room, "type": "forge"},
        "reroll_room": {"op": "reroll_room", "target": room},
        "reroll_decor": {"op": "reroll_decor"},
        "set_decor_level": {"op": "set_decor_level", "level": "dense"},
        "add_lock": {"op": "add_lock", "target": lockable},
    }
    if doc["gates"]:
        ops["remove_lock"] = {"op": "remove_lock"}
    return ops


@pytest.fixture(scope="module")
def parents(tmp_path_factory):
    """The graph dungeon and the city, each built once in full: the saved spec dict (as the
    pipeline writes it) and the build folder holding its stages."""
    if eq_path_from_env() is None:
        pytest.skip("EQ_PATH is not set (no EQ install to read)")
    out = {}
    for label in ("graph", "city"):
        fields, seed = PLANS[label]
        spec = plan_to_spec(ZonePlan(name=f"ed_{label}", **fields).validate(), seed=seed)
        spec.decor = "normal"
        folder = tmp_path_factory.mktemp(f"parent_{label}")
        ZoneBuilder(spec).build(output_dir=folder, write_glb=False)
        out[label] = ({**spec.to_dict(), "decor_layers": []}, folder)
    return out


def _build(doc: dict, folder, saved=None):
    spec = ZoneSpec.from_dict(json.loads(json.dumps({k: v for k, v in doc.items()
                                                     if k != "decor_layers"})))
    result = ZoneBuilder(spec).build(output_dir=folder, write_glb=False, saved=saved)
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    return result.eqg_path.read_bytes()[:-4], side


_PARTIAL_OPS = ["set_purpose", "reroll_room", "reroll_decor", "set_decor_level", "add_lock"]


@pytest.mark.slow
@pytest.mark.parametrize("label, op_name", [("graph", o) for o in _PARTIAL_OPS + ["remove_lock"]]
                         + [("city", o) for o in _PARTIAL_OPS])     # the city has no lock
def test_a_partial_edit_equals_a_full_build(parents, tmp_path, label, op_name):
    doc, folder = parents[label]
    res = apply_edits(doc, [_ops(doc)[op_name]], 7, 1)
    assert res.how == PARTIAL and not res.rejected, res.notes
    name = doc["name"].lower()
    partial = _build(res.doc, tmp_path / "partial", saved_stages(folder, name))
    full = _build(res.doc, tmp_path / "full")
    assert partial == full
    parent = ((folder / f"{name}.eqg").read_bytes()[:-4],
              json.loads((folder / f"{name}.zone.json").read_text(encoding="utf-8")))
    assert partial != parent        # the edit did change the build
