"""
scripts/equiv.py
----------------
The equivalence corpus (step 461): a set of pinned builds whose output is recorded, so a
change meant only to move code can prove it changed nothing. The plan is
``docs/REARCHITECTURE.md``, "The equivalence corpus".

    python scripts/equiv.py check --fast          # before every Move: commit
    python scripts/heavy.py run -- python scripts/equiv.py check     # the full list
    python scripts/equiv.py check city_small cave_rough              # some cases, alone
    python scripts/equiv.py check --fast --elsewhere   # on a machine the records weren't made on
    python scripts/equiv.py list                  # the cases, their lists and why they are there
    python scripts/equiv.py record <case> ...     # record new cases (--force to overwrite)
    python scripts/equiv.py stable <case> ...     # build a candidate 3 times and compare

A case is a plan, its three seeds and a kind (``KINDS``). It is planned with
``plan_to_spec`` and built with ``ZoneBuilder.build`` directly, not through
``generate_validated``, whose redraws would turn one flipped verdict into "everything
differs"; only the ``generate`` cases, which are there for that pipeline, call it.

Recorded in ``tests/fixtures/equiv/<case>.json``: a hash of every ``.eqg`` entry and of the
file (less its last four bytes, the write time), of each top-level field of the spec and the sidecar,
of the ``.glb``'s bytes and of every other file the case writes; the walk gate's and the
format gate's verdicts; the build's warnings; and how long the case took. The time is never
part of a match: ``check`` warns when a list takes over 15% longer than recorded.

Each case also says what it is there for, and a build that doesn't hold that is a fault:
``record`` writes nothing for it and ``check`` reports it as a difference. ``holds`` names
entries of ``HOLDS``, each a small check of the finished build (its spec, its sidecar and the
files it wrote, never the plan it was asked for). ``refused`` names the gate (``walk`` or
``format``) that must refuse the build, for a case that is there for its refusal; without it a
build that either gate refuses is a fault. Neither field is part of a record.

A fixture changes only in a ``Behaviour:`` commit (AGENTS.md, "The re-architecture").
``check`` exits 1 on a difference and names the case, the file and the entry; 2 when it
can't run. Take the recorded times under the heavy-run lock, with nothing else running.
"""
from __future__ import annotations

import argparse
import contextlib
import dataclasses
import hashlib
import json
import logging
import math
import multiprocessing
import os
import platform
import random
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Mapping, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

FIXTURES = ROOT / "tests" / "fixtures" / "equiv"
#: A list this much slower than recorded is reported (REARCHITECTURE.md, "Speed").
SLOWER = 1.15
#: The most builds at once: each holds a GB or more.
MAX_JOBS = 6
#: Differences printed per case before the rest are only counted.
SHOWN = 25

#: Settings that would change a build from outside the case; blank for every case. With
#: ``EQ_S3D_PACKS`` blank every case takes its Props from the fixture pack, and with ``EQ_PATH``
#: blank none can read an EverQuest install (none does since S-465).
PINNED_ENV = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "STABILITY_API_KEY", "EQ_S3D_PLANNER",
              "EQ_S3D_TEXTURE_PROVIDER", "EQ_S3D_PACKS", "EQ_PATH")
#: Top-level fields holding a time, by file ending.
TIME_FIELDS = {".request.json": ("took_ms", "created")}
#: An archive's own hash, beside its entries'.
WHOLE = "(the archive)"
#: Fields of the server's answer that say what code ran, not what it made.
ANSWER_SKIPS = ("build_commit",)
#: The format gate's verdict is the record's own ``format``, so a check added to the gate
#: does not read as a changed sidecar.
VERDICT_FIELDS = {".zone.json": ("format",)}


# ---------------------------------------------------------------------------
# The cases
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Case:
    name: str                       # the fixture's name and the zone's: a-z, 0-9, _
    why: str                        # what only this case covers
    plan: Mapping[str, object]      # ZonePlan fields
    seed: int                       # with rooms_seed seed + 100 and decor_seed seed + 200, unless
    #                                 ``plan`` names its own
    kind: str = "build"             # one of KINDS
    ops: Tuple[Mapping[str, object], ...] = ()      # ``edit``: the ops replayed
    export: str = ""                # also exported (SQL) as this short name
    args: Mapping[str, object] = field(default_factory=dict)    # more ``plan_to_spec`` arguments
    holds: Tuple[str, ...] = ()     # what the build must have: names in ``HOLDS``
    refused: str = ""               # the gate that must refuse the build: "walk", "format" or ""

    def inputs(self) -> dict:
        """What the case builds, as its record keeps it."""
        out = {"kind": self.kind, "plan": dict(self.plan), "seed": self.seed}
        if self.ops:
            out["ops"] = [dict(op) for op in self.ops]
        if self.args:
            out["args"] = dict(self.args)
        if self.export:
            out["export"] = self.export
        return json.loads(json.dumps(out))


def _dungeon(rooms: int, **fields) -> dict:
    return {"zone_type": "dungeon", "room_count": rooms, **fields}



def _client(name: str, why: str, seed: int, short: str, plan: dict,
            holds: Tuple[str, ...]) -> Case:
    """A step 462 build: its three seeds are one, exported as ``short``."""
    return Case(name, why, {**plan, "rooms_seed": seed, "decor_seed": seed}, seed, export=short,
                holds=holds)


#: The fast list: every zone type, layout engine, wall style, tint, District relationship and
#: verticality, a partial rebuild and a replayed edit, each at a small size. It takes about half
#: of its 5 minutes on an idle machine, so it still fits beside another agent's run. The odd
#: seeds were searched for: each reaches generator code the rest of the list does not.
FAST: Tuple[Case, ...] = (
    Case("dungeon_graph", "the default dungeon: graph layout, built walls, Gates and their doors",
         _dungeon(10, dungeon_theme="fortress", locks=2), 4,
         holds=("graph_layout", "built_walls", "locked_doors")),
    Case("dungeon_classic", "the classic layout engine, which cities use too; Props",
         _dungeon(8, layout="classic", decor="normal", regions=["water"]), 5,
         holds=("classic_layout", "props", "water")),
    Case("dungeon_rough", "rough walls: the outline and tunnel code",
         _dungeon(8, dungeon_theme="cave", walls="rough"), 3,
         holds=("rough_walls",)),
    Case("dungeon_levels", "rooms on several Levels, joined by stair towers",
         _dungeon(12, dungeon_theme="mine_delve", verticality="dramatic"), 6,
         holds=("several_levels", "stair_towers")),
    Case("city_small", "the city zone type", {"zone_type": "city", "room_count": 8}, 5,
         holds=("city",)),
    Case("wilderness_small", "open terrain, trees and Sites",
         {"zone_type": "wilderness", "size": "small"}, 4,
         holds=("open_terrain", "trees", "sites")),
    Case("outdoor_dungeon_small", "a dungeon under a hill on a wilderness",
         {"zone_type": "outdoor_dungeon", "size": "small", "room_count": 5}, 2,
         holds=("dungeon_under_hill",)),
    Case("rebuild_decor", "a partial rebuild: new Props on a parent's saved TER and textures",
         _dungeon(6, dungeon_theme="tomb", decor="normal"), 4, kind="rebuild",
         holds=("parents_terrain_and_textures", "new_props")),
    Case("edit_replay", "a version's edits replayed on a freshly planned zone",
         _dungeon(8, dungeon_theme="temple"), 7, kind="edit",
         ops=({"op": "widen_room", "target": "room_4", "by": 0.25},
              {"op": "set_purpose", "target": "room_3", "type": "shrine"},
              {"op": "add_lock", "target": "room_4"},
              {"op": "add_room", "target": "room_5", "count": 1, "seed": 11}),
         holds=("shrine_in_room_3", "added_room", "locked_doors")),
    Case("dungeon_plain", "no theme: the default archetype and materials", _dungeon(12), 8,
         holds=("default_materials",)),
    Case("dungeon_hewn", "hewn walls", _dungeon(12, dungeon_theme="mine_delve", walls="hewn"), 2,
         holds=("hewn_walls",)),
    Case("dungeon_warren", "a small digging race: the warren rules and a pit ramp, with Props",
         _dungeon(14, dungeon_race="kobold", decor="normal"), 2669,
         holds=("warren_rules", "pit_ramps", "props")),
    Case("dungeon_shaft", "a stairwell with a column of falling water, fed by a spring",
         _dungeon(12, dungeon_theme="wizard_lair"), 955,
         holds=("spring_fed_shaft",)),
    # rooms_seed 737 since S-455 task 10 (the fortress walked round): 718 builds no ladder any
    # more; 737 is the first from 718 that does.
    Case("dungeon_ladder", "a climb built as a ladder, which few zones have",
         _dungeon(10, dungeon_theme="fortress", verticality="dramatic", rooms_seed=737), 4,
         holds=("ladder",)),
    Case("dungeon_vaulted", "shaped rooms with notches and faceted walls",
         _dungeon(14, dungeon_race="lizardman", verticality="dramatic"), 2134,
         holds=("shaped_rooms", "drops")),
    Case("dungeon_giant", "the big-race rooms and textures",
         _dungeon(10, dungeon_race="giant"), 3,
         holds=("giant_rooms", "giant_textures")),
    Case("dungeon_flat", "flat verticality", _dungeon(12, dungeon_theme="war_city",
                                                      verticality="flat"), 5,
         holds=("flat_floors",)),
    Case("dungeon_looped", "a reshaped room graph, long halls and hidden walls",
         _dungeon(12, dungeon_theme="wizard_lair", topology="looped", hall_length=1.5,
                  hidden_walls="many"), 6,
         holds=("looped_graph", "long_halls", "hidden_walls")),
    Case("dungeon_winding", "winding rough corridors",
         _dungeon(12, dungeon_theme="cave", winding=2.0, features="dense"), 7,
         holds=("winding_corridors",)),
    Case("dungeon_dense", "dense Features, in rooms of laid walls: a raw rock room has no boulder",
         _dungeon(8, dungeon_theme="tomb", features="dense"), 7,
         holds=("dense_features",)),
    Case("dungeon_junction", "two halls that cross at one square, about one zone in 300",
         _dungeon(10, dungeon_theme="cave", dungeon_race="goblin", rooms_seed=963), 963,
         holds=("crossing_halls",)),
    Case("tint_lava", "the lava tint: lava volumes and the animated lava texture",
         _dungeon(12, dungeon_theme="lava_forge", elemental_tint="lava"), 2,
         holds=("lava", "animated_lava")),
    Case("tint_ice", "the ice tint", _dungeon(12, dungeon_theme="ice_keep",
                                              elemental_tint="ice"), 3,
         holds=("ice_textures",)),
    Case("tint_water", "the water tint: flooded rooms and swims",
         _dungeon(12, dungeon_theme="sunken_ruin", elemental_tint="water"), 4,
         holds=("water", "swimming_water")),
    Case("classic_dramatic", "the classic engine at dramatic verticality, with Gates",
         _dungeon(12, layout="classic", dungeon_theme="tomb", verticality="dramatic", locks=2), 6,
         holds=("classic_layout", "steep_climbs", "locked_doors")),
    Case("districts_factional", "contrasting Districts, dressed from their own layers, with dirt "
         "drifting in from the dug one",
         _dungeon(14, districts=True, district_plan=[{"purpose": "warren"}, {"purpose": "temple"}],
                  district_relationship="factional", decor="normal"), 2070,
         holds=("contrasting_districts", "district_decor", "drifted_dirt")),
    Case("districts_abandoned", "an abandoned and an active District: the state textures and "
         "floors that fade into dirt",
         _dungeon(14, districts=True, verticality="dramatic",
                  district_plan=[{"purpose": "mine_delve"}, {"purpose": "temple"}],
                  district_relationship="abandoned_vs_active"), 2851,
         holds=("abandoned_and_active_districts", "fading_floors")),
    Case("districts_sequential", "one District after another, and a seep-fed shaft",
         _dungeon(12, districts=True,
                  district_plan=[{"purpose": "temple"}, {"purpose": "war_city"}],
                  district_relationship="sequential"), 1411,
         holds=("districts_in_sequence", "seep_fed_shaft")),
    Case("districts_intrusion", "diggers who broke into a built zone: breaches and spills",
         _dungeon(16, districts=True,
                  district_plan=[{"purpose": "fortress"}, {"purpose": "warren", "race": "goblin"}],
                  district_relationship="intrusion", decor="normal"), 5,
         holds=("districts_broken_into", "drawn_breaches", "spills")),
    Case("districts_breach", "a breach between two built Districts, its rubble over the floor",
         _dungeon(16, districts=True,
                  district_plan=[{"purpose": "war_city"}, {"purpose": "temple"}],
                  district_relationship="intrusion"), 1877,
         holds=("breach_between_built_districts", "spilled_floor")),
    # The name is older than the words: no graph dungeon plans a two-flight switchback now.
    Case("districts_switchback", "every kind of stair the planner lays in one zone (towers, "
         "a straight one, a spiral, a water column), and another intrusion",
         _dungeon(14, districts=True, district_plan=[{"purpose": "tomb"}, {"purpose": "temple"}],
                  district_relationship="intrusion"), 1794,
         holds=("stair_towers", "straight_stair", "spiral_stair", "water_column_stair",
                "districts_broken_into", "drawn_breaches")),
    Case("city_decor", "a city with Props and Gates",
         {"zone_type": "city", "room_count": 14, "decor": "normal", "locks": 1}, 6,
         holds=("city", "props", "locked_doors")),
    Case("city_dramatic", "a city at dramatic verticality",
         {"zone_type": "city", "room_count": 12, "verticality": "dramatic"}, 7,
         holds=("city", "steep_climbs")),
    Case("wilderness_medium", "a bigger area with a zone line, a river and a vista in its Rim, "
         "many trees, and Props at its Sites",
         {"zone_type": "wilderness", "size": "medium", "sites": "dense", "decor": "normal"}, 5,
         args={"edges": {"N": "zoneline", "E": "river", "S": "vista"}, "trees": "dense"},
         holds=("zone_line", "river", "vista", "many_trees", "props_at_sites")),
    Case("wilderness_lava", "a lava landscape", {"zone_type": "wilderness", "size": "small",
                                                 "elemental_tint": "lava"}, 6,
         holds=("open_terrain", "lava")),
    Case("outdoor_dungeon_decor", "a grown dungeon under a hill with Props and Gates",
         {"zone_type": "outdoor_dungeon", "size": "small", "room_count": 10, "decor": "normal",
          "dungeon_theme": "tomb", "locks": 1}, 3,
         holds=("dungeon_under_hill", "props", "locked_doors")),
    # For the redraw: seed 1's first draw is refused for quality and its second is built, so the
    # record holds what ``generate_validated`` does after a refusal.
    Case("generate_dungeon", "``generate_validated``: a redraw for quality, the map files, "
         "the saved inputs and an SQL export",
         _dungeon(10, dungeon_theme="mine_delve", verticality="dramatic", decor="normal",
                  locks=2), 1,
         kind="generate", export="arena",
         holds=("quality_redraw", "map_files", "saved_inputs", "sql_export")),
    Case("generate_outdoor", "``generate_validated`` on an outdoor dungeon: the bowl gate and "
         "Site marks on the map", {"zone_type": "outdoor_dungeon", "size": "small",
                                   "room_count": 5}, 12, kind="generate",
         holds=("bowl_gate", "sites_on_map")),
    Case("server_dungeon", "a generate as the page asks for one: ``server/app.py`` from the "
         "request to its answer", _dungeon(8, dungeon_theme="mine_delve"), 13, kind="server",
         holds=("asked_from_the_page",)),
)

#: The rest of the full list, run at a phase's close: big zones and the client's.
MORE: Tuple[Case, ...] = (
    Case("dungeon_big", "a 24-room zone with normal Props, the size a user generates",
         _dungeon(24, dungeon_theme="fortress", decor="normal", locks=2), 1,
         holds=("rooms_24", "props")),
    Case("dungeon_large", "40 rooms on the warren rules: long routes, many Levels and shafts",
         _dungeon(40, dungeon_theme="warren", locks=3), 2,
         holds=("rooms_40", "warren_rules", "long_halls", "many_levels", "many_stairwells")),
    Case("dungeon_ogre", "a big digging race: wide pit ramps past their neighbours",
         _dungeon(16, dungeon_race="ogre"), 2031,
         holds=("big_race_textures", "wide_pit_ramps")),
    Case("city_large", "a 30-room city", {"zone_type": "city", "room_count": 30, "locks": 2}, 3,
         holds=("city", "rooms_30")),
    Case("wilderness_large", "a large area, near the top of stock's range",
         {"zone_type": "wilderness", "size": "large"}, 7,
         holds=("open_terrain", "large_area")),
    Case("outdoor_dungeon_medium", "a medium area with a 16-room dungeon under its hill",
         {"zone_type": "outdoor_dungeon", "size": "medium", "room_count": 16}, 4,
         holds=("dungeon_under_hill", "rooms_16")),
    # Step 462's three builds, loaded in the RoF2 client (its archive.md, decision 2).
    _client("cp_dungeon", "the dungeon loaded in the client: a ladder, water, lava", 476, "arena",
            _dungeon(14, dungeon_theme="mine_delve", layout="classic", decor="none"),
         holds=("ladder", "water", "lava", "sql_export")),
    _client("cp_city", "the city loaded in the client", 462, "arena2",
            {"zone_type": "city", "room_count": 14, "decor": "none"},
         holds=("city", "sql_export")),
    _client("cp_doors", "the zone loaded in the client for its doors, our own model", 462,
            "brellsarena", _dungeon(14, dungeon_theme="fortress", layout="graph", locks=2,
                                    decor="none"),
         holds=("locked_doors", "door_model", "sql_export")),
)

def full_list() -> List[Case]:
    return [*FAST, *MORE]


# ---------------------------------------------------------------------------
# Building a case
# ---------------------------------------------------------------------------

@contextlib.contextmanager
def _pinned_environment() -> Iterator[None]:
    """The settings a case builds under: no key, override, pack folder or install of the
    caller's. (A blank variable also hides ``.env``'s.)"""
    saved = {name: os.environ.get(name) for name in PINNED_ENV}
    os.environ.update({name: "" for name in PINNED_ENV})
    try:
        yield
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def _factory(case: Case):
    """seed -> a freshly planned spec, composed as the server composes one."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.builder import with_decor_layers, with_district_notes

    def make(seed: int, rooms_seed: Optional[int] = None):
        fields = dict(case.plan)
        if case.kind != "generate":             # the pipeline draws those itself
            fields = {"rooms_seed": case.seed + 100, "decor_seed": case.seed + 200, **fields}
        if rooms_seed is not None:
            fields["rooms_seed"] = rooms_seed
        plan = ZonePlan(name=case.name, **fields).validate()
        notes: List[str] = []
        spec = plan_to_spec(plan, seed=seed, trees_source="controls", warnings=notes, **case.args)
        return with_decor_layers(with_district_notes(spec, notes), plan.decor_layers)
    return make


def _build(spec, out: Path, saved=None):
    """``ZoneBuilder.build``, plus the files the pipeline writes from its result."""
    from generators.builder import ZoneBuilder
    from generators.pipeline import _with_decor

    result = ZoneBuilder(_with_decor(spec)).build(output_dir=out, saved=saved)
    for name, text in result.handoffs().items():
        (out / name).write_bytes(text.encode("utf-8"))
    doc = {**spec.to_dict(), "decor_layers": list(getattr(spec, "decor_layers", ()) or ())}
    (out / f"{spec.name}.spec.json").write_text(json.dumps(doc), encoding="utf-8")
    return result


def _gates(result, spec, reuse: bool = False):
    from analyzer.rof2check import check_eqg
    from generators.pipeline import judge_walk

    return judge_walk(result, spec, reuse=reuse), check_eqg(result.eqg_path, spec, sidecar_path=result.sidecar_path)


def _exported(case: Case, build_dir: Path) -> dict:
    """The export of the build in ``build_dir``, written under it, when ``case`` asks for one."""
    from generators.export import export_build

    if not case.export:
        return {}
    export = export_build(build_dir, case.export)
    return {"export": {"format": _format_verdict(export.format), "sql": export.sql_written,
                       "warnings": list(export.warnings)}}


def _run_build(case: Case, out: Path) -> dict:
    spec = _factory(case)(case.seed)
    planned = _hash_json(spec.to_dict())
    result = _build(spec, out)
    return {**_outcome(*_gates(result, spec), result.warnings, planned=planned),
            **_exported(case, out)}


def _run_edit(case: Case, out: Path) -> dict:
    from generators.edits import replay_edits
    from generators.rebuild import replay

    fresh = _factory(case)(case.seed)
    refused = [r["reason"] for r in replay_edits(fresh.to_dict(), case.ops).rejected]
    if refused:
        raise CaseError(f"{case.name}: an op no longer applies: {'; '.join(refused)}")
    spec = replay(fresh, case.ops)
    planned = _hash_json(spec.to_dict())
    result = _build(spec, out)
    return _outcome(*_gates(result, spec), result.warnings, planned=planned)


def _run_rebuild(case: Case, out: Path) -> dict:
    """The parent's Props placed on its own decor seed, then again on another, from what the
    parent saved. ``rebuild_decor`` runs whole but for the build it calls: this one, which
    records a failed gate instead of raising it."""
    from generators.rebuild import rebuild_decor

    parent_dir = out.parent / f"{out.name}_parent"
    parent_dir.mkdir()
    parent = _factory(case)(case.seed)
    _gates(_build(parent, parent_dir), parent, reuse=True)      # keeps the parent's shell

    def generate(factory, *, zone_id, stages, seed, **_pipeline):
        spec = factory(seed)
        result = _build(spec, out, saved=stages)
        return _outcome(*_gates(result, spec, reuse=True), result.warnings)

    return rebuild_decor(parent_dir, {"decor_seed": case.seed + 300}, zone_id=case.name,
                         generate=generate)


def _run_generate(case: Case, out: Path) -> dict:
    """The whole pipeline, its seeds drawn from ``case.seed`` and its time limits out of the
    way, so what it redraws depends on the zone alone."""
    from generators.pipeline import generate_validated

    plan = dict(case.plan)
    built = generate_validated(
        _factory(case), zone_type=str(plan["zone_type"]), zone_id=case.name,
        output_dir=out.parent / f"{out.name}_root", rng=random.Random(case.seed),
        timeout_s=36000.0, failure_log=None, request={"plan": plan})
    record = _outcome(built.report, built.format, built.warnings, seed=built.seed,
                      attempts=built.attempts)
    record.update(_exported(case, built.build_dir))
    shutil.copytree(built.build_dir, out, dirs_exist_ok=True)
    return record


def _run_server(case: Case, out: Path) -> dict:
    """The server's own generate, called as its route calls it, its builds going under ``out``'s
    folder. The answer is recorded field by field, less its commit."""
    from server import app

    home, app.OUTPUT_DIR = app.OUTPUT_DIR, out.parent / f"{out.name}_root"
    try:
        answer = app._generate(app.GenerateRequest(mode="controls", controls=dict(case.plan),
                                                   seed=case.seed), case.name, 1)
        shutil.copytree(app.OUTPUT_DIR / case.name / "v1", out, dirs_exist_ok=True)
    finally:
        app.OUTPUT_DIR = home
    fields = json.loads(answer.model_dump_json())
    return {"answer": {k: _hash_json(v) for k, v in fields.items() if k not in ANSWER_SKIPS}}


#: How each kind of case is built.
KINDS = {"build": _run_build, "edit": _run_edit, "rebuild": _run_rebuild,
         "generate": _run_generate, "server": _run_server}


# ---------------------------------------------------------------------------
# What a case holds
# ---------------------------------------------------------------------------

#: A corridor that rises more than this (u) climbs more than ``moderate`` verticality draws
#: (21 u for a human, ``ai.expand._VERTICALITY``).
STEEP_RISE = 22.0
#: Floors within this of each other (u) are one flat floor: under the walk gate's step up.
FLAT_SPREAD = 3.0
#: A hall this long in plan (u), about three rooms.
LONG_HALL = 150.0
#: Water this deep (u) is swum: more than a player's height.
SWIM_DEPTH = 6.0


@dataclass
class Built:
    """A finished build, as the checks read it."""
    case: Case
    spec: Mapping                   # ``<name>.spec.json``
    sidecar: Mapping                # ``<name>.zone.json``
    files: Mapping                  # the record's ``files``: what was written, hashed
    outcome: Mapping = field(default_factory=dict)      # the record's verdicts
    map_svg: str = ""               # ``<name>.map.svg``, when one was written
    parent_files: Mapping = field(default_factory=dict)     # a rebuild's parent, as ``files``

    @property
    def rooms(self) -> list:
        return self.spec.get("rooms") or []

    @property
    def corridors(self) -> list:
        return self.spec.get("corridors") or []

    @property
    def layout(self) -> Mapping:
        return self.sidecar.get("layout") or {}

    def climbs(self, *shapes: str) -> list:
        """The sidecar's connectors built as a stair of one of ``shapes``."""
        return [c for c in (self.layout.get("connectors") or {}).values() if c["stair"] in shapes]

    def room_styles(self) -> List[str]:
        """The wall style each room was built in (graph layout only)."""
        return [room["style"] for room in (self.layout.get("rooms") or {}).values()]

    def regions(self, kind: str) -> list:
        return [r for r in self.sidecar.get("regions") or [] if r["kind"] == kind]

    def textures(self) -> list:
        return self.sidecar.get("textures") or []

    def districts(self) -> list:
        return self.spec.get("districts") or []

    def entries(self) -> List[str]:
        """The names inside the build's own archive."""
        return list(self.files.get(f"{self.case.name}.eqg") or {})

    def breaches(self) -> list:
        """The corridors a breach is drawn in."""
        return [c for c in self.corridors if (c.get("transition") or {}).get("form") == "breach"]


#: What a case can hold, by name: each check's docstring is the line saying what it looks for.
HOLDS: Dict[str, Callable[[Built], object]] = {}


def holds_check(test: Callable[[Built], object]) -> Callable[[Built], object]:
    """Put ``test`` in ``HOLDS`` under its own name."""
    HOLDS[test.__name__] = test
    return test


# Zone types and layout ------------------------------------------------------

@holds_check
def graph_layout(built: Built):
    """Rooms laid out by the graph engine."""
    return built.layout.get("engine") == "graph"


@holds_check
def classic_layout(built: Built):
    """Rooms laid out by the classic engine."""
    return built.layout.get("engine") == "classic" and built.rooms


@holds_check
def warren_rules(built: Built):
    """A graph grown by the warren rule set."""
    return built.layout.get("rule_set") == "warren"


@holds_check
def city(built: Built):
    """A city with its rooms."""
    return built.spec.get("zone_type") == "city" and built.rooms


@holds_check
def open_terrain(built: Built):
    """A landscape with a biome and no rooms."""
    return built.sidecar.get("biome") and not built.rooms


@holds_check
def dungeon_under_hill(built: Built):
    """Rooms under a wilderness, with a way in from it."""
    return (built.sidecar.get("outdoor_dungeon") or {}).get("entrances") and built.rooms


@holds_check
def rooms_16(built: Built):
    """At least 16 rooms."""
    return len(built.rooms) >= 16


@holds_check
def rooms_24(built: Built):
    """At least 24 rooms."""
    return len(built.rooms) >= 24


@holds_check
def rooms_30(built: Built):
    """At least 30 rooms."""
    return len(built.rooms) >= 30


@holds_check
def rooms_40(built: Built):
    """At least 40 rooms."""
    return len(built.rooms) >= 40


# Walls, rooms and halls -----------------------------------------------------

@holds_check
def built_walls(built: Built):
    """Most rooms have built walls."""
    styles = built.room_styles()
    return 2 * styles.count("built") > len(styles)


@holds_check
def rough_walls(built: Built):
    """Most rooms are rough rock with an outline, joined by rough tunnels."""
    styles = built.room_styles()
    return (2 * styles.count("rough") > len(styles)
            and any(room.get("outline") for room in built.rooms)
            and any(c.get("rough") for c in built.corridors))


@holds_check
def hewn_walls(built: Built):
    """Most rooms have hewn walls."""
    styles = built.room_styles()
    return 2 * styles.count("hewn") > len(styles)


@holds_check
def shaped_rooms(built: Built):
    """Rooms with notched footprints, and rooms with faceted walls."""
    rooms = (built.layout.get("rooms") or {}).values()
    return (any(r["shape"] in ("cut", "ell", "cross") for r in rooms)
            and any(r["complex"] == "facet" for r in rooms))


@holds_check
def winding_corridors(built: Built):
    """Rough corridors that wind."""
    return any(c.get("path") or c.get("wind") for c in built.corridors)


@holds_check
def dense_features(built: Built):
    """At least two Features a room on average."""
    count = sum(len(r.get("features") or ()) for r in built.rooms)
    return built.rooms and count >= 2 * len(built.rooms)


@holds_check
def looped_graph(built: Built):
    """A room graph with at least two loops."""
    return (built.layout.get("shape") or {}).get("cycle_rank", 0) >= 2


@holds_check
def long_halls(built: Built):
    """A hall at least LONG_HALL long in plan, measured along its route with its bends."""
    from generators.routing import corridor_route
    from generators.zone_spec import ZoneSpec

    spec = ZoneSpec.from_dict(dict(built.spec))
    rooms = {room.id: room for room in spec.rooms}
    for corridor in spec.corridors:
        if corridor.from_room and corridor.to_room:
            points = corridor_route(corridor, rooms).waypoints
            if sum(math.dist(a[:2], b[:2]) for a, b in zip(points, points[1:])) >= LONG_HALL:
                return True
    return False


@holds_check
def hidden_walls(built: Built):
    """A hidden wall in a doorway."""
    return any(c.get("hidden") for c in built.corridors)


@holds_check
def crossing_halls(built: Built):
    """Two halls that cross at one square (``generators.routing.junctions``)."""
    from generators.routing import junctions
    from generators.zone_spec import ZoneSpec

    return junctions(ZoneSpec.from_dict(dict(built.spec)))


@holds_check
def locked_doors(built: Built):
    """A Gate: a locked door and its key."""
    return built.sidecar.get("gates")


@holds_check
def door_model(built: Built):
    """Our own door model in the archive."""
    return any(name.startswith("obj_eqsdoor") for name in built.entries())


# Levels and climbs ----------------------------------------------------------

@holds_check
def several_levels(built: Built):
    """Rooms on two Levels or more."""
    return len(set((built.layout.get("levels") or {}).values())) >= 2


@holds_check
def many_levels(built: Built):
    """Rooms on four Levels or more."""
    return len(set((built.layout.get("levels") or {}).values())) >= 4


@holds_check
def flat_floors(built: Built):
    """Every room's floor within FLAT_SPREAD of the others."""
    floors = [r.get("floor_z", 0.0) for r in built.rooms]
    return floors and max(floors) - min(floors) <= FLAT_SPREAD


@holds_check
def steep_climbs(built: Built):
    """A corridor that rises more than STEEP_RISE."""
    return any(abs(c["to_z"] - c["from_z"]) > STEEP_RISE for c in built.corridors)


@holds_check
def stair_towers(built: Built):
    """A stair tower."""
    return built.climbs("tower")


@holds_check
def many_stairwells(built: Built):
    """Five climbs or more, each in a shaft of its own."""
    return len(built.climbs("tower", "spiral", "water_column", "ladder")) >= 5


@holds_check
def straight_stair(built: Built):
    """A straight stair."""
    return built.climbs("straight")


@holds_check
def spiral_stair(built: Built):
    """A spiral stair."""
    return built.climbs("spiral")


@holds_check
def water_column_stair(built: Built):
    """A climb swum up a water column."""
    return built.climbs("water_column")


@holds_check
def pit_ramps(built: Built):
    """A climb built as a pit ramp."""
    return built.climbs("pit")


@holds_check
def wide_pit_ramps(built: Built):
    """A pit ramp wider than a human's 18 u corridor."""
    widths = {c["id"]: c["width"] for c in built.corridors}
    return any(record["stair"] == "pit" and widths[cid] > 18.0
               for cid, record in (built.layout.get("connectors") or {}).items())


@holds_check
def ladder(built: Built):
    """A ladder stood up a climb."""
    return built.sidecar.get("ladders")


@holds_check
def drops(built: Built):
    """A one-way drop."""
    return any(c.get("drop") for c in built.corridors)


@holds_check
def spring_fed_shaft(built: Built):
    """A water column fed by a stream from a spring."""
    return any(c["feed"]["kind"] == "stream" for c in built.climbs("water_column"))


@holds_check
def seep_fed_shaft(built: Built):
    """A water column fed by a seep."""
    return any(c["feed"]["kind"] == "seep" for c in built.climbs("water_column"))


# Liquids, textures and materials --------------------------------------------

@holds_check
def water(built: Built):
    """A water volume."""
    return built.regions("water")


@holds_check
def swimming_water(built: Built):
    """Water deep enough to swim in (a volume's extent is its half size)."""
    return any(2 * r["extent"][2] >= SWIM_DEPTH for r in built.regions("water"))


@holds_check
def lava(built: Built):
    """A lava volume."""
    return built.regions("lava")


@holds_check
def animated_lava(built: Built):
    """A lava texture with more than one frame."""
    return any(t.get("surface") == "lava" and t.get("frames", 0) > 1 for t in built.textures())


@holds_check
def ice_textures(built: Built):
    """Every room's floor and walls in the ice tint's materials."""
    return built.rooms and all(r[key].startswith("ice_") for r in built.rooms
                               for key in ("floor_material", "wall_material"))


@holds_check
def default_materials(built: Built):
    """Every room's floor and walls in the default archetype's materials."""
    return built.rooms and all(r[key].startswith("dungeon_") for r in built.rooms
                               for key in ("floor_material", "wall_material"))


@holds_check
def giant_rooms(built: Built):
    """A room 100 u high or more."""
    return any(r["height"] >= 100.0 for r in built.rooms)


@holds_check
def giant_textures(built: Built):
    """Textures drawn at a giant's scale."""
    return any(t.get("texture_set", "").startswith("giant_") for t in built.textures())


@holds_check
def big_race_textures(built: Built):
    """Textures drawn at an ogre's scale."""
    return any(t.get("texture_set", "").startswith("ogre_") for t in built.textures())


# Districts ------------------------------------------------------------------

def _relationship(built: Built, relationship: str) -> list:
    """The Districts, when there are two or more and they are joined as ``relationship``."""
    districts = built.districts()
    joined = all(d.get("relationship") == relationship for d in districts)
    return districts if len(districts) >= 2 and joined else []


@holds_check
def contrasting_districts(built: Built):
    """Factional Districts of different purposes."""
    districts = _relationship(built, "factional")
    return len({d["purpose"] for d in districts}) >= 2


@holds_check
def district_decor(built: Built):
    """Districts dressed from their own themes."""
    dressed = (built.sidecar.get("decor") or {}).get("districts") or []
    return len({d["theme"] for d in dressed}) >= 2


@holds_check
def drifted_dirt(built: Built):
    """A floor that blends into the same floor covered in dirt."""
    return any("covered_dirt" in picture
               for t in built.textures() for picture in t.get("blend") or ())


@holds_check
def abandoned_and_active_districts(built: Built):
    """An abandoned District and an active one, the abandoned in its state's textures."""
    palettes = [d["palette"] for d in _relationship(built, "abandoned_vs_active")]
    fallen = [p for p in palettes if p.endswith(("_abandoned", "_ruined"))]
    return (fallen and len(fallen) < len(palettes)
            and any(t.get("texture_set", "").startswith(fallen[0]) for t in built.textures()))


@holds_check
def fading_floors(built: Built):
    """A floor that fades into a mine's dirt floor."""
    return any(t.get("surface") == "floor" and "mine_delve" in picture
               for t in built.textures() for picture in t.get("blend") or ())


@holds_check
def districts_in_sequence(built: Built):
    """Districts that follow one another."""
    return _relationship(built, "sequential")


@holds_check
def districts_broken_into(built: Built):
    """Districts joined by intrusion."""
    return _relationship(built, "intrusion")


@holds_check
def drawn_breaches(built: Built):
    """A breach drawn in a corridor, its rubble at its foot."""
    return built.breaches()


@holds_check
def breach_between_built_districts(built: Built):
    """A breach between two Districts whose rooms both have built walls."""
    styles = built.layout.get("rooms") or {}
    district = {r["id"]: r.get("district", 0) for r in built.rooms}
    return any(district[c["from_room"]] != district[c["to_room"]]
               and styles[c["from_room"]]["style"] == styles[c["to_room"]]["style"] == "built"
               for c in built.breaches())


@holds_check
def spilled_floor(built: Built):
    """A built floor covered with the ground spilled onto it."""
    return any("_floor_covered_" in t.get("material", "") for t in built.textures())


@holds_check
def spills(built: Built):
    """An intruder's Props spilled into a room it broke into."""
    return any(r.get("spill") for r in built.sidecar.get("rooms") or ())


# Wilderness -----------------------------------------------------------------

@holds_check
def trees(built: Built):
    """Trees."""
    return (built.sidecar.get("vegetation") or {}).get("total", 0) > 0


@holds_check
def many_trees(built: Built):
    """At least 800 trees: a small area at the normal level has a few hundred."""
    return (built.sidecar.get("vegetation") or {}).get("total", 0) >= 800


@holds_check
def sites(built: Built):
    """A Site."""
    return (built.sidecar.get("sites") or {}).get("sites")


@holds_check
def props_at_sites(built: Built):
    """Props at a Site."""
    return any(s.get("props") for s in (built.sidecar.get("sites") or {}).get("sites") or ())


@holds_check
def zone_line(built: Built):
    """A zone line volume."""
    return built.regions("zoneline")


@holds_check
def river(built: Built):
    """A river on an edge, with its water."""
    edges = (built.sidecar.get("edge_connections") or {}).values()
    return "river" in edges and built.regions("water")


@holds_check
def vista(built: Built):
    """A vista in the Rim."""
    return "vista" in (built.sidecar.get("edge_connections") or {}).values()


@holds_check
def large_area(built: Built):
    """A zone at least 7000 u across."""
    bounds = built.sidecar["bounds"]
    return max(bounds["max"][axis] - bounds["min"][axis] for axis in (0, 1)) >= 7000.0


# Props, rebuilds, edits and the pipeline ------------------------------------

@holds_check
def props(built: Built):
    """Props placed."""
    return (built.sidecar.get("decor") or {}).get("props", 0) > 0


@holds_check
def parents_terrain_and_textures(built: Built):
    """The terrain, and every texture both have, byte for byte the parent's."""
    name = f"{built.case.name}.eqg"
    mine, parents = built.files.get(name) or {}, built.parent_files.get(name) or {}
    shared = [entry for entry in mine if entry in parents and entry.endswith((".ter", ".dds"))]
    return (any(entry.endswith(".ter") for entry in shared)
            and all(mine[entry] == parents[entry] for entry in shared))


@holds_check
def new_props(built: Built):
    """Props, placed otherwise than the parent's."""
    name = f"{built.case.name}.zone.json"
    mine, parents = built.files.get(name) or {}, built.parent_files.get(name) or {}
    return props(built) and "decor" in parents and mine.get("decor") != parents["decor"]


@holds_check
def shrine_in_room_3(built: Built):
    """``room_3`` is a shrine, as the replayed edit made it."""
    return any(r["id"] == "room_3" and r.get("semantic_type") == "shrine" for r in built.rooms)


@holds_check
def added_room(built: Built):
    """More rooms than the plan asked for."""
    return len(built.rooms) > built.case.plan["room_count"]


@holds_check
def quality_redraw(built: Built):
    """Built on another seed than the first one drawn: the quality gate refused that draw."""
    first = random.Random(built.case.seed).randrange(2 ** 31)
    return built.sidecar.get("seed") not in (None, first)


@holds_check
def map_files(built: Built):
    """The map picture and the game's map files."""
    return built.map_svg and any(name.startswith("maps/") for name in built.files)


@holds_check
def saved_inputs(built: Built):
    """The request the zone was generated from."""
    return f"{built.case.name}.request.json" in built.files


@holds_check
def sql_export(built: Built):
    """An export with its SQL."""
    return (built.outcome.get("export") or {}).get("sql")


@holds_check
def bowl_gate(built: Built):
    """The walk gate judged the landscape as a room of its own, beside the dungeon's."""
    judged = (built.outcome.get("walk") or {}).get("rooms", "/0").split("/")[1]
    return int(judged) == len(built.rooms) + 1


@holds_check
def sites_on_map(built: Built):
    """Sites marked on the map."""
    return 'class="site"' in built.map_svg


@holds_check
def asked_from_the_page(built: Built):
    """Built from the page's controls, as the server records it."""
    return built.sidecar.get("mode") == "controls" and saved_inputs(built)


def refusing_gates(built: Built) -> set:
    """The gates that refused the build: ``walk``, ``format``. A ``server`` case records no
    verdict, so its sidecar's are read."""
    walk = built.outcome.get("walk")
    formats = [built.outcome.get("format"), (built.outcome.get("export") or {}).get("format"),
               built.sidecar.get("format")]
    refused = set()
    walked = not walk or (walk["passed"] and walk["corridors_passed"])
    if not walked or built.sidecar.get("validated") is False:
        refused.add("walk")
    if any(verdict and not verdict["passed"] for verdict in formats):
        refused.add("format")
    return refused


def faults(case: Case, built: Built) -> List[str]:
    """One line for each thing ``built`` lacks that its case holds, and for each gate whose
    verdict is not what the case says."""
    lines = [f"lacks {name}: {HOLDS[name].__doc__.splitlines()[0]}"
             for name in case.holds if not HOLDS[name](built)]
    refused = refusing_gates(built)
    lines += [f"the {gate} gate refuses it, and the case doesn't say so"
              for gate in sorted(refused - {case.refused})]
    if case.refused and case.refused not in refused:
        lines.append(f"the case says the {case.refused} gate refuses it, and it doesn't")
    return lines


def _read_built(case: Case, out: Path, outcome: Mapping, files: Mapping) -> Built:
    """The build in ``out`` as the checks read it; a rebuild's parent is the folder beside it."""
    def read_json(ending: str) -> dict:
        return json.loads((out / f"{case.name}{ending}").read_text(encoding="utf-8"))

    map_svg = out / f"{case.name}.map.svg"
    parent = out.parent / f"{out.name}_parent"
    return Built(case, read_json(".spec.json"), read_json(".zone.json"), files, outcome,
                 map_svg.read_text(encoding="utf-8") if map_svg.exists() else "",
                 _folder_hashes(parent) if parent.is_dir() else {})


# ---------------------------------------------------------------------------
# Recording a case
# ---------------------------------------------------------------------------

class CaseError(RuntimeError):
    """A case can't be built as written."""


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def _plain(value):
    """A numpy scalar as the number it holds: a verdict's type is not its value."""
    return value.item() if hasattr(value, "item") else str(value)


def _hash_json(value) -> str:
    return _digest(json.dumps(value, sort_keys=True, default=_plain).encode("utf-8"))


def _format_verdict(fmt) -> dict:
    return {"passed": bool(fmt.passed), "failed": list(fmt.failed_checks)}


def _walk_verdict(report) -> dict:
    """The walk gate's verdict: its counts and failures to read, and one hash of every room's,
    corridor's and outline's result."""
    rows = {key: [dataclasses.asdict(r) for r in getattr(report, key)]
            for key in ("rooms", "corridors", "outlines")}
    rows["conflicts"] = [list(pair) for pair in report.conflicts]
    failed = ([f"{r.room_id}: {r.reason}" for r in report.rooms if not r.reachable]
              + [f"{c.corridor_id}: {c.reason}" for c in report.corridors if not c.connected]
              + [f"{o.room_id}: {o.reason}" for o in report.outlines if not o.ok])
    return {"passed": bool(report.passed), "corridors_passed": bool(report.corridors_passed),
            "rooms": f"{report.reachable_rooms}/{report.total_rooms}",
            "faces": f"{report.reachable_faces}/{report.standable_faces}/{report.total_faces}",
            "failed": failed, "detail": _hash_json(rows)}


def _outcome(walk, fmt, warnings, **more) -> dict:
    return {**more, "walk": _walk_verdict(walk), "format": _format_verdict(fmt),
            "warnings": [str(w) for w in warnings]}


def file_hashes(path: Path):
    """A file as its record holds it: an ``.eqg`` entry by entry and a JSON object field by
    field (less its times and verdicts), so a difference has a name; else the bytes' hash."""
    if path.suffix == ".eqg":
        from core.pfs import PfsArchive
        entries = {f.name: _digest(f.data) for f in PfsArchive.from_file(path).files}
        # The container too (its order, CRCs, version and footer), which our reader forgives:
        # the whole file but the write time it ends with.
        return {**entries, WHOLE: _digest(path.read_bytes()[:-4])}
    data = path.read_bytes()
    if path.suffix == ".json":
        doc = json.loads(data.decode("utf-8"))
        if isinstance(doc, dict):
            drop = {name for table in (TIME_FIELDS, VERDICT_FIELDS)
                    for ending, names in table.items() if path.name.endswith(ending)
                    for name in names}
            return {key: _hash_json(value) for key, value in doc.items() if key not in drop}
    return _digest(data)


def _folder_hashes(folder: Path) -> dict:
    """``file_hashes`` of every file under ``folder``, by its path from there."""
    return {p.relative_to(folder).as_posix(): file_hashes(p)
            for p in sorted(folder.rglob("*")) if p.is_file()}


def run_case(case: Case, work: Path) -> dict:
    """Build ``case`` in a folder of its own under ``work`` (removed after) and return its
    record."""
    from generators.rebuild import SHELLS

    folder = Path(tempfile.mkdtemp(prefix=f"{case.name}_", dir=work))
    try:
        out = folder / "out"
        out.mkdir()
        SHELLS.clear()              # kept gate results are a rebuild's, never another case's
        with _pinned_environment():
            start = time.perf_counter()
            outcome = KINDS[case.kind](case, out)
            seconds = time.perf_counter() - start
        files = _folder_hashes(out)
        built = _read_built(case, out, outcome, files)
        return {"case": case.name, "inputs": case.inputs(), "seconds": round(seconds, 1),
                "made_with": _versions(), **outcome, "files": files, FAULTS: faults(case, built)}
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _versions() -> str:
    import numpy
    import scipy
    return (f"python {platform.python_version()}, numpy {numpy.__version__}, "
            f"scipy {scipy.__version__}")


# ---------------------------------------------------------------------------
# Comparing
# ---------------------------------------------------------------------------

#: Where ``run_case`` hands back what the build lacks of what its case says (``faults``).
#: Never part of a record.
FAULTS = "faults"
#: Never compared: recorded to read, or never recorded.
NOT_COMPARED = ("seconds", "made_with", FAULTS)


def diff(old, new, where: str = "") -> List[str]:
    """One line per difference, each naming its place (``files: x.eqg: ter_x.ter: a -> b``)."""
    if isinstance(old, dict) and isinstance(new, dict):
        lines = []
        for key in [*old, *(k for k in new if k not in old)]:
            at = f"{where}: {key}" if where else str(key)
            if not where and key in NOT_COMPARED:
                continue
            if key not in new:
                lines.append(f"{at}: gone")
            elif key not in old:
                lines.append(f"{at}: new")
            else:
                lines += diff(old[key], new[key], at)
        return lines
    return [] if old == new else [f"{where}: {json.dumps(old)} -> {json.dumps(new)}"]


def fixture(case: Case) -> Path:
    return FIXTURES / f"{case.name}.json"


def load(case: Case) -> Optional[dict]:
    path = fixture(case)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def save(record: dict) -> Path:
    FIXTURES.mkdir(parents=True, exist_ok=True)
    path = FIXTURES / f"{record['case']}.json"
    kept = {key: value for key, value in record.items() if key != FAULTS}
    path.write_text(json.dumps(kept, indent=1) + "\n", encoding="utf-8", newline="\n")
    return path


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def _run_named(job: Tuple[Case, str]) -> dict:
    """``run_case``, with a crash as its outcome: one broken build must not hide the rest."""
    case, work = job
    logging.disable(logging.WARNING)            # a rejected attempt's log line; it's recorded
    try:
        return run_case(case, Path(work))
    except Exception as exc:                    # noqa: BLE001 - reported against the case
        return {"case": case.name, "error": f"{type(exc).__name__}: {exc}"}


def _records(cases: Sequence[Case], work: Path, jobs: int = 1) -> Iterator[dict]:
    todo = [(case, str(work)) for case in cases]
    if jobs <= 1:
        yield from map(_run_named, todo)
        return
    with multiprocessing.get_context("spawn").Pool(min(jobs, MAX_JOBS), maxtasksperchild=4) as pool:
        yield from pool.imap(_run_named, todo, chunksize=1)


def check(cases: Sequence[Case], work: Path, jobs: int = 1, whole: bool = True,
          elsewhere: bool = False) -> int:
    """Build each case and compare it with its record. 1 on any difference. The speed guard
    is for a ``whole`` list: a case run alone also pays for loading what the others share.

    ``elsewhere`` is for a machine the records weren't made on, where some hashes can't match:
    a difference is printed and counted as ever, but it is 1 only if a case can't be built,
    has no record or has ``faults``."""
    if not cases:
        print("equiv: no cases to check", file=sys.stderr)
        return 2
    began = time.perf_counter()
    bad, broken, took, recorded = [], [], 0.0, 0.0
    for case, new in zip(cases, _records(cases, work, jobs)):
        old = load(case)
        if "error" in new or old is None or new.get(FAULTS):
            broken.append(case.name)
        if "error" in new:
            lines = [f"the build failed: {new['error']}"]
        elif old is None:
            lines = ["no record; make one with: record " + case.name]
        else:
            lines = diff(old, new)
            took, recorded = took + new["seconds"], recorded + old["seconds"]
        lines = [*new.get(FAULTS, ()), *lines]     # first, so ``SHOWN`` never cuts them
        times = (f"{new['seconds']:.1f} s" if "seconds" in new else "-") + (
            f" (recorded {old['seconds']:.1f} s)" if old else "")
        print(f"{'DIFFERS' if lines else 'same':8}{case.name:28}{times}", flush=True)
        for line in lines[:SHOWN]:
            print(f"    {case.name}: {line}")
        if len(lines) > SHOWN:
            print(f"    {case.name}: and {len(lines) - SHOWN} more")
        if lines:
            bad.append(case.name)
            if old and new.get("made_with", old["made_with"]) != old["made_with"]:
                print(f"    {case.name}: recorded with {old['made_with']}, "
                      f"built with {new['made_with']}")
    print(f"{len(cases) - len(bad)} of {len(cases)} cases the same; builds took {took:.0f} s "
          f"against {recorded:.0f} s recorded; {time.perf_counter() - began:.0f} s in all")
    if jobs > 1:
        print("(built side by side: the times say nothing about speed)")
    elif whole and recorded and took > SLOWER * recorded:
        print(f"WARNING: {took / recorded - 1:.0%} slower than recorded (the guard is "
              f"{SLOWER - 1:.0%}). Run it again with the machine idle; if it stays, find the "
              "cause before going on (docs/REARCHITECTURE.md, \"Speed\").")
    if bad:
        print("DIFFERENT: " + ", ".join(bad))
    if elsewhere and broken:
        print("BROKEN: " + ", ".join(broken))     # last, where a cut log still has it
    return 1 if (broken if elsewhere else bad) else 0


def record(cases: Sequence[Case], work: Path, force: bool = False) -> int:
    """Build each case and write its record. Refuses, before building anything, to replace
    one that exists unless ``force``; writes none for a case its build doesn't answer to
    (``faults``)."""
    there = [case.name for case in cases if fixture(case).exists()]
    if there and not force:
        print("already recorded: " + ", ".join(there) + "\nA record changes only when a build "
              "is meant to change (a Behaviour: commit); then add --force.", file=sys.stderr)
        return 2
    failed = 0
    for case, new in zip(cases, _records(cases, work)):
        if "error" in new:
            failed += 1
            print(f"FAILED  {case.name}: {new['error']}", flush=True)
            continue
        if new.get(FAULTS):
            failed += 1
            print(f"REFUSED {case.name}: nothing written", flush=True)
            for line in new[FAULTS]:
                print(f"    {case.name}: {line}")
            continue
        old = load(case)
        save(new)
        changed = f", {len(diff(old, new))} differences from the old record" if old else ""
        print(f"wrote   {case.name:28}{new['seconds']:.1f} s{changed}", flush=True)
    return 1 if failed else 0


def stable(cases: Sequence[Case], work: Path, times: int = 3) -> int:
    """Build each case ``times`` times here and compare the results with each other. A case
    that isn't the same every time can't be recorded: its cause is a bug."""
    bad = 0
    for case in cases:
        runs = [_run_named((case, str(work))) for _ in range(times)]
        lines = sorted({line for run in runs[1:] for line in diff(runs[0], run)}
                       | {f"the build failed: {run['error']}" for run in runs if "error" in run})
        bad += bool(lines)
        print(f"{'UNSTABLE' if lines else 'stable':10}{case.name:28}"
              + ", ".join(f"{run.get('seconds', 0):.1f} s" for run in runs), flush=True)
        for line in lines[:SHOWN]:
            print(f"    {case.name}: {line}")
        for line in [] if lines else runs[0].get(FAULTS, ()):
            print(f"    {case.name}: {line}")
    return 1 if bad else 0


def show_list() -> int:
    fast = {case.name for case in FAST}
    for case in full_list():
        old = load(case)
        took = f"{old['seconds']:6.1f} s" if old else "       -"
        print(f"{'fast' if case.name in fast else 'full':5}{took}  {case.name:28}{case.why}")
    return 0


def choose(names: Sequence[str], fast: bool) -> List[Case]:
    if not names:
        return list(FAST) if fast else full_list()
    known = {case.name: case for case in full_list()}
    unknown = [name for name in names if name not in known]
    if unknown:
        raise SystemExit(f"equiv: no case named {', '.join(unknown)} (see: equiv.py list)")
    return [known[name] for name in names]


def work_folder(asked: Optional[str]) -> Path:
    """Where builds go: ``asked``, else the scratch folder beside the checkout or beside the
    worktrees' folder when there is one, else the system's temp folder."""
    beside = [parent / "eq_s3d-scratch" for parent in (ROOT.parent, ROOT.parent.parent)]
    base = Path(asked) if asked else next((d / "equiv" for d in beside if d.is_dir()),
                                          Path(tempfile.gettempdir()) / "eq_s3d_equiv")
    base.mkdir(parents=True, exist_ok=True)
    return base


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[3])
    ap.add_argument("command", choices=("check", "record", "stable", "list"))
    ap.add_argument("cases", nargs="*", metavar="case", help="these cases only (default: all)")
    ap.add_argument("--fast", action="store_true", help="the fast list")
    ap.add_argument("--elsewhere", action="store_true",
                    help="check: a differing hash is printed but fails nothing")
    ap.add_argument("--jobs", type=int, default=1,
                    help=f"check: builds side by side, at most {MAX_JOBS}")
    ap.add_argument("--force", action="store_true", help="record: overwrite existing records")
    ap.add_argument("--out", help="the folder builds go in, each removed once read")
    args = ap.parse_args(argv)
    if args.command == "list":
        return show_list()
    cases = choose(args.cases, args.fast)

    work = work_folder(args.out)
    if args.command == "record":
        return record(cases, work, args.force)
    if args.command == "stable":
        return stable(cases, work)
    return check(cases, work, args.jobs, whole=not args.cases, elsewhere=args.elsewhere)


if __name__ == "__main__":
    sys.exit(main())
