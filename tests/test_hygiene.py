"""
tests/test_hygiene.py
---------------------
M0 hygiene guards (see `docs/pillars/P-9-engineering/slices/S-M0-hygiene/`).

This module currently holds the outdoor-TER fork-point baseline (task 4.1). The
cave/viewer residue guards (task 14.1) are appended here later.

Fork-point baseline — why it exists
====================================
The M0 milestone deletes the cave pipeline and the legacy viewer. Those deletions
touch shared modules (`generators/builder.py`, `generators/layout.py`,
`generators/field/noise.py`, ...) that the *outdoor* (heightfield) backend also
depends on. This test pins the exact bytes the outdoor TER builder produces on the
UNCHANGED fork-point geometry, so any accidental behavioural change from a deletion
shows up as a hard failure instead of slipping through.

Fork-point commit: 99d346a7ba65ce22c2559f43a2703ccb8ac0a313
  ("Add zone-generator umbrella spec and M0 milestone spec")

Capture procedure (one-off, NOT committed — run on the fork-point code, before any
task-5 deletion, in the pinned `-Venv` worktree):

    import hashlib, tempfile
    from generators.layout import LayoutGenerator
    from tests.pbt_helpers import build_raw
    for s in OUTDOOR_BASELINE_SEEDS:
        spec = LayoutGenerator("outdoor", seed=s).generate(f"ob{s}", room_count=6)
        with tempfile.TemporaryDirectory() as d:
            _, ter_bytes, _ = build_raw(spec, d)
        print(s, hashlib.sha256(ter_bytes).hexdigest())

A later MISMATCH is a bug in the deletion that changed outdoor geometry — it is
NEVER a reason to recapture these literals. Fix the deletion instead.

Caveat (design risk): these hashes were captured in the pinned `-Venv` on this
machine. The byte-exact TER output can move across numpy versions (float ordering
/ libm differences), so a mismatch after a numpy bump is a known, separate cause —
investigate the environment before suspecting the deletion in that case.
"""

from __future__ import annotations

import hashlib
import tempfile

import pytest

from generators.layout import LayoutGenerator
from tests.pbt_helpers import build_raw


OUTDOOR_BASELINE_SEEDS = (7, 1955208177, 2147483647)

# seed -> sha256(ter_bytes).hexdigest() captured on fork-point 99d346a7
OUTDOOR_BASELINE = {
    7: "b3a852e7aa944bb982cfb7c7811b227c55a65305559ee1c16c393e9295b2e80d",
    1955208177: "638272f9fc80a96d2e0ec6622c4bfd509e4c55d71c0c7736dfb8957fd05b5da1",
    2147483647: "e51045058d3b5b3141947588004eb45bd185edab28a7dec1b718ccde7786a1e7",
}


@pytest.mark.parametrize("seed", OUTDOOR_BASELINE_SEEDS)
def test_outdoor_ter_matches_fork_point(seed):
    """The outdoor TER builder reproduces its fork-point bytes exactly.

    A failure means an M0 deletion changed outdoor geometry — fix the deletion,
    do not recapture the literal (see module docstring).
    """
    spec = LayoutGenerator("outdoor", seed=seed).generate(f"ob{seed}", room_count=6)
    with tempfile.TemporaryDirectory() as d:
        _, ter_bytes, _ = build_raw(spec, d)
    got = hashlib.sha256(ter_bytes).hexdigest()
    assert got == OUTDOOR_BASELINE[seed], (
        f"outdoor TER for seed {seed} drifted from the fork-point baseline; "
        f"an M0 deletion likely changed outdoor geometry"
    )

# ======================================================================
# Residue guards (task 14.1)
# ======================================================================
# Static checks that lock in the cave-pipeline removal (tasks 5.x) and the
# legacy-viewer removal (task 6.x). They scan the tracked `*.py` source and a
# few non-Python surfaces (web/index.html, requirements.txt) for tokens that
# MUST be gone. A failure here means a prior deletion left residue behind — it
# is a real finding to escalate, NOT something this test module should "fix" by
# deleting code.
#
# This module is EXCLUDED from the scans (it necessarily names the forbidden
# tokens). To make that exclusion belt-and-suspenders, every forbidden token is
# built by string CONCATENATION below so this file never contains the literal
# token even as a byte sequence — a scanner that forgot to exclude us still
# wouldn't match.

import ast
import re
import subprocess
from pathlib import Path

# Repo root = parent of this tests/ directory.
_REPO_ROOT = Path(__file__).resolve().parent.parent
_THIS_REL = "tests/test_hygiene.py"

# Forbidden tokens, assembled by concatenation so they don't appear literally
# in this file's own source.
_TOK_FBM = "fbm" + "_field"
_TOK_BUILD_ORGANIC = "_build" + "_organic"
_TOK_CAVE_THEMES = "_CAVE" + "_THEMES"
_TOK_SKIMAGE = "ski" + "mage"
_TOK_FAST_SIMPLIFY = "fast_" + "simplification"
_TOK_QUADRIC = "simplify_" + "quadric_decimation"
_TOK_FLASK = "fl" + "ask"
_TOK_VIEWER = "view" + "er"
_TOK_ARGS_PREVIEW = "args." + "preview"

# The deleted cave field modules (basename stems, built so the names below
# aren't a literal import line here).
_DELETED_FIELD_STEMS = ("ca" + "ve", "fea" + "tures", "me" + "sh", "s" + "df")

# The defined zone-type vocabulary after the wave-2 rename (outdoor ->
# wilderness). Kept equal to generators.zone_types.DEFINED_ZONE_TYPES.
DEFINED_ZONE_TYPES = {"dungeon", "city", "wilderness", "outdoor_dungeon"}


def _tracked_py_files():
    """Tracked *.py paths (repo-relative, forward slashes), minus this module."""
    out = subprocess.run(
        ["git", "ls-files", "*.py"],
        cwd=_REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    files = []
    for line in out.splitlines():
        rel = line.strip().replace("\\", "/")
        if not rel or rel == _THIS_REL:
            continue
        files.append(rel)
    return files


def _read(rel):
    return (_REPO_ROOT / rel).read_text(encoding="utf-8", errors="replace")


def _scan_token(token):
    """Return [(rel, lineno, line)] for every tracked .py containing `token`."""
    hits = []
    for rel in _tracked_py_files():
        for i, line in enumerate(_read(rel).splitlines(), start=1):
            if token in line:
                hits.append((rel, i, line.strip()))
    return hits


# ----------------------------------------------------------------------
# Cave-pipeline residue
# ----------------------------------------------------------------------

def test_deleted_field_modules_absent():
    """The four cave field modules must not exist."""
    for stem in _DELETED_FIELD_STEMS:
        p = _REPO_ROOT / "generators" / "field" / f"{stem}.py"
        assert not p.exists(), f"deleted cave field module reappeared: {p}"


@pytest.mark.slow
def test_no_import_of_deleted_field_modules():
    """No tracked source imports the deleted cave field modules.

    Covers absolute (`generators.field.sdf`, `generators.field import sdf`) and
    relative (`from .sdf import ...`) forms, parsed via AST so comments and
    prose don't produce false positives.
    """
    offenders = []
    for rel in _tracked_py_files():
        src = _read(rel)
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    tail = alias.name.rsplit(".", 1)[-1]
                    if tail in _DELETED_FIELD_STEMS and (
                        "field" in alias.name or alias.name in _DELETED_FIELD_STEMS
                    ):
                        offenders.append((rel, node.lineno, alias.name))
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                mod_tail = mod.rsplit(".", 1)[-1]
                # A relative import names a module from the file's own package:
                # `from .mesh import x` in generators/geometry.py is generators.mesh, not
                # the deleted generators/field/mesh.py.
                if node.level > 0:
                    pkg = rel.replace("\\", "/").split("/")[:-1]
                    pkg = pkg[:len(pkg) - (node.level - 1)]
                    mod = ".".join(pkg + ([mod] if mod else []))
                # `from generators.field.sdf import X` / `from .sdf import X` inside field/
                if mod_tail in _DELETED_FIELD_STEMS and "field" in mod.split("."):
                    offenders.append((rel, node.lineno, f"from {mod}"))
                # `from generators.field import sdf` / `from .field import sdf`
                if mod_tail == "field" or mod.endswith("field"):
                    for alias in node.names:
                        if alias.name in _DELETED_FIELD_STEMS:
                            offenders.append(
                                (rel, node.lineno, f"from {mod} import {alias.name}")
                            )
    assert not offenders, (
        "found imports of deleted cave field modules (prior deletion left "
        f"residue): {offenders}"
    )


def test_no_cave_pipeline_tokens():
    """No `fbm_field`, `_build_organic` or `_CAVE_THEMES` token survives."""
    for token in (_TOK_FBM, _TOK_BUILD_ORGANIC, _TOK_CAVE_THEMES):
        hits = _scan_token(token)
        assert not hits, (
            f"cave-pipeline token {token!r} still present (prior deletion left "
            f"residue): {hits}"
        )


def test_noise_keeps_value_noise_and_drops_sdf():
    """`generators/field/noise.py` defines `_value_noise_3d` and imports no sdf.

    Parsed via AST: the function must still be defined, and no import statement
    may reference the deleted `sdf` module (absolute or relative).
    """
    src = _read("generators/field/noise.py")
    tree = ast.parse(src)

    defines = {
        n.name
        for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    assert "_value_noise_3d" in defines, (
        "generators/field/noise.py must still define _value_noise_3d"
    )

    sdf_stem = "s" + "df"
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name.rsplit(".", 1)[-1] != sdf_stem, (
                    f"noise.py must not import {sdf_stem}: {alias.name}"
                )
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            assert mod.rsplit(".", 1)[-1] != sdf_stem, (
                f"noise.py must not import from {sdf_stem}: from {mod}"
            )
            for alias in node.names:
                assert alias.name != sdf_stem, (
                    f"noise.py must not import {sdf_stem} name: {alias.name}"
                )


def _layout_dict_keys(var_name):
    """Collect the string keys of the (single) dict literal assigned to
    `var_name` anywhere in generators/layout.py, via AST."""
    tree = ast.parse(_read("generators/layout.py"))
    keysets = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            targets = [t for t in node.targets if isinstance(t, ast.Name)]
            if any(t.id == var_name for t in targets) and isinstance(
                node.value, ast.Dict
            ):
                keys = {
                    k.value
                    for k in node.value.keys
                    if isinstance(k, ast.Constant) and isinstance(k.value, str)
                }
                keysets.append(keys)
    return keysets


def test_layout_tables_have_no_cave_key():
    """LayoutGenerator's per-theme material and light tables drop `"cave"`.

    The tables are `theme_palettes` (materials) and `colors` (light colours);
    both are theme-keyed dicts whose keys must be exactly the Defined_Themes a
    LayoutGenerator is built for. An outdoor dungeon lays its rooms out as a
    `dungeon` (generators/outdoor_dungeon.py), so it has no row of its own.
    """
    layout_types = DEFINED_ZONE_TYPES - {"outdoor_dungeon"}
    cave_key = "ca" + "ve"
    for var in ("theme_palettes", "colors"):
        keysets = _layout_dict_keys(var)
        assert keysets, f"could not find dict literal {var!r} in layout.py"
        for keys in keysets:
            assert cave_key not in keys, (
                f"layout.py {var!r} still has a {cave_key!r} key: {sorted(keys)}"
            )
            assert keys == layout_types, (
                f"layout.py {var!r} keys {sorted(keys)} != Defined_Themes "
                f"{sorted(layout_types)}"
            )


def test_no_cave_only_dependency_tokens():
    """No scikit-image / fast-simplification / quadric-decimation residue."""
    skimage_import = "import " + _TOK_SKIMAGE
    skimage_from = "from " + _TOK_SKIMAGE
    for token in (skimage_import, skimage_from, _TOK_FAST_SIMPLIFY, _TOK_QUADRIC):
        hits = _scan_token(token)
        assert not hits, (
            f"cave-only dependency token {token!r} still present: {hits}"
        )


# ----------------------------------------------------------------------
# Theme surface
# ----------------------------------------------------------------------

def test_zone_type_surface_is_three():
    """Every zone-type surface equals the Defined zone-type set.

    One source of truth, four surfaces (Req 11.3, 11.4): the schema vocabulary
    `ai.schema.VALID_ZONE_TYPES`, the server's `GET /api/zone_types` LISTING
    body, the `main.py` `--zone-type` argparse choices and the
    `web/index.html` `<option>` values must all equal `DEFINED_ZONE_TYPES`.
    """
    import ai.schema
    import server.app
    from fastapi.testclient import TestClient

    assert set(ai.schema.VALID_ZONE_TYPES) == DEFINED_ZONE_TYPES, (
        f"ai.schema.VALID_ZONE_TYPES = {ai.schema.VALID_ZONE_TYPES}"
    )

    # Server LISTING: the public /api/zone_types body (not just the module
    # constant) must advertise exactly the Defined zone types. Wave 4 (task
    # 15.5) made each entry a {name, enabled, reason} object, so read the names.
    client = TestClient(server.app.app)
    listing = client.get("/api/zone_types").json()
    listed_names = {z["name"] for z in listing["zone_types"]}
    assert listed_names == DEFINED_ZONE_TYPES, (
        f"/api/zone_types listing = {listing['zone_types']}"
    )

    # main.py --zone-type choices: parse the argparse call from source
    # (importing main would execute CLI-construction code; reading the source is
    # safe and robust). Grab the choices=[...] attached to the --zone-type arg.
    main_src = _read("main.py")
    m = re.search(r"--zone-type[\s\S]*?choices\s*=\s*list\(([^)]*)\)", main_src)
    assert m, "could not find --zone-type choices=list(...) in main.py"
    # The option derives its choices from DEFINED_ZONE_TYPES rather than a
    # literal list, so assert it references that single source of truth.
    assert "DEFINED_ZONE_TYPES" in m.group(1), (
        f"main.py --zone-type choices should derive from DEFINED_ZONE_TYPES: "
        f"{m.group(1)!r}"
    )

    # web/index.html zone-type <option value="..."> values.
    html = _read("web/index.html")
    select = re.search(r'<select id="zone-type">(.*?)</select>', html, re.S)
    assert select, "could not find the zone-type <select> in web/index.html"
    option_vals = set(re.findall(r'<option\s+value="([^"]+)"', select.group(1)))
    assert option_vals == DEFINED_ZONE_TYPES, (
        f"web/index.html zone-type <option> values = {sorted(option_vals)}"
    )


# ----------------------------------------------------------------------
# Geometry backend registry (task 12.3, Req 4.3 / 7.1)
# ----------------------------------------------------------------------

def test_backends_registry_covers_zone_types_and_has_no_cave():
    """``BACKENDS`` is keyed by exactly the defined zone types, cave absent.

    Req 7.1: the backend registry's keys equal ``DEFINED_ZONE_TYPES`` (one
    source of truth; no stray or missing zone type). And the cave backend was
    removed in M0 and must not reappear — cave returns as a dungeon archetype /
    natural style later, not as its own backend.
    """
    from generators.backends import BACKENDS
    from generators.zone_types import DEFINED_ZONE_TYPES as _DEFINED

    assert set(BACKENDS) == set(_DEFINED), (
        f"BACKENDS keys {sorted(BACKENDS)} != DEFINED_ZONE_TYPES "
        f"{sorted(_DEFINED)}"
    )
    cave_key = "ca" + "ve"
    assert cave_key not in BACKENDS, (
        f"BACKENDS must not have a {cave_key!r} backend: {sorted(BACKENDS)}"
    )


# ----------------------------------------------------------------------
# Legacy-viewer residue
# ----------------------------------------------------------------------

def test_viewer_directory_absent():
    """The legacy `viewer/` package must not exist."""
    assert not (_REPO_ROOT / _TOK_VIEWER).exists(), "legacy viewer/ reappeared"


def test_no_viewer_or_flask_imports():
    """No tracked source imports `flask` or the `viewer` package, and no
    `args.preview` token survives.

    Imports are checked via AST so the prose word "viewer" in comments/docstrings
    (which is fine) doesn't trip the guard — only an actual import of the
    `viewer` module or `flask` does.
    """
    import_offenders = []
    for rel in _tracked_py_files():
        src = _read(rel)
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".", 1)[0]
                    if top in (_TOK_FLASK, _TOK_VIEWER):
                        import_offenders.append((rel, node.lineno, alias.name))
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    top = node.module.split(".", 1)[0]
                    if top in (_TOK_FLASK, _TOK_VIEWER):
                        import_offenders.append(
                            (rel, node.lineno, f"from {node.module}")
                        )
    assert not import_offenders, (
        f"found flask/viewer imports (prior deletion left residue): "
        f"{import_offenders}"
    )

    preview_hits = _scan_token(_TOK_ARGS_PREVIEW)
    assert not preview_hits, (
        f"{_TOK_ARGS_PREVIEW!r} token still present: {preview_hits}"
    )


# ----------------------------------------------------------------------
# Deleted test module + requirements.txt
# ----------------------------------------------------------------------

def test_test_cave_module_absent():
    """`tests/test_cave.py` must not exist."""
    name = "tests/test_" + "cave.py"
    assert not (_REPO_ROOT / name).exists(), f"{name} reappeared"


def test_requirements_clean_and_pins_hypothesis():
    """requirements.txt drops the cave/viewer deps and pins the test harness."""
    lines = _read("requirements.txt").splitlines()
    forbidden = {
        "scikit-image": "scikit" + "-image",
        "fast-simplification": "fast" + "-simplification",
        "flask": _TOK_FLASK,
    }
    for label, token in forbidden.items():
        for ln in lines:
            # Ignore comment-only lines; a dep line names the token at the start.
            code = ln.split("#", 1)[0].strip().lower()
            assert token not in code, (
                f"requirements.txt still lists {label!r}: {ln!r}"
            )
    hyp_pin = "hypothesis" + "=="
    assert any(
        ln.split("#", 1)[0].strip().lower().startswith(hyp_pin) for ln in lines
    ), "requirements.txt must pin hypothesis== (test harness)"

# ----------------------------------------------------------------------
# Serialized-output rename guard (Req 11.1, 11.6)
# ----------------------------------------------------------------------
#
# The wave-2 rename moved the zone-type vocabulary from ``theme`` to
# ``zone_type`` and relocated the dungeon-content fields under a ``content``
# block in the sidecar. Legacy ``theme`` is accepted on LOAD (from_dict, the
# CLI --theme alias, the server theme input, /api/themes) but must NEVER appear
# in anything the generator SERIALIZES. This guard pins that: no ``"theme"``
# key in ZonePlan.to_dict(), ZoneSpec.to_dict(), the GLB sidecar JSON, or any
# GenerateResponse field — while the content fields (dungeon_theme,
# dungeon_race, elemental_tint) are still carried, just under their own names /
# the sidecar content block.

def _find_theme_keys(obj, path="root"):
    """Every JSON path at which a dict uses the literal key ``"theme"``.

    Recurses dicts and lists. Content-field names like ``dungeon_theme`` are a
    different key and are intentionally NOT matched (exact ``"theme"`` only).
    """
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "theme":
                hits.append(path)
            hits.extend(_find_theme_keys(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(_find_theme_keys(v, f"{path}[{i}]"))
    return hits


@pytest.mark.slow
def test_serialized_output_has_no_theme_key():
    """No ``"theme"`` key in any serialized output; content fields survive.

    Req 11.1 (the rename is complete on the WRITE side) and Req 11.6 (the
    dungeon-content layer is preserved). Covers the four serialized surfaces:
    ``ZonePlan.to_dict()``, ``ZoneSpec.to_dict()``, the GLB ``.json`` sidecar,
    and the server ``GenerateResponse`` (recursively, including its nested
    ``plan`` dict).
    """
    import json
    from fastapi.testclient import TestClient

    from ai.schema import ZonePlan
    from generators.zone_spec import ZoneSpec
    import server.app as app_mod

    # 1) ZonePlan.to_dict() — a plan carrying content fields.
    plan = ZonePlan(
        name="g", zone_type="wilderness", room_count=4,
        dungeon_theme="temple", dungeon_race="lizardman", elemental_tint="lava",
    )
    plan_d = plan.to_dict()
    assert _find_theme_keys(plan_d, "ZonePlan") == [], (
        f"ZonePlan.to_dict() still emits a 'theme' key: {plan_d}"
    )
    assert plan_d["zone_type"] == "wilderness"
    for cf in ("dungeon_theme", "dungeon_race", "elemental_tint"):
        assert cf in plan_d, f"ZonePlan.to_dict() dropped content field {cf!r}"

    # 2) ZoneSpec.to_dict() — a spec carrying content fields.
    spec = ZoneSpec(
        name="g", zone_type="dungeon",
        dungeon_theme="temple", dungeon_race="lizardman", elemental_tint="lava",
    )
    spec_d = spec.to_dict()
    assert _find_theme_keys(spec_d, "ZoneSpec") == [], (
        f"ZoneSpec.to_dict() still emits a 'theme' key: {spec_d}"
    )
    assert spec_d["zone_type"] == "dungeon"
    for cf in ("dungeon_theme", "dungeon_race", "elemental_tint"):
        assert cf in spec_d, f"ZoneSpec.to_dict() dropped content field {cf!r}"

    # 3) & 4) Build a real zone through the server so the WRITTEN sidecar and
    # the GenerateResponse are both exercised on the same generate.
    with tempfile.TemporaryDirectory() as d:
        app_mod.OUTPUT_DIR = Path(d)
        client = TestClient(app_mod.app)
        resp = client.post("/api/generate", json={
            "zone_type": "dungeon", "rooms": 4, "seed": 7,
        })
        assert resp.status_code == 200, resp.text
        body = resp.json()

        # GenerateResponse (recursively, incl. the nested plan dict).
        assert _find_theme_keys(body, "GenerateResponse") == [], (
            f"GenerateResponse carries a 'theme' key: "
            f"{_find_theme_keys(body, 'GenerateResponse')}"
        )
        assert body["zone_type"] == "dungeon"

        # The GLB sidecar JSON written next to the .glb. task 15.4 moved
        # accepted builds into <zone_id>/v<version>/, so the sidecar lives there
        # (the flat URL still names <id>.zone.json).
        zone_url = body["zone_url"]           # e.g. /api/zones/<id>.zone.json
        sidecar_path = Path(d) / body["id"] / "v1" / Path(zone_url).name
        assert sidecar_path.exists(), f"sidecar not written at {sidecar_path}"
        sidecar = json.loads(sidecar_path.read_text())
        assert _find_theme_keys(sidecar, "sidecar") == [], (
            f"sidecar carries a 'theme' key: {_find_theme_keys(sidecar, 'sidecar')}"
        )
        # Content survives under the sidecar 'content' block (Req 11.6).
        assert "content" in sidecar, "sidecar dropped the content block"
        for cf in ("dungeon_theme", "dungeon_race", "elemental_tint"):
            assert cf in sidecar["content"], (
                f"sidecar content block dropped {cf!r}"
            )

# ======================================================================
# Surface guards (task 17.10, Req 2.3 / 8.1)
# ======================================================================
#
# Wave 5 rebuilt the controls surface down to the geometry slice (tasks 17.7
# CLI, 17.9 Web_App). These guards pin that the surface STAYS that small: no
# richer "mode"-style control leaked in (topology / district / purpose /
# builder / inhabitants / condition / element), and no ``target`` field exists
# on any plan / spec / request surface — the server IGNORES an incoming
# ``target_shortname`` via ``extra="ignore"`` (task 17.6), which is fine; the
# guard is only that ``target`` is never a real FIELD.
#
# As elsewhere in this module the forbidden names are assembled by string
# CONCATENATION so this file never contains the literal control id / option
# name, and it stays excluded from the generic ``*.py`` scans by ``_THIS_REL``.

# The forbidden control ids / CLI option names (Req 2.3). District left the list when
# Districts landed (districts spec task 5); the page and CLI call a Purpose "theme". Built so the
# literals don't appear verbatim in this file.
_FORBIDDEN_CONTROLS = (
    "top" + "ology",
    "pur" + "pose",
    "buil" + "der",
    "inhab" + "itants",
    "cond" + "ition",
    "ele" + "ment",
)

# The target field name (and its longer serialized form). Built by
# concatenation for the same reason.
_TOK_TARGET = "tar" + "get"
_TOK_TARGET_SHORT = "tar" + "get_shortname"

# The geometry-slice control ids the Web_App is allowed to carry, plus the
# header's seed: the ONLY <... id="..."> values
# that drive generation. Everything else in index.html is a display/overlay id
# (m-*, t-*, status, panel, …) and is not an input control.
_ALLOWED_WEB_INPUT_IDS = {
    "zone-type", "rooms", "size", "verticality", "locks",  # geometry slice
    "hidden-walls",  # walls a player walks through (step 329)
    "seed",
    "edge-n", "edge-e", "edge-s", "edge-w",  # wilderness map edges (task 3)
    "trees",  # wilderness tree density (trees spec task 9)
    # Sites and who builds them (wilderness POIs task 8, step 10 decision 6).
    # The singular "inhabitant" doesn't contain the forbidden plural token.
    "sites", "inhabitant",
    "layout", "rule-set",  # graph layouts (graph-layout spec task 11)
    "finish", "structure", "clutter", "overlay",  # how rooms lean (room layouts spec task 21)
    "dungeon-theme", "dungeon-race",  # graph-layout spec task 14
    "decor", "decor-seed",  # Props in rooms (room-decor spec task 10)
    "decor-layers",  # decor layers on top of the theme's (decor-rules spec task 5)
    "rooms-seed",  # rooms and Sites on the same World (world-sockets spec task 8)
    "districts",  # Districts on a dungeon (districts spec task 7)
    "winding",  # how far rough corridors stray (winding-control spec task 3)
    "hall-length",  # how long halls run (hall-length spec task 3)
    # The Districts group: relationship, each District's theme and race (district races task 9).
    "district-relationship", "district-theme-1", "district-theme-2", "district-theme-3",
    "district-race-1", "district-race-2", "district-race-3",
    # The Export row (export spec task 7): it exports a finished build and
    # never feeds a generate (umbrella Req 8.6).
    "export-filter", "export-shortname", "export-clear-spawns",
    # The Edit section's list (S-464): one edit op on a finished version, sent
    # to the edit route; it never feeds a generate.
    "edit-op",
    # The Element select (P-1-18, S-41 task 2): the plan's elemental_tint, as
    # Theme and Race joined above. The only id the "element" token lets through.
    "elemental-tint",
    # The Textures select (S-223 task 1): the build's Texture_Mode, every zone type.
    "textures",
    # The Art pack select (S-483 task 3): an accepted pack asked for by name.
    "pack",
}

# Ids a forbidden token may appear in: each one a control a later step named
# (the token still stops any other richer control).
_TOKEN_EXEMPT_IDS = {"elemental-tint"}  # P-1-18, S-41 task 2
# The CLI options a forbidden token may appear in, the same way: the page's names (S-46 task 1).
_TOKEN_EXEMPT_CLI_OPTIONS = {"--elemental-tint"}

# The CLI ``generate`` option/flag names the geometry slice is allowed to add,
# plus the non-geometry housekeeping options the task names explicitly.
_ALLOWED_CLI_OPTIONS = {
    # geometry slice
    "--zone-type", "--rooms", "--size", "--verticality", "--locks", "--seed",
    "--hidden-walls",  # walls a player walks through (step 329)
    "--edges",  # wilderness Rim declaration (wilderness spec task 2)
    "--trees",  # wilderness tree density (trees spec task 8)
    "--sites", "--inhabitant",  # Sites (wilderness POIs task 8, step 10 decision 6)
    "--layout", "--rule-set",  # layout engine (graph-layout spec task 10)
    "--walls",  # wall style (room walls spec task 7)
    "--features",  # what stands in rooms (room layouts spec task 7)
    "--finish", "--structure", "--clutter", "--overlay",  # how rooms lean (room layouts spec task 21)
    "--decor", "--decor-seed",  # Props in rooms (room-decor spec task 10)
    "--decor-layer",  # decor layers on top of the theme's (decor-rules spec task 2)
    "--decor-layers",  # the same, by the page's name (step 46 task 1)
    # the page's Content and corridor controls, by the page's names (step 46 task 1, P-1-8)
    "--dungeon-theme", "--dungeon-race", "--elemental-tint", "--winding", "--hall-length",
    "--rooms-seed",  # rooms and Sites on the same World (world-sockets spec task 8)
    "--districts", "--district-theme", "--district-relationship",  # Districts (districts spec task 5)
    "--textures",  # the build's Texture_Mode, the page's Textures (S-229 task 1)
    "--pack",  # an accepted art pack asked for by name, the page's Art pack (S-483 task 1)
    "--gltf",  # also write the zone as glTF (S-463 task 4)
    # the export command (export spec task 6), not generate's
    "--shortname", "--clear-spawns",
    # an edit of a Server zone (zone-generator-edits task 4), not generate's
    "--edit",
    # housekeeping the task allows
    "--output", "--ter-version", "--no-validate",
    # deprecated aliases that share a dest (still a legacy input surface)
    "--theme", "--allow-invalid",
}


def _web_input_ids():
    """The GENERATION-driving controls in web/index.html.

    Every ``id="..."`` on an <input>/<select>/<textarea>, minus the viewport
    overlay toggles (the established ``t-`` prefix: wireframe, lights, regions,
    gates, room-id labels). Those toggles change what the 3D view DRAWS — they
    never feed a generate — so they're out of scope for the geometry-slice
    guard, which is about the controls that build a zone. Display spans and
    buttons aren't <input>/<select>/<textarea>, so they're already excluded.
    """
    html = _read("web/index.html")
    ids = set()
    for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", html, re.I):
        attrs = m.group(2)
        idm = re.search(r'\bid="([^"]+)"', attrs)
        if idm and not idm.group(1).startswith("t-"):
            ids.add(idm.group(1))
    return ids


def _all_web_ids():
    """Every ``id="..."`` anywhere in web/index.html (any element)."""
    return set(re.findall(r'\bid="([^"]+)"', _read("web/index.html")))


def _cli_option_strings():
    """Every ``--option`` string argparse registers in main.py.

    Parsed from source via AST: collect the string literals passed positionally
    to any ``add_argument(...)`` call that begin with ``--`` (the option names
    and flags). Importing main.py would run CLI-construction code, so reading
    the source is the safe, robust approach the sibling theme-surface guard also
    uses.
    """
    tree = ast.parse(_read("main.py"))
    opts = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            name = getattr(fn, "attr", None) or getattr(fn, "id", None)
            if name != "add_argument":
                continue
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    if arg.value.startswith("--"):
                        opts.add(arg.value)
    return opts


def test_no_forbidden_control_ids_in_web_app():
    """web/index.html carries no richer-mode control (Req 2.3).

    None of topology / purpose / builder / inhabitants / condition /
    element may appear as a control id, and the input controls must be exactly
    the geometry slice (zone-type, rooms, size, verticality, locks) plus the
    header's seed. A leak here means a control from a
    wider surface slipped into the Web_App.
    """
    all_ids = _all_web_ids()
    for tok in _FORBIDDEN_CONTROLS:
        offenders = {i for i in all_ids if tok in i} - _TOKEN_EXEMPT_IDS
        assert not offenders, (
            f"forbidden control token {tok!r} appears in a web/index.html id: "
            f"{sorted(offenders)}"
        )

    input_ids = _web_input_ids()
    extra = input_ids - _ALLOWED_WEB_INPUT_IDS
    assert not extra, (
        f"web/index.html has input/select controls outside the geometry slice "
        f"+ seed: {sorted(extra)} (allowed: "
        f"{sorted(_ALLOWED_WEB_INPUT_IDS)})"
    )


def test_no_forbidden_options_in_cli():
    """main.py's generate command carries no richer-mode option (Req 2.3).

    None of topology / purpose / builder / inhabitants / condition /
    element may appear as an option name, and the registered options must be a
    subset of the geometry slice plus name/output/ter-version/no-validate (and
    the deprecated aliases). A leak means a wider-surface option was added to
    the CLI.
    """
    opts = _cli_option_strings()
    for tok in _FORBIDDEN_CONTROLS:
        offenders = {o for o in opts if tok in o} - _TOKEN_EXEMPT_CLI_OPTIONS
        assert not offenders, (
            f"forbidden control token {tok!r} appears in a main.py CLI option: "
            f"{sorted(offenders)}"
        )

    extra = opts - _ALLOWED_CLI_OPTIONS
    assert not extra, (
        f"main.py generate has options outside the geometry slice + "
        f"housekeeping: {sorted(extra)} (allowed: {sorted(_ALLOWED_CLI_OPTIONS)})"
    )


def test_no_target_field_on_any_surface():
    """No ``target`` field exists on any plan / spec / request / UI surface.

    Req 8.1: the per-zone ``target_shortname`` escape hatch is GONE as a field.
    Checked on five surfaces:
      1. ``ZonePlan`` dataclass fields,
      2. ``ZoneSpec`` dataclass fields,
      3. ``GenerateRequest`` model fields,
      4. the main.py CLI option names,
      5. web/index.html control ids.

    The server still ACCEPTS an incoming ``target_shortname`` (ignored via
    ``extra="ignore"``, task 17.6) — that is fine and is NOT a field, so it does
    not appear in ``GenerateRequest.model_fields``. This guard only forbids a
    real field named ``target`` (or ``target_shortname``).
    """
    from ai.schema import ZonePlan
    from generators.zone_spec import ZoneSpec
    from server.app import GenerateRequest

    forbidden = {_TOK_TARGET, _TOK_TARGET_SHORT}

    plan_fields = set(ZonePlan.__dataclass_fields__)
    assert not (plan_fields & forbidden), (
        f"ZonePlan has a target field: {sorted(plan_fields & forbidden)}"
    )

    spec_fields = set(ZoneSpec.__dataclass_fields__)
    assert not (spec_fields & forbidden), (
        f"ZoneSpec has a target field: {sorted(spec_fields & forbidden)}"
    )

    req_fields = set(GenerateRequest.model_fields)
    assert not (req_fields & forbidden), (
        f"GenerateRequest has a target field: {sorted(req_fields & forbidden)}"
    )

    cli_opts = _cli_option_strings()
    cli_offenders = {o for o in cli_opts if _TOK_TARGET in o}
    assert not cli_offenders, (
        f"main.py CLI has a target option: {sorted(cli_offenders)}"
    )

    web_offenders = {i for i in _all_web_ids() if _TOK_TARGET in i}
    assert not web_offenders, (
        f"web/index.html has a target control id: {sorted(web_offenders)}"
    )


# ======================================================================
# Format-checker / Sidecar hygiene (task 20.8, Req 9.4)
# ======================================================================
#
# Two deliberate absences the M1 design pins:
#   * the Format_Checker drops the umbrella ``normals_resolve`` check (Req 9.4,
#     deferred to M3 with normal maps) — it must not appear in the checker's
#     CHECK_NAMES tuple nor anywhere in analyzer/rof2check.py source; and
#   * nothing writes a legacy ``shortname`` key into the Sidecar (task 19.4) —
#     a freshly built zone's ``.zone.json`` carries no ``shortname``.
#
# These name the tokens literally; this module is excluded from the generic
# ``*.py`` token scans above (``_THIS_REL``), and the cave/viewer scanners only
# look for their own specific tokens, so a literal here trips nothing.

_TOK_NORMALS_RESOLVE = "normals_resolve"
_TOK_SHORTNAME = "shortname"


def test_rof2check_has_no_normals_resolve():
    """``analyzer/rof2check.py`` defines no ``normals_resolve`` check (Req 9.4).

    The umbrella RoF2 format check had a ``normals_resolve`` check; M1 drops it
    deliberately (the normal-map format check is deferred to M3). Assert it is
    absent BOTH from the public ``CHECK_NAMES`` tuple (the single source of
    truth) and from the report of a built zone — and, belt-and-suspenders, that
    the token does not appear as a check-name string literal in the module.
    """
    from analyzer.rof2check import CHECK_NAMES, check_eqg

    assert _TOK_NORMALS_RESOLVE not in CHECK_NAMES, (
        f"rof2check CHECK_NAMES must not include {_TOK_NORMALS_RESOLVE!r}: "
        f"{CHECK_NAMES}"
    )

    # Build a small dungeon and run the checker; the report's check names must
    # not contain normals_resolve either (CHECK_NAMES is the source, but this
    # pins the actual produced report too).
    spec = LayoutGenerator(zone_type="dungeon", seed=7).generate(
        "normchk", room_count=4)
    with tempfile.TemporaryDirectory() as d:
        from generators.builder import ZoneBuilder
        result = ZoneBuilder(spec).build(output_dir=d, write_glb=False)
        report = check_eqg(Path(result.eqg_path), spec)
    report_names = {c.name for c in report.checks}
    assert _TOK_NORMALS_RESOLVE not in report_names, (
        f"a built-zone format report must not include {_TOK_NORMALS_RESOLVE!r}: "
        f"{sorted(report_names)}"
    )

    # The token must not appear as a quoted check-name in the module source.
    src = _read("analyzer/rof2check.py")
    quoted = (f'"{_TOK_NORMALS_RESOLVE}"', f"'{_TOK_NORMALS_RESOLVE}'")
    for q in quoted:
        assert q not in src, (
            f"rof2check source still names a {_TOK_NORMALS_RESOLVE!r} check: {q}"
        )


def test_sidecar_has_no_shortname_key():
    """A freshly built zone's Sidecar carries no legacy ``shortname`` key.

    task 19.4 dropped the legacy ``shortname`` on load and writes none; the
    Sidecar names the zone by its Build_Name ``name`` only. Build a real dungeon
    and assert the written ``.zone.json`` dict (recursively) has no
    ``shortname`` key, while the ``name`` key is present and equals the
    (lower-cased) Build_Name.
    """
    import json

    from generators.builder import ZoneBuilder

    spec = LayoutGenerator(zone_type="dungeon", seed=7).generate(
        "snchk", room_count=4)
    with tempfile.TemporaryDirectory() as d:
        result = ZoneBuilder(spec).build(output_dir=d, write_glb=False)
        sidecar = json.loads(Path(result.sidecar_path).read_text(encoding="utf-8"))

    def _has_key(obj, key):
        if isinstance(obj, dict):
            if key in obj:
                return True
            return any(_has_key(v, key) for v in obj.values())
        if isinstance(obj, list):
            return any(_has_key(v, key) for v in obj)
        return False

    assert not _has_key(sidecar, _TOK_SHORTNAME), (
        f"the Sidecar must not carry a {_TOK_SHORTNAME!r} key: {sidecar}"
    )
    assert sidecar.get("name") == "snchk", (
        f"the Sidecar should name the zone by its Build_Name: {sidecar.get('name')!r}"
    )
