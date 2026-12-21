"""
scripts/equiv.py
----------------
The equivalence corpus (step 461): a set of pinned builds whose output is recorded, so a
change meant only to move code can prove it changed nothing. The plan is
``docs/REARCHITECTURE.md``, "The equivalence corpus".

    python scripts/equiv.py check --fast          # before every Move: commit
    python scripts/heavy.py run -- python scripts/equiv.py check     # the full list
    python scripts/equiv.py check city_small cave_rough              # some cases, alone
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
from typing import Dict, Iterator, List, Mapping, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

FIXTURES = ROOT / "tests" / "fixtures" / "equiv"
#: A list this much slower than recorded is reported (REARCHITECTURE.md, "Speed").
SLOWER = 1.15
#: The most builds at once: each holds a GB or more.
MAX_JOBS = 6
#: Differences printed per case before the rest are only counted.
SHOWN = 25

#: Settings that would change a build's textures from outside the case; blank for every case.
PINNED_ENV = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "STABILITY_API_KEY", "EQ_S3D_PLANNER",
              "EQ_S3D_TEXTURE_PROVIDER")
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
    install: bool = True            # False: built as if there were no EverQuest install
    ops: Tuple[Mapping[str, object], ...] = ()      # ``edit``: the ops replayed
    export: str = ""                # also exported (SQL) as this short name
    args: Mapping[str, object] = field(default_factory=dict)    # more ``plan_to_spec`` arguments

    def inputs(self) -> dict:
        """What the case builds, as its record keeps it."""
        out = {"kind": self.kind, "plan": dict(self.plan), "seed": self.seed,
               "install": self.install}
        if self.ops:
            out["ops"] = [dict(op) for op in self.ops]
        if self.args:
            out["args"] = dict(self.args)
        if self.export:
            out["export"] = self.export
        return json.loads(json.dumps(out))


def _dungeon(rooms: int, **fields) -> dict:
    return {"zone_type": "dungeon", "room_count": rooms, **fields}



def _client(name: str, why: str, seed: int, short: str, plan: dict) -> Case:
    """A step 462 build: its three seeds are one, with no install, exported as ``short``."""
    return Case(name, why, {**plan, "rooms_seed": seed, "decor_seed": seed}, seed,
                install=False, export=short)


#: The fast list: every zone type, layout engine, wall style, tint, District relationship and
#: verticality, a partial rebuild and a replayed edit, each at a small size. It takes about half
#: of its 5 minutes on an idle machine, so it still fits beside another agent's run. The odd
#: seeds were searched for: each reaches generator code the rest of the list does not.
FAST: Tuple[Case, ...] = (
    Case("dungeon_graph", "the default dungeon: graph layout, built walls, Gates and their doors",
         _dungeon(10, dungeon_theme="fortress", locks=2), 4),
    Case("dungeon_classic", "the classic layout engine, which cities use too; stock Props",
         _dungeon(8, layout="classic", decor="normal", regions=["water"]), 5),
    Case("dungeon_rough", "rough walls: the outline and tunnel code",
         _dungeon(8, dungeon_theme="cave", walls="rough"), 3),
    Case("dungeon_levels", "rooms on several Levels, joined by stair towers",
         _dungeon(12, dungeon_theme="mine_delve", verticality="dramatic"), 6),
    Case("city_small", "the city zone type", {"zone_type": "city", "room_count": 8}, 5),
    Case("wilderness_small", "open terrain, trees and Sites",
         {"zone_type": "wilderness", "size": "small"}, 4),
    Case("outdoor_dungeon_small", "a dungeon under a hill on a wilderness",
         {"zone_type": "outdoor_dungeon", "size": "small", "room_count": 5}, 2),
    Case("rebuild_decor", "a partial rebuild: new Props on a parent's saved TER and textures",
         _dungeon(6, dungeon_theme="tomb", decor="normal"), 4, kind="rebuild"),
    Case("edit_replay", "a version's edits replayed on a freshly planned zone",
         _dungeon(8, dungeon_theme="temple"), 7, kind="edit",
         ops=({"op": "widen_room", "target": "room_4", "by": 0.25},
              {"op": "set_purpose", "target": "room_3", "type": "shrine"},
              {"op": "add_lock", "target": "room_4"},
              {"op": "add_room", "target": "room_5", "count": 1, "seed": 11})),
    Case("dungeon_plain", "no theme: the default archetype and materials", _dungeon(12), 8),
    Case("dungeon_hewn", "hewn walls", _dungeon(12, dungeon_theme="mine_delve", walls="hewn"), 2),
    Case("dungeon_warren", "a small digging race: the warren rules, a pit ramp and a one-way drop, "
         "with Props", _dungeon(14, dungeon_race="kobold", decor="normal"), 2669),
    Case("dungeon_shaft", "a stairwell with a column of falling water, fed by a spring",
         _dungeon(12, dungeon_theme="wizard_lair"), 955),
    Case("dungeon_ladder", "a climb built as a ladder, which few zones have",
         _dungeon(10, dungeon_theme="fortress", verticality="dramatic", rooms_seed=718), 4),
    Case("dungeon_vaulted", "shaped rooms with notches and faceted walls",
         _dungeon(14, dungeon_race="lizardman", verticality="dramatic"), 2134),
    Case("dungeon_giant", "the big-race rooms and textures",
         _dungeon(10, dungeon_race="giant"), 3),
    Case("dungeon_flat", "flat verticality", _dungeon(12, dungeon_theme="war_city",
                                                      verticality="flat"), 5),
    Case("dungeon_looped", "a reshaped room graph, long halls and hidden walls",
         _dungeon(12, dungeon_theme="wizard_lair", topology="looped", hall_length=1.5,
                  hidden_walls="many"), 6),
    Case("dungeon_winding", "winding rough corridors and dense Features",
         _dungeon(12, dungeon_theme="cave", winding=2.0, features="dense"), 7),
    Case("dungeon_junction", "two halls that cross at one square, about one zone in 300; the "
         "walk gate refuses this one (a gap in corr_1), and the refusal is part of the record",
         _dungeon(10, dungeon_theme="cave", dungeon_race="goblin", rooms_seed=963), 963),
    Case("tint_lava", "the lava tint: lava volumes and the animated lava texture",
         _dungeon(12, dungeon_theme="lava_forge", elemental_tint="lava"), 2),
    Case("tint_ice", "the ice tint", _dungeon(12, dungeon_theme="ice_keep",
                                              elemental_tint="ice"), 3),
    Case("tint_water", "the water tint: flooded rooms and swims",
         _dungeon(12, dungeon_theme="sunken_ruin", elemental_tint="water"), 4),
    Case("classic_dramatic", "the classic engine at dramatic verticality, with Gates",
         _dungeon(12, layout="classic", dungeon_theme="tomb", verticality="dramatic", locks=2), 6),
    Case("districts_factional", "contrasting Districts, dressed from their own layers, with dirt "
         "drifting in from the dug one",
         _dungeon(14, districts=True, district_plan=[{"purpose": "warren"}, {"purpose": "temple"}],
                  district_relationship="factional", decor="normal"), 2070),
    Case("districts_abandoned", "an abandoned and an active District: the state textures and "
         "floors that fade into dirt",
         _dungeon(14, districts=True, verticality="dramatic",
                  district_plan=[{"purpose": "mine_delve"}, {"purpose": "temple"}],
                  district_relationship="abandoned_vs_active"), 2851),
    Case("districts_sequential", "one District after another, and a seep-fed shaft",
         _dungeon(12, districts=True,
                  district_plan=[{"purpose": "temple"}, {"purpose": "war_city"}],
                  district_relationship="sequential"), 1411),
    Case("districts_intrusion", "diggers who broke into a built zone: breaches and spills",
         _dungeon(16, districts=True,
                  district_plan=[{"purpose": "fortress"}, {"purpose": "warren", "race": "goblin"}],
                  district_relationship="intrusion", decor="normal"), 5),
    Case("districts_breach", "a breach between two built Districts, its rubble over the floor",
         _dungeon(16, districts=True,
                  district_plan=[{"purpose": "war_city"}, {"purpose": "temple"}],
                  district_relationship="intrusion"), 1877),
    Case("districts_switchback", "a switchback stair, and another intrusion",
         _dungeon(14, districts=True, district_plan=[{"purpose": "tomb"}, {"purpose": "temple"}],
                  district_relationship="intrusion"), 1794),
    Case("city_decor", "a city with Props and Gates",
         {"zone_type": "city", "room_count": 14, "decor": "normal", "locks": 1}, 6),
    Case("city_dramatic", "a city at dramatic verticality",
         {"zone_type": "city", "room_count": 12, "verticality": "dramatic"}, 7),
    Case("wilderness_medium", "a bigger area with a zone line, a river and a vista in its Rim, "
         "many trees, and Props at its Sites",
         {"zone_type": "wilderness", "size": "medium", "sites": "dense", "decor": "normal"}, 5,
         args={"edges": {"N": "zoneline", "E": "river", "S": "vista"}, "trees": "dense"}),
    Case("wilderness_lava", "a lava landscape", {"zone_type": "wilderness", "size": "small",
                                                 "elemental_tint": "lava"}, 6),
    Case("outdoor_dungeon_decor", "a grown dungeon under a hill with Props and Gates",
         {"zone_type": "outdoor_dungeon", "size": "small", "room_count": 10, "decor": "normal",
          "dungeon_theme": "tomb", "locks": 1}, 3),
    Case("generate_dungeon", "``generate_validated``: a redraw for quality, the map files, "
         "the saved inputs and an SQL export",
         _dungeon(10, dungeon_theme="fortress", decor="normal", locks=2), 11,
         kind="generate", export="arena"),
    Case("generate_outdoor", "``generate_validated`` on an outdoor dungeon: the bowl gate and "
         "Site marks on the map", {"zone_type": "outdoor_dungeon", "size": "small",
                                   "room_count": 5}, 12, kind="generate"),
    Case("server_dungeon", "a generate as the page asks for one: ``server/app.py`` from the "
         "request to its answer", _dungeon(8, dungeon_theme="mine_delve"), 13, kind="server"),
)

#: The rest of the full list, run at a phase's close: big zones and the client's.
MORE: Tuple[Case, ...] = (
    Case("dungeon_big", "a 24-room zone with normal Props, the size a user generates",
         _dungeon(24, dungeon_theme="fortress", decor="normal", locks=2), 1),
    Case("dungeon_large", "40 rooms on the warren rules: long routes, many Levels and shafts",
         _dungeon(40, dungeon_theme="warren", locks=3), 2),
    Case("dungeon_ogre", "a big digging race: wide pit ramps past their neighbours",
         _dungeon(16, dungeon_race="ogre"), 2031),
    Case("city_large", "a 30-room city", {"zone_type": "city", "room_count": 30, "locks": 2}, 3),
    Case("wilderness_large", "a large area, near the top of stock's range",
         {"zone_type": "wilderness", "size": "large"}, 7),
    Case("outdoor_dungeon_medium", "a medium area with a 16-room dungeon under its hill",
         {"zone_type": "outdoor_dungeon", "size": "medium", "room_count": 16}, 4),
    # Step 462's three builds, loaded in the RoF2 client (its archive.md, decision 2).
    _client("cp_dungeon", "the dungeon loaded in the client: a ladder, water, lava", 467, "arena",
            _dungeon(14, dungeon_theme="mine_delve", layout="classic", decor="none")),
    _client("cp_city", "the city loaded in the client", 462, "arena2",
            {"zone_type": "city", "room_count": 14, "decor": "none"}),
    _client("cp_doors", "the zone loaded in the client for its doors, our own model", 462,
            "brellsarena", _dungeon(14, dungeon_theme="fortress", layout="graph", locks=2,
                                    decor="none")),
)

#: Cases built a second time with no EverQuest install (case name -> why). These go when no
#: build reads an install (the re-architecture's phase 4b).
NO_INSTALL: Dict[str, str] = {
    "dungeon_graph": "a zone that asks for no Props reads nothing from the install",
    "dungeon_classic": "Props asked for on the classic engine, with none to copy",
    "wilderness_small": "trees and Sites are our own models",
    "rebuild_decor": "a partial rebuild whose parent has no Props",
    "dungeon_big": "Props asked for on a big zone: the warning and the bare rooms",
    "dungeon_warren": "the same with a race's decor layers",
    "districts_factional": "the same with a layer set per District",
    "city_decor": "the same in a city",
    "outdoor_dungeon_decor": "the same under a hill, where Sites are dressed too",
    "generate_dungeon": "the pipeline, the export and the SQL with no install",
}


def twin(case: Case, why: str) -> Case:
    """``case`` built with no install."""
    return dataclasses.replace(case, name=f"{case.name}_bare", why=why, install=False)


def full_list() -> List[Case]:
    cases = [*FAST, *MORE]
    by_name = {c.name: c for c in cases}
    return cases + [twin(by_name[name], why) for name, why in NO_INSTALL.items()]


# ---------------------------------------------------------------------------
# Building a case
# ---------------------------------------------------------------------------

@contextlib.contextmanager
def _pinned_environment(install: bool) -> Iterator[None]:
    """The settings a case builds under: no key or override of the caller's, and with
    ``install`` False no EverQuest install. (A blank variable also hides ``.env``'s.)"""
    names = PINNED_ENV if install else (*PINNED_ENV, "EQ_PATH")
    saved = {name: os.environ.get(name) for name in names}
    os.environ.update({name: "" for name in names})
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
    from generators.pipeline import _traversal_report

    walk = _traversal_report(result.eqg_path, spec, None, reuse=reuse, built=result)
    return walk, check_eqg(result.eqg_path, spec, sidecar_path=result.sidecar_path)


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


def run_case(case: Case, work: Path) -> dict:
    """Build ``case`` in a folder of its own under ``work`` (removed after) and return its
    record."""
    from generators.rebuild import SHELLS

    folder = Path(tempfile.mkdtemp(prefix=f"{case.name}_", dir=work))
    try:
        out = folder / "out"
        out.mkdir()
        SHELLS.clear()              # kept gate results are a rebuild's, never another case's
        with _pinned_environment(case.install):
            start = time.perf_counter()
            outcome = KINDS[case.kind](case, out)
            seconds = time.perf_counter() - start
        files = {p.relative_to(out).as_posix(): file_hashes(p)
                 for p in sorted(out.rglob("*")) if p.is_file()}
        return {"case": case.name, "inputs": case.inputs(), "seconds": round(seconds, 1),
                "made_with": _versions(), **outcome, "files": files}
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

#: Recorded to read, never compared.
NOT_COMPARED = ("seconds", "made_with")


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
    path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")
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


def check(cases: Sequence[Case], work: Path, jobs: int = 1, whole: bool = True) -> int:
    """Build each case and compare it with its record. 1 on any difference. The speed guard
    is for a ``whole`` list: a case run alone also pays for loading what the others share."""
    if not cases:
        print("equiv: no cases to check", file=sys.stderr)
        return 2
    began = time.perf_counter()
    bad, took, recorded = [], 0.0, 0.0
    for case, new in zip(cases, _records(cases, work, jobs)):
        old = load(case)
        if "error" in new:
            lines = [f"the build failed: {new['error']}"]
        elif old is None:
            lines = ["no record; make one with: record " + case.name]
        else:
            lines = diff(old, new)
            took, recorded = took + new["seconds"], recorded + old["seconds"]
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
    return 1 if bad else 0


def record(cases: Sequence[Case], work: Path, force: bool = False) -> int:
    """Build each case and write its record. Refuses, before building anything, to replace
    one that exists unless ``force``."""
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
        if not lines and "walk" in runs[0]:
            walk, fmt = runs[0]["walk"], runs[0]["format"]
            if not (walk["passed"] and walk["corridors_passed"] and fmt["passed"]):
                print(f"    {case.name}: fails its gates: {walk['failed'][:3]} {fmt['failed']}")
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
    ap.add_argument("--jobs", type=int, default=1,
                    help=f"check: builds side by side, at most {MAX_JOBS}")
    ap.add_argument("--force", action="store_true", help="record: overwrite existing records")
    ap.add_argument("--out", help="the folder builds go in, each removed once read")
    args = ap.parse_args(argv)
    if args.command == "list":
        return show_list()
    cases = choose(args.cases, args.fast)

    from generators.decor.stock import eq_path_from_env
    if eq_path_from_env() is None and any(case.install for case in cases):
        print("equiv: set EQ_PATH to the EverQuest install: the cases are recorded with one",
              file=sys.stderr)
        return 2
    work = work_folder(args.out)
    if args.command == "record":
        return record(cases, work, args.force)
    if args.command == "stable":
        return stable(cases, work)
    return check(cases, work, args.jobs, whole=not args.cases)


if __name__ == "__main__":
    sys.exit(main())
