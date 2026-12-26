"""
server/app.py
-------------
FastAPI backend that wraps the procedural generators for the browser UI.

The browser POSTs generation parameters (theme, room count, elevation) and
gets back a zone id. It then fetches the GLB and the zone.json sidecar to
render and walk the zone.

Randomness: every /generate call uses a fresh random seed unless the caller
explicitly pins one, so identical inputs still produce different zones.

Run:
    uvicorn server.app:app --reload --port 8000
or:
    python -m server.app
"""

from __future__ import annotations

import functools
import hashlib
import json
import logging
import mimetypes
import re
import subprocess
import sys
import threading
from collections import Counter
from datetime import datetime, timezone
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Any, Callable, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, StrictStr

from core.env import env_value
from core.paths import OutputRoot, assert_output_allowed, new_zone_id
from generators.builder import (DEFAULT_PACK, asked_pack, offered_packs, with_decor_layers,
                                with_district_notes)
from generators.pipeline import (
    REASON_DEGRADED, REASON_EDIT, REASON_PINNED, generate_validated, GenerationFailed,
)
from generators.quality import quality_summary
from generators.textures.factory import TEXTURE_MODES, texture_mode
from generators.wilderness.matrix import StrandedAreaError
from generators.zone_types import (
    DEFINED_ZONE_TYPES, DEFAULT_ZONE_TYPE, LANDSCAPE_ZONE_TYPES, canonical_zone_type,
    ENABLED_ZONE_TYPES, is_enabled, zone_type_listing,
)
from analyzer.style_builder import REFERENCE_ZONES
from ai.expand import plan_to_spec
from ai.schema import (
    LAYOUT_ZONE_TYPES, VALID_DUNGEON_RACES, VALID_DUNGEON_THEMES, VALID_LAYOUTS,
    SCALE_CONTROLS, VALID_FEATURES, ZonePlan, available_overlays, available_rule_sets, available_wall_styles,
    scale_control, VALID_SITES, available_inhabitants,
    DECOR_ZONE_TYPES, DEFAULT_DECOR, VALID_DECOR, decor_seed, rooms_seed,
    HIDDEN_WALL_ZONE_TYPES, VALID_HIDDEN_WALLS,
)
from server.licence_page import licence_page

logger = logging.getLogger("eq_s3d.server")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT        = Path(__file__).parent.parent
OUTPUT_DIR  = ROOT / "output" / "web"
WEB_DIST    = ROOT / "web" / "dist"      # built front-end (Vite build)
FAILURE_LOG = ROOT / "output" / "validation_failures.jsonl"  # triage feed

# Refusal (Req 10.2): BEFORE the OUTPUT_DIR is created, at IMPORT time, refuse
# an output directory that overlaps the EQ_PATH install — so importing
# ``server.app`` with an overlapping EQ_PATH raises ``OutsideOutputError`` and
# the server never starts (uvicorn fails to load the app). EQ_PATH unset (or
# non-overlapping) ⇒ the check passes and import proceeds normally.
assert_output_allowed(OUTPUT_DIR, env_value("EQ_PATH"))

# Create the output dir through an OutputRoot so the creation itself is
# confinement-checked (it is the root, so this is a plain mkdir of the root).
OutputRoot(OUTPUT_DIR).mkdir()

# The available zone types come from the single source of truth
# (generators/zone_types.py); the server no longer keeps its own list.
VALID_ZONE_TYPES = list(DEFINED_ZONE_TYPES)

# ---------------------------------------------------------------------------
# Per-build file serving (task 15.5)
# ---------------------------------------------------------------------------
#
# The pipeline (task 15.4) moves an accepted build's files into
# output/web/<zone_id>/v<version>/<zone_id>.*, with the EQ map files under its
# ``maps/`` subfolder (M2). The routes that serve them
# (`/api/zones/{zone_id}/{version}/{filename}` and `.../maps/{filename}`) are
# deliberately strict: each URL segment must match SEGMENT_RE and contain no
# `..`, the file extension must be in the Build_File_Allow_List for its folder,
# and the resolved path must still lie inside the build directory under
# OUTPUT_DIR — so no crafted segment can read outside the output tree.

# A single path segment: letters, digits, underscore, dot and hyphen only.
# Rejects `/`, `\`, drive letters; `..` (and a bare `.`) are refused separately.
SEGMENT_RE = re.compile(r"^[A-Za-z0-9_.-]+$")

# The Build_File_Allow_List, split by folder: the build dir root holds the
# archive, preview, sidecar and map SVG; ``maps/`` holds only the EQ map
# ``.txt`` files. Anything else (a stray ``.py``, ``.jsonl``, a ``.txt`` at the
# root) is refused before any file access.
BUILD_FILE_EXTS = (".eqg", ".glb", ".zone.json", ".map.svg", ".png", ".sql", ".zip")
MAPS_FILE_EXTS = (".txt",)
MAPS_SUBDIR = "maps"

# Final extension -> media type for the FileResponse.
_MEDIA_BY_EXT = {
    ".txt": "text/plain; charset=us-ascii",
    ".eqg": "application/octet-stream",
    ".svg": "image/svg+xml",
    ".glb": "model/gltf-binary",
    ".json": "application/json",
    ".png": "image/png",
    ".sql": "application/sql",
    ".zip": "application/zip",
}


def _file_extension(filename: str) -> str:
    """The final extension of ``filename``, lower-cased (the media-type key).

    Multi-dot names like ``gen_123.zone.json`` / ``gen_123.map.svg`` give
    ``.json`` / ``.svg``; the allow-list itself checks the double suffix.
    """
    dot = filename.rfind(".")
    return filename[dot:].lower() if dot != -1 else ""


def _rooms(plan, rooms_seed):
    """``plan`` with the pipeline's rerolled rooms seed, if it drew one (task 19)."""
    import dataclasses
    return plan if rooms_seed is None else dataclasses.replace(plan, rooms_seed=rooms_seed)


def _safe_segment(seg: str) -> bool:
    """One URL segment is a single safe path component (Req 9.3). ``fullmatch``,
    not ``match``: ``$`` also matches before a trailing newline, so ``match``
    let ``gen_t\\n`` through to the filesystem."""
    return bool(SEGMENT_RE.fullmatch(seg)) and ".." not in seg and seg != "."

# ---------------------------------------------------------------------------
# Build identity (which code is this process actually running?)
# ---------------------------------------------------------------------------
#
# The server runs with reload=False, so edits/commits made after it started are
# NOT live until a restart. BUILD_INFO is captured once, at import (= process
# start); /api/version recomputes the same values per request and reports
# `stale` when they differ, so the web UI can warn instead of silently showing
# geometry from old code.

REPO_ROOT = Path(__file__).resolve().parent.parent   # works in worktrees too
# Python source the server imports; edits here change generated output.
SOURCE_DIRS = ("ai", "analyzer", "core", "exporters", "generators", "scene", "server")
UNKNOWN = "unknown"


def _git(*args: str) -> Optional[str]:
    """Run a git command in the repo root; stripped stdout, or None on failure."""
    try:
        out = subprocess.run(
            ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def _current_commit() -> str:
    """Full HEAD commit hash right now ("unknown" without git)."""
    return _git("rev-parse", "HEAD") or UNKNOWN


def _source_fingerprint() -> str:
    """Short hash over (relative path, mtime_ns, size) of the server's .py source.

    Catches uncommitted edits made after startup, which a HEAD comparison alone
    misses. Stat-only (no file reads), so it's cheap enough per request.
    """
    h = hashlib.sha1()
    files = sorted(
        p for d in SOURCE_DIRS for p in (REPO_ROOT / d).rglob("*.py")
    )
    for p in files:
        try:
            st = p.stat()
        except OSError:
            continue  # vanished between glob and stat; skip it
        rel = p.relative_to(REPO_ROOT).as_posix()
        h.update(f"{rel}\0{st.st_mtime_ns}\0{st.st_size}\n".encode())
    return h.hexdigest()[:12]


#: The data a build reads besides the code (P-1-58): the rule files and the style profiles.
#: An edit here changes what a build makes, so it is part of a warmed build's key.
DATA_ROOTS = (REPO_ROOT / "rules", REPO_ROOT / "styles")


def _data_fingerprint() -> str:
    """Short hash over (path, mtime_ns, size) of every file under ``DATA_ROOTS``, read now.

    Stat-only like ``_source_fingerprint`` (about 60 files), so a warmed look link taken after
    a rule save, or a hand edit to a rule file, misses the build kept before it."""
    h = hashlib.sha1()
    for root in DATA_ROOTS:
        for p in sorted(root.rglob("*")):
            try:
                st = p.stat()
            except OSError:
                continue  # vanished between glob and stat; skip it
            if not p.is_file():
                continue
            rel = p.relative_to(root.parent).as_posix()
            h.update(f"{rel}\0{st.st_mtime_ns}\0{st.st_size}\n".encode())
    return h.hexdigest()[:12]


def _capture_build_info() -> dict:
    commit = _current_commit()
    dirty_out = _git("status", "--porcelain", "--untracked-files=no")
    return {
        "commit": commit,
        "short": commit[:7] if commit != UNKNOWN else UNKNOWN,
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD") or UNKNOWN,
        # Uncommitted changes to tracked files at startup (None -> no git).
        "dirty": bool(dirty_out) if dirty_out is not None else False,
        "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_fingerprint": _source_fingerprint(),
    }


BUILD_INFO = _capture_build_info()

# ---------------------------------------------------------------------------
# Network binding (loopback only) and CORS
# ---------------------------------------------------------------------------

# The server binds the loopback interface only; it is never exposed off-box.
# HOST/PORT are module-level so the __main__ path is testable without a real
# bind (Req 9.1).
HOST = "127.0.0.1"
PORT = 8000

# Exactly the origins the browser front-end is served from. An explicit list
# (never "*") means Starlette echoes the request Origin only when it matches
# one of these, so credentials/other origins are never granted (Req 9.2-9.4).
WEB_APP_ORIGINS = (
    "http://127.0.0.1:8000", "http://localhost:8000",     # same-origin (web/dist)
    "http://localhost:5173", "http://127.0.0.1:5173",     # frontend port
)


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

@asynccontextmanager
async def _lifespan(_app: FastAPI):
    """Server startup: point process temp files at ``OUTPUT_DIR/.tmp`` (Req 10.1).

    Runs on the server's STARTUP path (when the ASGI server starts the app),
    never at import — so merely importing ``server.app`` (as the test suite
    does) does NOT mutate the global ``tempfile.tempdir`` and the suite's own
    temp dirs are untouched. The ``.tmp`` dir is confinement-checked and created
    through the OutputRoot.
    """
    import tempfile
    tempfile.tempdir = str(OutputRoot(OUTPUT_DIR).mkdir(".tmp"))
    # The room view's one-time loads and the newest build's floor, off the request path
    # (S-92-Req-1).
    threading.Thread(target=_room_view_start, daemon=True, name="room-view-start").start()
    yield


app = FastAPI(title="eq_s3d zone generator", version="0.3.0",
              lifespan=_lifespan)


class LocalCORSMiddleware(CORSMiddleware):
    """Explicit-origin CORS that also closes a stock-Starlette leak.

    Starlette's ``CORSMiddleware`` short-circuits every preflight (an OPTIONS
    with ``Access-Control-Request-Method``) into a canned 200 response whose
    ``Access-Control-Allow-*`` headers are precomputed and emitted *regardless*
    of whether the request Origin is actually allowed. That hands a disallowed
    origin a usable CORS grant on preflight. We override ``preflight_response``
    and strip every ``Access-Control-Allow-*`` header back off when the Origin
    isn't in the allow list, so a foreign preflight gets no grant (Req 9.3, 9.7).
    """

    def preflight_response(self, request_headers):
        resp = super().preflight_response(request_headers)
        if not self.is_allowed_origin(request_headers["origin"]):
            for k in [k for k in resp.headers
                      if k.lower().startswith("access-control-allow-")]:
                del resp.headers[k]
        return resp


# Loopback-only CORS: explicit origins, GET/POST, Content-Type only. No
# credentials and no exposed headers.
app.add_middleware(
    LocalCORSMiddleware,
    allow_origins=list(WEB_APP_ORIGINS),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(RequestValidationError)
async def _validation_to_400(request: Request, exc: RequestValidationError):
    """Turn any ``/api/generate`` body-validation error into a 400 that names
    the offending field, instead of FastAPI's default raw 422 (Req 2.5).

    A ``StrictInt`` field fed a float/bool/string, or any other schema error on
    the generate body, surfaces as ``"<field> must be an integer"`` (for the
    integer fields) or ``"<field>: <message>"`` — always a 400 naming the field
    (``loc[-1]``), never a 422. Other routes keep FastAPI's default handling.
    """
    if not request.url.path.startswith(("/api/generate", "/api/rebuild", "/api/edit")):
        # Preserve the default 422 for every other route.
        return JSONResponse(status_code=422, content={"detail": exc.errors()})

    errors = exc.errors()
    detail = "invalid request"
    if errors:
        err = errors[0]
        loc = err.get("loc", ())
        field = str(loc[-1]) if loc else "body"
        # The StrictInt fields (seed, rooms) read most clearly as "must be an
        # integer"; everything else keeps the validator's own message.
        if field in ("seed", "decor_seed", "rooms_seed", "rooms", "room_count", "locks"):
            detail = f"{field} must be an integer"
        else:
            detail = f"{field}: {err.get('msg', 'invalid value')}"
    return JSONResponse(status_code=400, content={"detail": detail})


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

# The Pinned_Seed domain: a 32-bit non-negative integer (Req 2.5). A pinned seed
# outside this range is a 400 naming ``seed``.
SEED_MIN = 0
SEED_MAX = 2_147_483_647

# The integer kinds the controls dict may NOT carry for its numeric fields. A
# JSON ``bool`` is an ``int`` subclass in Python, so it must be rejected
# explicitly; floats, strings, lists and null are rejected as non-int kinds.


def _require_int(d: dict, key: str) -> None:
    """Reject a controls value that is present but not a JSON integer.

    Mirrors the ``StrictInt`` guard the top-level fields get from pydantic: a
    ``bool`` (an ``int`` subclass in Python), ``null`` and any other non-int
    kind (float, string, list) raise an :class:`HTTPException` 400 that names
    the field, so a malformed ``controls.room_count`` / ``controls.locks`` is a
    400 — never a silent coercion, never a downstream ``int(None)`` crash, and
    never a raw 422 (Req 2.5). An ABSENT key (not in ``d``) is fine: the plan
    default fills it. A present ``null`` is NOT absent — it is a supplied
    non-integer value and is refused, because ``ZonePlan.validate`` would other-
    wise ``int(None)`` on it and 500.
    """
    if key not in d:
        return
    v = d[key]
    if v is None or isinstance(v, bool) or not isinstance(v, int):
        raise HTTPException(400, f"{key} must be an integer")


def _require_edges(c: dict[str, Any], zone_type: Optional[str]) -> Optional[dict]:
    """Pop and validate ``controls.edges`` (the wilderness Rim declaration).

    Absent -> ``None`` (every side mountain). Present on a zone type with no
    landscape (not wilderness or outdoor_dungeon), not an object, or naming an
    unknown side/type -> a 400 that names the field, before any build or write
    (the M1 controls convention).
    """
    if "edges" not in c:
        return None
    raw = c.pop("edges")
    if raw is None:
        return None
    if zone_type not in LANDSCAPE_ZONE_TYPES:
        raise HTTPException(
            400, "edges only applies to zone_type wilderness or outdoor_dungeon")
    if not isinstance(raw, dict):
        raise HTTPException(
            400, "edges must be an object mapping a side (N/E/S/W) to "
                 "mountain, river or zoneline")
    from generators.wilderness.build import normalise_edges
    try:
        return normalise_edges(raw)
    except ValueError as exc:
        raise HTTPException(400, f"edges: {exc}")


def _require_trees(c: dict[str, Any], zone_type: Optional[str]) -> Optional[str]:
    """Pop and validate ``controls.trees`` (the wilderness Density_Level).

    Absent -> ``None`` (the default decides). Present on a zone
    type with no landscape, or not one of the four levels -> a 400 that names
    the field, before any build or write (mirrors :func:`_require_edges`).
    """
    if "trees" not in c:
        return None
    raw = c.pop("trees")
    if raw is None:
        return None
    if zone_type not in LANDSCAPE_ZONE_TYPES:
        raise HTTPException(
            400, "trees only applies to zone_type wilderness or outdoor_dungeon")
    from generators.vegetation.kit import DENSITY_LEVELS
    if raw not in DENSITY_LEVELS:
        raise HTTPException(
            400, f"trees must be one of {', '.join(DENSITY_LEVELS)}")
    return raw


def _require_sites(c: dict[str, Any], zone_type: Optional[str]) -> Optional[str]:
    """Validate ``controls.sites`` / ``controls.inhabitant`` (step 10) in place.

    Absent or ``null`` -> the plan default (Sites normal, the biome's mix).
    Present on a zone type with no landscape, or not an allowed value -> a 400
    that names the field, before any build or write (as ``trees``). Returns
    ``"controls"`` when either was given (the sidecar's ``control_source``),
    else ``None``.
    """
    given = None
    for key, allowed, blank in (("sites", VALID_SITES, ""),
                                ("inhabitant", available_inhabitants(), " (or \"\" for the biome's mix)")):
        if key not in c:
            continue
        raw = c[key]
        if raw is None:
            c.pop(key)
            continue
        if zone_type not in LANDSCAPE_ZONE_TYPES:
            raise HTTPException(
                400, f"{key} only applies to zone_type wilderness or outdoor_dungeon")
        value = raw.strip().lower() if isinstance(raw, str) else None
        if value is None or (value not in allowed and not (blank and value == "")):
            raise HTTPException(400, f"{key} must be one of {', '.join(allowed)}{blank}")
        c[key] = value
        given = "controls"
    return given


def _require_stage_seed(c: dict[str, Any], key: str, top_seed: Optional[int],
                        check: Callable[[Any], Optional[int]]) -> None:
    """Validate a stage seed in the controls (``decor_seed``, ``rooms_seed``) in place,
    before any build or write. The request's top-level field of the same name (what
    "Reroll decor" / "Reroll rooms" send) fills one the controls don't
    give; ``null`` is unset (the zone's seed stands in); anything but a whole
    0..2^31-1 is a 400 naming ``key``."""
    if c.get(key) is None and top_seed is not None:
        c[key] = top_seed
    if key in c and c[key] is None:
        c.pop(key)
    if key in c:
        try:
            c[key] = check(c[key])
        except ValueError:
            raise HTTPException(400, f"{key} must be an integer between {SEED_MIN} and {SEED_MAX}")


def _require_decor(c: dict[str, Any], zone_type: Optional[str],
                   top_seed: Optional[int] = None) -> None:
    """Validate ``controls.decor`` / ``controls.decor_seed`` (room-decor
    Req 10.1, 10.2) in place, before any build or write.

    Absent, ``null`` or ``decor: ""`` -> the default (``DEFAULT_DECOR``, none; a
    chosen level's Props are salted by the zone's seed). The request's top-level
    ``decor_seed`` (what "Reroll decor" sends) fills a
    ``controls.decor_seed`` that isn't given. A value outside ``VALID_DECOR`` or a seed outside 0..2^31-1 is a 400
    naming the field; either on a zone type without rooms (wilderness) is a
    400, as ``sites`` is on a type without a landscape.
    """
    _require_stage_seed(c, "decor_seed", top_seed, decor_seed)
    if c.get("decor") is None:
        c.pop("decor", None)
    if "decor" in c:
        raw = c["decor"]
        value = raw.strip().lower() if isinstance(raw, str) else None
        if value is None or (value and value not in VALID_DECOR):
            raise HTTPException(400, f"decor must be one of {', '.join(VALID_DECOR)} "
                                     f"(or \"\" for the default, {DEFAULT_DECOR})")
        c["decor"] = value
    if zone_type not in DECOR_ZONE_TYPES:
        for key in ("decor", "decor_seed"):
            if c.get(key) not in (None, ""):
                raise HTTPException(400, f"{key} only applies to zone_type dungeon, city or outdoor_dungeon")


def _require_layout(c: dict[str, Any], zone_type: Optional[str]) -> None:
    """Validate ``controls.layout`` / ``controls.rule_set`` (graph-layout
    Req 7.1) in place, before any build or write.

    Absent or ``null`` -> the plan default (graph on a dungeon / outdoor
    dungeon since task 21, the theme's set; classic, ignored, elsewhere). A value
    that isn't one of ``VALID_LAYOUTS`` / ``available_rule_sets()`` is a 400
    naming the allowed values. Asking for a graph layout or a rule set on a
    zone type that doesn't take them (not dungeon or outdoor_dungeon) is a
    400, as ``edges`` / ``trees`` are on a type with no landscape; the default
    ``classic`` / ``""`` is accepted there, since it changes nothing.
    """
    for key in ("layout", "rule_set", "walls", "features", "overlay") + SCALE_CONTROLS:
        if key in c and c[key] is None:
            c.pop(key)
    layout = c.get("layout")
    if layout is not None:
        if not isinstance(layout, str) or layout.strip().lower() not in VALID_LAYOUTS:
            raise HTTPException(
                400, f"layout must be one of {', '.join(VALID_LAYOUTS)}")
        layout = c["layout"] = layout.strip().lower()
    rule_set = c.get("rule_set")
    if rule_set is not None:
        sets = available_rule_sets()
        if not isinstance(rule_set, str) or (rule_set.strip()
                                             and rule_set.strip() not in sets):
            raise HTTPException(
                400, f"rule_set must be one of {', '.join(sets)} "
                     "(or \"\" for the theme's set)")
        rule_set = c["rule_set"] = rule_set.strip()
    walls = c.get("walls")
    if walls is not None:
        styles = available_wall_styles()
        if not isinstance(walls, str) or (walls.strip().lower()
                                          and walls.strip().lower() not in styles):
            raise HTTPException(
                400, f"walls must be one of {', '.join(styles)} "
                     "(or \"\" for the theme's style)")
        walls = c["walls"] = walls.strip().lower()
    features = c.get("features")
    if features is not None:
        if not isinstance(features, str) or features.strip().lower() not in VALID_FEATURES:
            raise HTTPException(400, f"features must be one of {', '.join(VALID_FEATURES)}")
        features = c["features"] = features.strip().lower()
    # Hidden walls (step 329): none, few or many; a share only a dungeon's or city's layout reads.
    if "hidden_walls" in c and c["hidden_walls"] is None:
        c.pop("hidden_walls")
    hidden = c.get("hidden_walls")
    if hidden is not None:
        if not isinstance(hidden, str) or hidden.strip().lower() not in VALID_HIDDEN_WALLS:
            raise HTTPException(400, f"hidden_walls must be one of {', '.join(VALID_HIDDEN_WALLS)}")
        hidden = c["hidden_walls"] = hidden.strip().lower()
        if hidden != "none" and zone_type not in HIDDEN_WALL_ZONE_TYPES:
            raise HTTPException(400, "hidden_walls only applies to zone_type dungeon or city")
    leans = []
    for name in SCALE_CONTROLS:
        if name in c:
            try:
                c[name] = scale_control(name, c[name])
            except ValueError as exc:
                raise HTTPException(400, str(exc))
            if c[name] is not None:
                leans.append(name)
    overlay = c.get("overlay")
    if overlay is not None:
        overlays = available_overlays()
        if not isinstance(overlay, str) or (overlay.strip().lower() and overlay.strip().lower() not in overlays):
            raise HTTPException(400, f"overlay must be one of {', '.join(overlays)} (or \"\" for the rules alone)")
        overlay = c["overlay"] = overlay.strip().lower()
        if overlay:
            leans.append("overlay")
    if zone_type not in LAYOUT_ZONE_TYPES:
        if leans:
            raise HTTPException(400, f"{leans[0]} only applies to zone_type dungeon or outdoor_dungeon")
        if features and features != "normal":
            raise HTTPException(
                400, "features only applies to zone_type dungeon or outdoor_dungeon")
        if layout == "graph":
            raise HTTPException(
                400, "layout only applies to zone_type dungeon or outdoor_dungeon")
        if rule_set:
            raise HTTPException(
                400, "rule_set only applies to zone_type dungeon or outdoor_dungeon")
        if walls:
            raise HTTPException(
                400, "walls only applies to zone_type dungeon or outdoor_dungeon")


# The zone types a dungeon theme / race reaches: the room-graph types. A
# dungeon and a city go through the semantic layer in LayoutGenerator
# (generators/layout.py _SEMANTIC_ZONE_TYPES); an outdoor dungeon lays out its
# rooms as a dungeon (generators/outdoor_dungeon.py) and keeps both. A
# wilderness has no rooms, so neither means anything there.
CONTENT_ZONE_TYPES = ("dungeon", "city", "outdoor_dungeon")

# controls key -> its allowed values (ai/schema.py).
_CONTENT_CONTROLS = {
    "dungeon_theme": VALID_DUNGEON_THEMES,
    "dungeon_race": VALID_DUNGEON_RACES,
}


def _require_content(c: dict[str, Any], zone_type: Optional[str]) -> None:
    """Validate ``controls.dungeon_theme`` / ``controls.dungeon_race`` in place,
    before any build or write (graph-layout task 14).

    Absent, ``null`` or ``""`` -> none. Any other value must be one of the
    schema's list (case and surrounding space ignored), else a 400 naming the
    allowed values; ``ZonePlan.validate`` would otherwise drop it silently and
    build an unthemed zone. A theme or race on a zone type outside
    ``CONTENT_ZONE_TYPES`` is a 400, as ``layout: graph`` is on a type with no
    layout; ``""`` is accepted there, since it changes nothing.
    """
    for key, allowed in _CONTENT_CONTROLS.items():
        if key not in c:
            continue
        raw = c[key]
        if raw is None:
            c.pop(key)
            continue
        value = raw.strip().lower() if isinstance(raw, str) else None
        if value is None or (value and value not in allowed):
            raise HTTPException(
                400, f"{key} must be one of {', '.join(allowed)} "
                     "(or \"\" for none)")
        c[key] = value
        if value and zone_type not in CONTENT_ZONE_TYPES:
            raise HTTPException(
                400, f"{key} only applies to zone_type "
                     f"{', '.join(CONTENT_ZONE_TYPES[:-1])} or {CONTENT_ZONE_TYPES[-1]}")


class GenerateRequest(BaseModel):
    # An extra/unknown key (e.g. a legacy ``target_shortname``) is ignored like
    # any other non-field key rather than rejected (Req 8.1).
    model_config = ConfigDict(extra="ignore")

    # A zone is made from its controls (S-464). These two are read only to refuse a request
    # for a zone from a description, and to open a version that was saved from one.
    mode: Optional[str] = Field(default=None, description="controls (or left out)")
    prompt: Optional[str] = Field(default=None, description="Refused: send controls")

    # What drives the build, with the legacy flat fields below filling what it leaves out.
    controls: Optional[dict[str, Any]] = Field(
        default=None,
        description="Controls sub-object: zone_type, room_count, size (small/medium/"
                    "large/huge, \"\" or left out unset: medium rooms; on a wilderness or "
                    "outdoor_dungeon the area's extent too, drawn from stock's range when "
                    "unset), "
                    "verticality, winding (how far rough corridors stray, 0 straight to 2, "
                    "1 the stock tunnel; anything else falls back to 1), hall_length (how long the "
                    "halls between rooms run, 0.5 to 3, a multiple of today's 1; anything else "
                    "falls back to 1), locks, edges (wilderness Rim, e.g. "
                    "{\"N\": \"zoneline\"}), trees (wilderness density: "
                    "none/sparse/normal/dense), sites (none/sparse/normal/dense) "
                    "and inhabitant (human/orc/gnoll/centaur, \"\" for the "
                    "biome's mix; wilderness and outdoor_dungeon only), layout (classic/graph) and "
                    "rule_set (a base set, \"\" for the theme's) and walls (a wall style, "
                    "\"\" for the theme's) and features (none, sparse, normal, dense), and finish, "
                    "structure and clutter (0-10, or \"\" for the rules alone) and overlay; dungeon and "
                    "outdoor_dungeon only), dungeon_theme and dungeon_race "
                    "(\"\" for none; dungeon, city and outdoor_dungeon "
                    f"only), decor (none/sparse/normal/dense, \"\" for {DEFAULT_DECOR}) and "
                    "decor_seed (dungeon, city and outdoor_dungeon only), decor_layers "
                    "(decor layers on top of the dungeon theme's, from /api/controls), rooms_seed "
                    "(the rooms and Sites; every zone type), districts (true for contrasting "
                    "areas), district_plan (up to 3 Purposes, each a name or "
                    "{\"purpose\": name, \"race\": race}: a race sizes that District, left out "
                    "for the zone's; an unknown one a district_race_unknown warning) and "
                    "district_relationship (sequential, factional, abandoned_vs_active or "
                    "intrusion) (dungeon only; on another zone type a districts_ignored "
                    "warning), …",
    )
    # ``seed`` is StrictInt so a float/bool/string is a validation error (-> 400
    # via the RequestValidationError handler), never a silent coercion.
    seed: Optional[StrictInt] = Field(
        default=None, description="Pin a seed (omit for random)")
    # Rerolls the Props alone (room-decor Req 10.2): "Reroll
    # decor" resends the last request with ``seed`` pinned and a fresh one.
    decor_seed: Optional[StrictInt] = Field(
        default=None, description="Decor seed: reroll the Props alone (omit for the zone's seed)")
    # Rerolls the rooms and Sites on the same World (world-sockets Req 4.1):
    # "Reroll rooms" resends the last request with ``seed`` pinned
    # and a fresh one. The World is re-derived from ``seed``; nothing is read back.
    rooms_seed: Optional[StrictInt] = Field(
        default=None, description="Rooms seed: reroll the rooms and Sites on the same World "
                                  "(omit for the zone's seed)")

    # How the build's surfaces are textured (S-223-Req-1): "" or left out the
    # default rules, ``recipe`` the recipe painters, ``library`` the texture library. Saved
    # with the request, so a rebuild or an edit keeps its parent's choice. The server's
    # ``EQ_S3D_TEXTURE_PROVIDER``, when set, wins over it.
    textures: Optional[StrictStr] = Field(
        default=None, description="Textures: \"\" (default), recipe or library")

    # The committed art pack the build is asked for by name (S-483-Req-3): "" or left out
    # the default one (S-501), else one of ``builder.offered_packs()`` (``/api/controls`` lists them). Saved with
    # the request when one is asked, so a rebuild or an edit keeps its parent's.
    pack: Optional[StrictStr] = Field(
        default=None, description="Art pack: \"\" (the default) or a name /api/controls lists under pack")

    # Keep this build for its look link (step 342, S-342-Req-3; scripts/warm_looks.py): a
    # later generate with the same inputs and the same pinned seed is answered from it.
    warm: Optional[StrictBool] = Field(
        default=None, description="Keep this pinned-seed build so the same request opens it")

    # Legacy flat fields, kept for back-compat with old clients. ``zone_type`` is preferred over the legacy ``theme``;
    # both are mapped forward (Req 11.1, 11.2). ``rooms`` is StrictInt so a
    # non-integer is a 400, not a clamp.
    zone_type: Optional[str] = Field(
        default=None, description="Legacy flat zone type")
    theme: Optional[str] = Field(
        default=None, description="Legacy alias for zone_type (deprecated)")
    rooms: Optional[StrictInt] = Field(
        default=None, description="Legacy flat room count")
    elevation: Optional[bool] = Field(
        default=None, description="Legacy flat multi-level flag")


class ArtifactRef(BaseModel):
    """One file of an accepted build, as the Artifacts_Panel lists it."""
    kind: str                        # "map_svg" | "eqmap" | "eqg" | "glb" | "sidecar"
    filename: str                    # relative to the build dir ("maps/<name>_1.txt")
    url: str                         # the build-file route that serves it
    layer: Optional[int] = None      # eqmap only: 0 = main band, 1..3


class GenerateResponse(BaseModel):
    id: str                          # the Build_Name (directory + file stem)
    version: int = 1                 # the per-build version (output/<id>/v<version>/)
    zone_type: str
    rooms: int
    seed: int
    vertices: int
    polygons: int
    materials: int
    glb_url: str
    zone_url: str
    map_url: str
    eqg_url: str = ""
    # Every file the build actually wrote, with its URL (M2 Req 9.5).
    artifacts: list[ArtifactRef] = Field(default_factory=list)
    plan: Optional[dict] = None      # the ZonePlan the build was planned from
    gates: int = 0                   # number of lock-and-key gates (keyed dungeon)
    # Traversability gate provenance (see generators/pipeline.py).
    validated: bool = False          # did the traversability gate run AND pass?
    attempts: int = 1                # builds it took (fresh-seed retries on failure)
    # Non-fatal advisories for the UI: e.g. a ``backend_fallback`` note from the builder, or
    # ``zone_type_substituted:<planned>->dungeon`` on a version saved from a description
    # that asked for a disabled zone type (Req 3.3).
    warnings: list[str] = Field(default_factory=list)
    # Whether the build cleared the Format_Checker (a passing stub until the
    # wave-6 rof2check lands).
    format_passed: bool = False
    # Short commit of the code this server process loaded (BUILD_INFO), so a
    # result/screenshot can be traced to the exact code that produced it.
    build_commit: str = UNKNOWN
    # The Quality_Block (zone-generator-quality Req 4, umbrella 25.1-25.3): the build's
    # sidecar ``quality`` entry, ``{degraded, reason, score, metrics, out_of_band}``; a
    # degraded build's reason is also in ``warnings``.
    quality: Optional[dict[str, Any]] = None
    # The build's Textures choice (S-229-Req-1): "" (Default), recipe or library, as its
    # request saved it, so a rebuild names its parent's. ``EQ_S3D_TEXTURE_PROVIDER`` still wins.
    textures: str = ""
    # The Texture_Mode that drew it when ``EQ_S3D_TEXTURE_PROVIDER`` won over the choice
    # (S-238-Req-1): placeholder, procedural or library; "" when the choice drew it.
    texture_override: str = ""
    # The art pack the build was asked for (S-483-Req-3), as its request saved it. The answer
    # carries it only when one was asked: an unasked build's answer has no ``pack`` key, so
    # it is the answer it always was.
    pack: str = Field(default="", exclude_if=lambda v: not v)


#: The reasons a Quality_Degraded build is marked with (umbrella 25.2).
QUALITY_REASONS = (REASON_DEGRADED, REASON_PINNED, REASON_EDIT)


def _quality_warnings(warnings: list[str], quality: Optional[dict]) -> list[str]:
    """``warnings`` with the quality reason as the Quality_Block says: a degraded build's
    reason in it once, a passing build's none (umbrella 25.2, 25.3)."""
    out = [w for w in warnings if w not in QUALITY_REASONS]
    if quality is not None and quality.get("degraded") and quality.get("reason"):
        out.append(quality["reason"])
    return out


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

def _zone_type_listing() -> dict:
    """Body shared by ``/api/zone_types`` and the legacy ``/api/themes`` alias.

    ``zone_types`` is the richer availability listing from
    ``generators/zone_types.py`` (one ``{name, enabled, reason}`` object per
    Defined zone type, in canonical order), not a bare name list — so the
    Web_App can render disabled options with their reason (Req 3.1, 3.2). Both
    endpoints return this exact body, so the legacy ``/api/themes`` alias stays
    byte-for-byte equal to ``/api/zone_types`` (Req 11.4).
    """
    return {
        "zone_types": zone_type_listing(),
        "default": DEFAULT_ZONE_TYPE,
        "reference_zones": {k: v for k, v in REFERENCE_ZONES.items()},
    }


def _enabled_zone_type_names() -> str:
    """Comma-separated enabled zone types in canonical order (for 400 detail)."""
    return ", ".join(
        zt["name"] for zt in zone_type_listing() if zt["enabled"]
    )


@app.get("/api/zone_types")
def list_zone_types():
    """Available zone types and the reference zones each profile was built from."""
    return _zone_type_listing()


@app.get("/api/themes")
def list_themes():
    """Legacy alias of ``/api/zone_types`` (same body)."""
    return _zone_type_listing()


@app.get("/api/controls")
def list_controls():
    """The values the page's control lists offer, from the code that checks
    them, so the page hard-codes none (room-decor Req 10.1). ``decor``:
    ``values`` in order, the ``default`` and the ``zone_types`` it applies to.
    ``decor_layers``: each decor layer in ``rules/decor/layers/`` with its
    description, read from the folder on every call, so a dropped-in file shows
    up without a restart (decor-rules Req 2.3).

    ``rule_set``, ``dungeon_theme``, ``dungeon_race`` and ``elemental_tint`` (step 41,
    P-1-4 and P-1-18): the same shape, each ``default`` ``""`` (the theme's rule set, no
    theme, no race, the theme's element). The rule sets are read from ``rules/topology/``
    on every call, so a new rule-set file shows in the page's list with no page edit.

    ``words`` (step 48, P-1-23): every name those four lists, the District relationships and
    the room types hold, in plain words (``generators.mapview.plain_words``, the one rule the map's
    District names use too), so the page shows each name the way the map prints it.

    ``topology_zone_types`` (step 98, P-1-37): the zone types whose layout reads the plan's
    topology (``generators.edits.TOPOLOGY_ZONE_TYPES``), where the page's plan readout shows
    a Topology row. No control sets it: an edit does.

    ``hidden_walls`` (step 329): the Hidden walls control's levels, default and zone types.

    ``edit_ops`` (S-464): the edits a version takes and what each asks for
    (``ai.edits.listing``), where the page's Edit list comes from."""
    from ai import schema
    from ai.edits import listing
    from generators.decor.rules import layer_names
    from generators.edits import TOPOLOGY_ZONE_TYPES
    from generators.mapview import plain_words
    from generators.semantics import ROOM_TYPES
    rule_sets = available_rule_sets()
    named = (rule_sets + list(schema.VALID_DUNGEON_THEMES) + list(schema.VALID_DUNGEON_RACES)
             + list(schema.VALID_ELEMENTAL_TINTS) + list(schema.VALID_DISTRICT_RELATIONSHIPS)
             + sorted(ROOM_TYPES))
    return {
        "decor": {"values": list(VALID_DECOR), "default": DEFAULT_DECOR,
                  "zone_types": list(DECOR_ZONE_TYPES)},
        "rule_set": {"values": rule_sets, "default": "",
                     "zone_types": ["dungeon", "outdoor_dungeon"]},
        "dungeon_theme": {"values": list(schema.VALID_DUNGEON_THEMES), "default": "",
                          "zone_types": list(CONTENT_ZONE_TYPES)},
        "dungeon_race": {"values": list(schema.VALID_DUNGEON_RACES), "default": "",
                         "zone_types": list(CONTENT_ZONE_TYPES)},
        "elemental_tint": {"values": list(schema.VALID_ELEMENTAL_TINTS), "default": "",
                           "zone_types": list(schema.VALID_ZONE_TYPES)},
        "decor_layers": [{"name": name, "description": desc}
                         for name, desc in layer_names(schema.RULES_DECOR_DIR).items()],
        "words": {name: plain_words(name) for name in named},
        "topology_zone_types": list(TOPOLOGY_ZONE_TYPES),
        "hidden_walls": {"values": list(VALID_HIDDEN_WALLS), "default": "none",
                         "zone_types": list(HIDDEN_WALL_ZONE_TYPES)},
        "edit_ops": listing(),
        # S-483-Req-3: the committed art packs a build can be asked for, read from packs/
        # on every call, and the one a build draws with no ``pack`` (S-501).
        "pack": {"values": offered_packs(), "default": DEFAULT_PACK.name},
    }


@app.get("/api/pack_baseline")
def pack_baseline(pack: str = "", theme: Optional[str] = None):
    """How far an art pack has got (S-483-Req-6, ``generators.pack_baseline``). With ``pack``
    alone: the ``themes`` (the theme files' names, in order), the ``rooms`` of each theme's
    pinned zone and the ``pack``. With ``theme`` too, that theme's row: its zone's
    ``controls`` and ``seed`` (what a link to it carries) and its surface materials by who
    draws them, ``painted`` (the pack) and ``not_painted`` (the generator). A row is counted
    from the zone's spec, made with the pack asked; nothing is built. A pack that is not
    offered (``/api/controls`` lists them) or a theme that is not one is a 400."""
    from generators import pack_baseline as baseline
    if pack not in offered_packs():
        raise HTTPException(
            400, f"pack must be one of {', '.join(repr(p) for p in offered_packs())}, "
                 f"not {pack!r}")
    names = baseline.themes()
    if theme is None:
        return {"pack": pack, "rooms": baseline.pinned()["rooms"], "themes": names}
    if theme not in names:
        raise HTTPException(400, f"theme must be one of {', '.join(names)}, not {theme!r}")
    return baseline.row(theme, pack)


def _refuse_description(req: GenerateRequest) -> None:
    """A 400 for a request that asks for a zone in words, before any build or write
    (S-464-Req-4): nothing plans from text."""
    if req.mode == "prompt" or (req.prompt or "").strip():
        raise HTTPException(400, "zones are made from controls, not from a description: "
                                 "send controls (GET /api/controls lists them)")
    if req.mode not in (None, "controls"):
        raise HTTPException(400, "mode must be controls (or left out)")


def _read_saved_request(parent_dir: Path, zone: str) -> Optional[dict]:
    """A version's saved request, or None. One saved from a description gets a ``landscape``:
    the trees, swapped biome and Sites' source its words chose, which its plan doesn't hold,
    off its saved spec, so a version that plans it again keeps them (S-464-Req-3)."""
    saved = _read_json(parent_dir / f"{zone}.request.json")
    if saved is None or saved.get("mode") != "prompt" or "landscape" in saved:
        return saved
    spec = _read_json(parent_dir / f"{zone}.spec.json") or {}
    wild = spec.get("wilderness") if isinstance(spec.get("wilderness"), dict) else {}
    kept = {k: wild[k] for k in ("trees", "trees_source", "biome_substitution") if k in wild}
    if spec.get("sites_source"):
        kept["sites_source"] = spec["sites_source"]
    return {**saved, "landscape": kept} if kept else saved


@app.post("/api/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    # The zone id is both the per-build directory and the Build_Name on the
    # Server (design "Server"). Drawn from the shared ``new_zone_id`` helper
    # (``gen_<ts>_<hex6>``, lowercase) so the CLI and Server share one id shape
    # and one home for it (task 19.3 / 19.4).
    return _generate(req, new_zone_id(), 1)


def _saved_request(req: GenerateRequest) -> dict:
    """The request as ``<name>.request.json`` keeps it (partial-rebuild Req 1.4), before the
    pipeline adds the seeds it built with: the body's fields, with ``controls`` as sent but
    for its stage seeds (the pipeline writes the resolved ones at the top level, where a
    resend applies them the same way)."""
    body = req.model_dump(exclude_none=True, exclude={"warm"})
    if not body.get("pack"):
        body.pop("pack", None)      # no pack asked: the request is saved as it always was
    body.setdefault("mode", "controls")
    if "controls" in body:
        body["controls"] = {k: v for k, v in body["controls"].items()
                            if k not in ("decor_seed", "rooms_seed")}
    return body


#: The page's Textures values (S-223-Req-1) -> the Texture_Mode the build draws with
#: (``generators.textures.factory.texture_mode``; "" the default rules).
TEXTURE_CHOICES = {"": "", "recipe": "procedural", "library": "library"}


def texture_override() -> str:
    """The Texture_Mode ``EQ_S3D_TEXTURE_PROVIDER`` draws a build with over its Textures
    choice (S-238-Req-1), ``""`` when it is unset or names no mode (the choice draws)."""
    mode = (env_value("EQ_S3D_TEXTURE_PROVIDER") or "").strip().lower()
    return mode if mode in TEXTURE_MODES else ""


def _build_versions(factory, pipeline: dict, partial: Optional[tuple], edited: Optional[tuple]):
    """The build ``_generate`` runs: from the parent's saved stages (``partial``), from an
    edited spec (``edited``), or planned and gated (``factory``)."""
    if partial is not None:
        from generators.rebuild import rebuild_decor
        parent_dir, changes = partial
        return rebuild_decor(parent_dir, changes, generate=generate_validated, **pipeline)
    if edited is not None:
        from generators.rebuild import build_spec
        parent_dir, spec_doc, use_stages = edited
        return build_spec(parent_dir, spec_doc, stages=use_stages, generate=generate_validated,
                          **pipeline)
    return generate_validated(factory, **pipeline)


# ---------------------------------------------------------------------------
# Warmed look links (step 342, S-342-Req-3)
# ---------------------------------------------------------------------------
#
# scripts/warm_looks.py sends each waiting look link's generate ahead with ``warm``: the
# build is kept under a key of what decides it, and a later generate with the same key
# (the user opening the link) is answered from that build at once. The key is the resolved
# plan (so a body that spells a default out and one that leaves it out meet), the pinned
# seed and stage seeds, the Textures choice and override, the running source's
# fingerprint (code changed since: no answer, it builds again) and the rule and style files'
# fingerprint as they are now (a rule saved or edited since: it builds again). Only a new zone with a
# pinned seed takes part; an unpinned seed is fresh every time, as it must be.


def _warm_dir() -> Path:
    """Where the warmed builds' answers are kept: beside ``output/web``."""
    return OUTPUT_DIR.parent / "warm"


def _own_pack(req: GenerateRequest) -> bool:
    """Whether the request's asked pack makes it a build of its own (S-483). Asking for the
    default pack doesn't (S-501), except beside ``textures: library``, which leaves the
    default pack out unless it is asked for."""
    return bool(req.pack) and (req.pack != DEFAULT_PACK.name or req.textures == "library")


def warm_key(*, plan: Optional[dict], landscape: dict, req: GenerateRequest,
             override: str) -> str:
    """The warm key of one generate (see above): a sha1 of its deciding inputs."""
    resolved = {k: v for k, v in (plan or {}).items() if k != "name"}
    if resolved.get("decor") == "":
        resolved["decor"] = DEFAULT_DECOR   # "" builds as the default (pipeline); the page sends it
    doc = {
        "fp": BUILD_INFO["source_fingerprint"], "data": _data_fingerprint(),
        "plan": resolved,
        "landscape": landscape, "seed": req.seed, "decor_seed": req.decor_seed,
        "rooms_seed": req.rooms_seed, "textures": TEXTURE_CHOICES.get(req.textures or "", ""),
        "override": override,
        **({"pack": req.pack} if _own_pack(req) else {}),
    }
    return hashlib.sha1(json.dumps(doc, sort_keys=True, default=str).encode()).hexdigest()


def warm_answer(key: str) -> Optional["GenerateResponse"]:
    """The kept answer for ``key`` while its build is still on disk, else None (a stale
    entry, its build deleted, is dropped)."""
    entry = _warm_dir() / f"{key}.json"
    if not entry.is_file():
        return None
    try:
        answer = GenerateResponse.model_validate_json(entry.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    glb = OUTPUT_DIR / answer.id / f"v{answer.version}" / f"{answer.id}.glb"
    if not glb.is_file():
        entry.unlink(missing_ok=True)
        return None
    return answer


def _warm_keep(key: str, answer: "GenerateResponse") -> None:
    d = _warm_dir()
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{key}.json").write_text(answer.model_dump_json(), encoding="utf-8")


#: What a player reads of each check a refused build failed (S-489-Req-8), in gate order: what is
#: wrong with one level, then the same fault named as the commonest of many levels. ``plan`` is a
#: level that couldn't be laid out; ``file`` stands for every check not named here (the Format_Checker's).
REFUSAL_FAULTS = {
    "traversability": ("its level has a room that you can't walk to",
                       "a room that you can't walk to"),
    "corridor_continuity": ("its level has a broken hallway", "a broken hallway"),
    "closed": ("its level has a gap in a wall, floor or roof that you could see out through",
               "a gap in a wall, floor or roof that you could see out through"),
    "plan": ("its level has rooms that don't fit together", "rooms that don't fit together"),
    "file": ("its level makes a file that the game can't read", "a file that the game can't read"),
}


def _commonest_fault(failures) -> str:
    """The ``REFUSAL_FAULTS`` key most attempts failed with, each attempt counting a fault once.
    A tie goes to gate order."""
    counts = Counter(
        fault for failure in failures
        for fault in {check if check in REFUSAL_FAULTS else "file" for check in failure.checks})
    return max(REFUSAL_FAULTS, key=lambda fault: counts[fault]) if counts else "file"


def _rebuild_refusal_words(changed: list[str], fault: str) -> str:
    """A refused rebuild's words: what stays as it was, and the button that draws another seed
    for the thing that was rebuilt (``changed``: the version's changed seeds)."""
    if "rooms_seed" in changed:
        kept, again = "The rooms weren't changed", "Press reroll rooms to try again."
    elif "decor_seed" in changed:
        kept, again = "The decor wasn't changed", "Press reroll decor to try again."
    else:
        kept, again = "The room wasn't changed", "Press reroll to try another one."
    return f"{kept}: the new level would have {REFUSAL_FAULTS[fault][1]}. {again}"


def _refusal_words(failed: GenerationFailed, seed: Optional[int],
                   changed: Optional[list[str]]) -> str:
    """The sentences the page shows for a refused build. ``seed``: the request's pinned seed,
    None when it drew its own. ``changed``: what a rebuild changed, None for a Generate."""
    fault = _commonest_fault(failed.failures)
    if changed is not None:
        return _rebuild_refusal_words(changed, fault)
    if failed.pinned:
        return (f"Seed {seed} can't be used here: {REFUSAL_FAULTS[fault][0]}. Empty the Seed box "
                "to get another one, or type a different number. Then press Generate.")
    tried = ("We tried 1 level and it didn't work" if failed.attempts == 1 else
             f"We tried {failed.attempts} levels and none of them worked")
    return (f"{tried}. The problem we saw most was {REFUSAL_FAULTS[fault][1]}. "
            "Press Generate to try again.")


def _generate(req: GenerateRequest, zone_id: str, version: int, *,
              saved: Optional[dict] = None,
              version_meta: Optional[dict] = None,
              partial: Optional[tuple] = None,
              edited: Optional[tuple] = None,
              raise_failed: bool = False,
              quality_reason: Optional[str] = None) -> GenerateResponse:
    """Generate (``version`` 1 of a new ``zone_id``) or a rebuild (the next version of an
    existing zone; ``saved`` is the request it is built from, its parent's ``request.json``
    with the change applied). A version saved from a description (S-464) has no controls to
    plan from: its saved plan is what it is built from again. ``partial`` is a partial
    rebuild's ``(parent_dir, changes)``: the request is handled as here (its warnings, plan
    and saved request), and the zone is built from the parent's saved stages
    (``generators.rebuild.rebuild_decor``) instead of planned again. ``edited`` is an edit's
    ``(parent_dir, spec_doc, stages)``: the zone is built from that spec dict
    (``generators.rebuild.build_spec``), from the parent's saved stages when ``stages``.
    ``raise_failed``: a ``GenerationFailed`` goes to the caller (an edit tries its next
    candidate) instead of becoming a 503. ``quality_reason``: the reason a failing build is
    marked with when it isn't the pipeline's own (a ``regenerate`` edit's, a decor rebuild's
    full fallback); it measures without redrawing (zone-generator-quality A4)."""
    # --- Every 400 here happens BEFORE any build/write.
    if saved is None:
        _refuse_description(req)
    described = saved is not None and req.mode == "prompt"

    # A pinned seed must be in the 32-bit non-negative Pinned_Seed domain. (Its
    # integer *kind* is already guaranteed by StrictInt via the 400 handler.)
    if req.seed is not None and not (SEED_MIN <= req.seed <= SEED_MAX):
        raise HTTPException(
            400, f"seed must be between {SEED_MIN} and {SEED_MAX}")
    if req.decor_seed is not None and not (SEED_MIN <= req.decor_seed <= SEED_MAX):
        raise HTTPException(
            400, f"decor_seed must be between {SEED_MIN} and {SEED_MAX}")
    if req.rooms_seed is not None and not (SEED_MIN <= req.rooms_seed <= SEED_MAX):
        raise HTTPException(
            400, f"rooms_seed must be between {SEED_MIN} and {SEED_MAX}")

    if req.textures is not None and req.textures not in TEXTURE_CHOICES:
        raise HTTPException(
            400, f"textures must be one of {', '.join(repr(t) for t in TEXTURE_CHOICES)}")
    if req.pack and req.pack not in offered_packs():
        raise HTTPException(
            400, f"pack must be '' or one of {', '.join(repr(p) for p in offered_packs())}, "
                 f"not {req.pack!r}")

    plan_dict = None
    warnings: list[str] = []
    planned_zone_type: Optional[str] = None
    landscape: dict = {}       # what the plan doesn't hold: the Rim, trees and Sites (the warm key's)

    if described:
        # The plan as it was built (named, substituted, canonical); its words are never read.
        if not isinstance(saved.get("plan"), dict):
            raise HTTPException(400, f"{zone_id}'s saved request has no plan to build from")
        plan = ZonePlan.from_dict(saved["plan"])
        plan.name = zone_id
        planned_zone_type = saved.get("planned_zone_type")
        if planned_zone_type is not None:
            warnings.append(f"zone_type_substituted:{planned_zone_type}->{plan.zone_type}")
        landscape = dict(saved.get("landscape") or {})
        # The plan before this request's stage seeds: what the next rebuild starts from, so a
        # seed it names replaces this one's.
        saved_plan = plan.to_dict()
        if req.decor_seed is not None:
            plan.decor_seed = req.decor_seed
        if req.rooms_seed is not None:
            plan.rooms_seed = req.rooms_seed
        plan_dict = plan.to_dict()

        def factory(s: int, rooms_seed: Optional[int] = None):
            notes: list[str] = []
            spec = plan_to_spec(_rooms(plan, rooms_seed), seed=s, trees=landscape.get("trees"),
                                trees_source=landscape.get("trees_source", "prompt"),
                                sites_source=landscape.get("sites_source"), warnings=notes)
            if spec.wilderness is not None and "biome_substitution" in landscape:
                spec.wilderness["biome_substitution"] = landscape["biome_substitution"]
            return with_district_notes(spec, notes)
    else:
        # Control-driven: the ``controls`` sub-object drives it, with the legacy
        # flat fields filling any key it doesn't name. The raw zone type is
        # checked against the Enabled set FIRST — before ``from_controls``
        # normalisation — so an undefined name like ``cave`` (canonicalises to
        # None) and the DISABLED ``wilderness`` are refused HTTP 400 BEFORE any
        # build or write, listing the enabled set (Req 3.3, matches 15.5).
        c: dict[str, Any] = dict(req.controls or {})
        # Legacy flat fields fill missing keys only (a controls key wins).
        if "zone_type" not in c and "theme" not in c:
            if req.zone_type is not None:
                c["zone_type"] = req.zone_type
            elif req.theme is not None:
                c["theme"] = req.theme
        if "room_count" not in c and "rooms" not in c and req.rooms is not None:
            c["rooms"] = req.rooms
        if "elevation" not in c and req.elevation is not None:
            c["elevation"] = req.elevation

        # Integer-kind guard for the controls numeric fields (float/bool/string/
        # list/null -> 400 naming the field, before any build).
        _require_int(c, "room_count")
        _require_int(c, "rooms")
        _require_int(c, "locks")

        # Raw zone type -> Enabled-set check BEFORE normalisation (15.5 behaviour).
        raw_zone_type = c.get("zone_type", c.get("theme"))
        if raw_zone_type is None:
            raw_zone_type = DEFAULT_ZONE_TYPE
        if not is_enabled(raw_zone_type):
            raise HTTPException(
                400,
                f"zone_type {raw_zone_type!r} is not available; enabled: "
                f"{_enabled_zone_type_names()}",
            )

        # The wilderness Rim rides in the controls but isn't a plan field, so
        # it is taken out (and validated) before from_controls sees the dict.
        edges = _require_edges(c, canonical_zone_type(raw_zone_type))
        trees = _require_trees(c, canonical_zone_type(raw_zone_type))
        sites_source = _require_sites(c, canonical_zone_type(raw_zone_type))
        landscape = {"edges": edges, "trees": trees, "sites": sites_source}
        _require_layout(c, canonical_zone_type(raw_zone_type))
        _require_content(c, canonical_zone_type(raw_zone_type))
        _require_decor(c, canonical_zone_type(raw_zone_type), req.decor_seed)
        _require_stage_seed(c, "rooms_seed", req.rooms_seed, rooms_seed)

        # Proven equal to the legacy LayoutGenerator path by the 17.4 golden test.
        # ``validate()`` raises ValueError on a value it refuses (an unknown
        # layout or rule set): a bad request, not a server fault.
        try:
            plan = ZonePlan.from_controls(c, warnings)
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        plan.name = zone_id
        plan_dict = plan.to_dict()
        saved_plan = plan_dict

        def factory(s: int, rooms_seed: Optional[int] = None):
            # ``rooms_seed`` is the pipeline's rooms reroll on a gate failure (task 19). A
            # fresh notes list per spec: a retry's District notes are its own.
            notes: list[str] = []
            spec = plan_to_spec(_rooms(plan, rooms_seed), seed=s, edges=edges, trees=trees,
                                trees_source="controls", sites_source=sites_source,
                                warnings=notes)
            return with_decor_layers(with_district_notes(spec, notes), plan.decor_layers)

    # A version an edit made keeps the edit's purposes, locks and resizes in its request
    # (``edits``, ``_edited_request``): a build that plans it again (a ``rooms_seed``
    # rebuild) replays them on the new rooms (S-50-Req-1); a build from a saved spec has them.
    kept_edits = list((saved or {}).get("edits") or ())
    if kept_edits and partial is None and edited is None:
        from generators.rebuild import replay
        planned = factory

        def factory(s: int, rooms_seed: Optional[int] = None):
            return replay(planned(s, rooms_seed=rooms_seed), kept_edits)

    # Build + traversability gate. On gated themes a failing dungeon seed is
    # never returned: the pipeline retries on fresh seeds (bounded by attempts +
    # timeout) and returns the first passing zone, or raises GenerationFailed.
    # S-238-Req-1: the env override that draws this build, read once, saved with its request.
    override = texture_override()
    request = {**_saved_request(req), "plan": saved_plan,
               **({"landscape": landscape} if described and landscape else {}),
               **({"texture_override": override} if override else {}),
               **({"planned_zone_type": planned_zone_type} if planned_zone_type else {}),
               **({"edits": kept_edits} if kept_edits else {})}
    # A warmed look link (step 342): the same new pinned-seed build kept earlier answers now.
    key = None
    if (req.seed is not None and version == 1 and saved is None and partial is None
            and edited is None and not kept_edits):
        key = warm_key(plan=plan_dict, landscape=landscape, req=req, override=override)
        kept = warm_answer(key)
        if kept is not None:
            return kept
    pipeline = dict(
        zone_type=plan.zone_type,
        zone_id=zone_id,
        seed=req.seed,
        output_dir=OUTPUT_DIR,
        version=version,
        write_glb=True,
        failure_log=FAILURE_LOG,
        warnings=warnings,
        planned_zone_type=planned_zone_type,
        mode=request["mode"],
        request=request,
        version_meta=version_meta,
    )
    if quality_reason is not None:
        pipeline["quality_reason"] = quality_reason
    try:
        with texture_mode(TEXTURE_CHOICES.get(req.textures or "")), asked_pack(req.pack):
            vb = _build_versions(factory, pipeline, partial, edited)
    except StrandedAreaError as e:
        # The area itself can't be laid (Property 5: playable ground cut off from
        # Spawn): the plan can't build, a 422 naming why, not a server fault.
        raise HTTPException(422, detail=f"Couldn't lay out this area: {e}")
    except GenerationFailed as e:
        if raise_failed:
            raise
        # Exhaustion / pinned-seed failure -> clean error, never a broken GLB. The answer is in
        # a player's words; the attempts' detail is already logged by the pipeline.
        changed = None if saved is None else (version_meta or {}).get("changed", [])
        raise HTTPException(503, detail=_refusal_words(e, req.seed, changed))

    result = vb.result
    if result.glb_path is None:
        raise HTTPException(500, "GLB export failed (is trimesh installed?)")

    # Accepted builds now live in a per-build directory
    # (output/web/<zone_id>/v1/<zone_id>.*, task 15.4), so the response URLs
    # point at the per-build route. The pipeline may have appended its own
    # advisories (e.g. a builder backend_fallback) to ``vb.warnings``; return
    # that merged list.
    base = f"/api/zones/{zone_id}/v{version}"
    quality = quality_summary(vb.quality) if vb.quality is not None else None
    answer = GenerateResponse(
        id=zone_id,
        version=version,
        zone_type=plan.zone_type,
        rooms=plan.room_count,
        seed=vb.seed,
        vertices=result.vertex_count,
        polygons=result.polygon_count,
        materials=result.material_count,
        glb_url=f"{base}/{zone_id}.glb",
        zone_url=f"{base}/{zone_id}.zone.json",
        map_url=f"{base}/{zone_id}.map.svg",
        eqg_url=f"{base}/{zone_id}.eqg",
        artifacts=_build_artifacts(vb.build_dir, zone_id, version),
        plan=plan_dict,
        gates=len(vb.spec.gates),
        validated=vb.validated,
        attempts=vb.attempts,
        warnings=_quality_warnings(list(vb.warnings), quality),
        format_passed=bool(vb.format.passed) if vb.format is not None else False,
        build_commit=BUILD_INFO["short"],
        quality=quality,
        textures=req.textures or "",
        texture_override=override,
        pack=req.pack or "",
    )
    if key is not None and req.warm:
        _warm_keep(key, answer)
    return answer


# ---------------------------------------------------------------------------
# Versions of one zone (partial-rebuild Req 1, 2)
# ---------------------------------------------------------------------------

#: The stage seeds a rebuild can change, in the order ``changed`` lists them.
REBUILD_SEEDS = ("decor_seed", "rooms_seed")

VERSION_RE = re.compile(r"v([1-9][0-9]{0,5})")


class RebuildRequest(BaseModel):
    """The next version of a zone from one of its versions, changing what it names (at
    least one). ``version`` is ``2`` or ``"v2"``."""
    model_config = ConfigDict(extra="ignore")

    zone: StrictStr
    version: StrictInt | StrictStr
    decor_seed: Optional[StrictInt] = None
    rooms_seed: Optional[StrictInt] = None
    room_decor: Optional["RoomDecorChange"] = None


class RoomDecorChange(BaseModel):
    """One room keeping a decor seed of its own (the room view's Use in zone)."""
    model_config = ConfigDict(extra="forbid")

    room: StrictStr
    decor_seed: StrictInt


RebuildRequest.model_rebuild()


class VersionInfo(BaseModel):
    """A version's ``version`` block: its number, the version it was rebuilt from, the
    inputs that differ from that one, and how (``"full"``: planned again from the
    request; ``"partial"``: from the parent's saved stages)."""
    n: int
    parent: Optional[int] = None
    changed: list[str] = Field(default_factory=list)
    how: Optional[str] = None


class RebuildResponse(GenerateResponse):
    version_info: VersionInfo


#: Version numbers taken by a rebuild still running, per zone (under ``_VERSIONS_LOCK``).
_VERSIONS_LOCK = threading.Lock()
_VERSIONS_TAKEN: dict[str, set[int]] = {}
#: Zones an edit is working on (under ``_VERSIONS_LOCK``): no other edit or rebuild of the zone
#: starts until it finishes (zone-generator-edits decision 5, the 429).
_EDITING: set[str] = set()


def _version_dirs(zone_dir: Path) -> dict[int, Path]:
    """A zone folder's version folders by number (``v<n>``; anything else is ignored)."""
    out: dict[int, Path] = {}
    if zone_dir.is_dir():
        for d in zone_dir.iterdir():
            m = VERSION_RE.fullmatch(d.name)
            if m and d.is_dir():
                out[int(m.group(1))] = d
    return out


def _take_version(zone: str, zone_dir: Path, *, edit: bool = False) -> int:
    """The zone's next version number, held for the caller until ``_release_version``: one
    past every version on disk and every number another rebuild of the zone holds, taken
    under one lock, so two rebuilds at once never share a number (or a scratch folder). A
    rebuild (not ``edit``) of a zone an edit is working on is a 429."""
    with _VERSIONS_LOCK:
        if zone in _EDITING and not edit:
            raise HTTPException(429, f"zone {zone} has an edit building; try again when it finishes")
        taken = _VERSIONS_TAKEN.setdefault(zone, set())
        n = max(set(_version_dirs(zone_dir)) | taken, default=0) + 1
        taken.add(n)
        return n


def _release_version(zone: str, n: int) -> None:
    with _VERSIONS_LOCK:
        taken = _VERSIONS_TAKEN.get(zone, set())
        taken.discard(n)
        if not taken:
            _VERSIONS_TAKEN.pop(zone, None)


def _version_segment(version: int | str) -> str:
    """``2`` or ``"v2"`` -> ``"v2"``; anything else is a 400."""
    seg = f"v{version}" if isinstance(version, int) else version
    if not VERSION_RE.fullmatch(seg):
        raise HTTPException(400, "version must be a build version (2, or \"v2\")")
    return seg


def _zone_dir(zone: str) -> Path:
    """The zone's folder under the output root: a 400 for a name that isn't one safe
    segment or resolves outside the root, a 404 when there is no such zone."""
    from core.paths import OutsideOutputError
    if not _safe_segment(zone):
        raise HTTPException(400, "zone must be one safe name (letters, digits, _ . -)")
    try:
        zone_dir = OutputRoot(OUTPUT_DIR).path(zone)
    except OutsideOutputError:
        raise HTTPException(400, "zone must name a zone inside the output folder")
    if not zone_dir.is_dir():
        raise HTTPException(404, f"no zone {zone}")
    return zone_dir


def _read_json(path: Path) -> Optional[dict]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


@app.post("/api/rebuild", response_model=RebuildResponse)
def rebuild(req: RebuildRequest):
    """The next version of ``zone`` from ``version`` (partial-rebuild Req 2), changing what the
    body names: ``decor_seed``, ``rooms_seed`` and ``room_decor: {room, decor_seed}`` (one room
    keeping a decor seed of its own; a new ``decor_seed`` clears every room's).

    A ``rooms_seed`` change is a full rebuild (``how: "full"``): the parent's ``request.json``
    sent again through Generate's path with its seed pinned. A ``decor_seed`` or ``room_decor``
    change alone is a partial one (``how: "partial"``, ``generators.rebuild``): the same
    request handling, then the build from the parent's saved spec, TER and textures; a parent
    whose saved stages are missing or no longer what this code builds takes the full path.
    Either way the new version's ``request.json`` names its seeds and room decor seeds, so a
    Generate of it builds the same zone. An unknown zone, version or room (or a version built
    before versions, with no ``request.json``) is a 404; a body naming no change, only seeds
    the parent already has, or ``room_decor`` with ``rooms_seed`` a 400; a gate failure a 503
    that writes nothing, as Generate's (a pinned decor seed is never rerolled)."""
    from generators import rebuild as partial
    zone_dir = _zone_dir(req.zone)
    parent_seg = _version_segment(req.version)
    parent_n = int(parent_seg[1:])
    for key in REBUILD_SEEDS:
        value = getattr(req, key)
        if value is not None and not (SEED_MIN <= value <= SEED_MAX):
            raise HTTPException(400, f"{key} must be between {SEED_MIN} and {SEED_MAX}")
    one = req.room_decor
    if one is not None:
        if not _safe_segment(one.room):
            raise HTTPException(400, "room_decor.room must be one safe name (letters, digits, _ . -)")
        if not (SEED_MIN <= one.decor_seed <= SEED_MAX):
            raise HTTPException(400, f"room_decor.decor_seed must be between {SEED_MIN} and {SEED_MAX}")
        if req.rooms_seed is not None:
            raise HTTPException(400, "room_decor names a room of this version: not with rooms_seed")
    if one is None and all(getattr(req, key) is None for key in REBUILD_SEEDS):
        raise HTTPException(400, "a rebuild names a change: one of "
                                 f"{', '.join(REBUILD_SEEDS)}, room_decor")

    parent_dir = _version_dirs(zone_dir).get(parent_n)
    if parent_dir is None:
        raise HTTPException(404, f"no version {req.zone}/{parent_seg}")
    saved = _read_saved_request(parent_dir, req.zone)
    if saved is None:
        raise HTTPException(404, f"version {req.zone}/{parent_seg} has no saved request "
                                 "(built before versions)")
    if one is not None:
        spec_doc = _read_json(parent_dir / f"{req.zone}.spec.json")
        if spec_doc is None:
            raise HTTPException(404, f"version {req.zone}/{parent_seg} has no saved spec")
        if one.room not in partial.room_ids(spec_doc):
            raise HTTPException(404, f"version {req.zone}/{parent_seg} has no room {one.room!r}")

    resolved = saved.get("seeds") or {}
    changed = [key for key in REBUILD_SEEDS
               if getattr(req, key) is not None and getattr(req, key) != resolved.get(key)]
    plan = dict(saved.get("plan") or {})
    old_rooms = {str(k): v for k, v in (plan.get("room_decor_seeds") or {}).items()}
    changes = {"decor_seed": req.decor_seed if "decor_seed" in changed else None,
               "room_decor": one.model_dump() if one is not None else None}
    new_rooms = partial.room_seeds_after(old_rooms, changes) if "rooms_seed" not in changed else old_rooms
    if new_rooms != old_rooms:
        changed.append("room_decor_seeds")
    if not changed:
        raise HTTPException(400, f"version {parent_seg} already has that seed: nothing changes")

    # The request the new version is built from (and saves): the parent's, with the changed
    # seeds at the top level and the room decor seeds in its plan (and controls).
    body = dict(saved)
    for key in REBUILD_SEEDS:
        if key in changed:
            body[key] = getattr(req, key)
    if "room_decor_seeds" in changed:
        for part in ("plan", "controls"):
            if isinstance(body.get(part), dict):
                d = {k: v for k, v in body[part].items() if k != "room_decor_seeds"}
                if new_rooms:
                    d["room_decor_seeds"] = new_rooms
                body[part] = d
    try:
        gen_req = GenerateRequest.model_validate(body)
    except ValueError:
        raise HTTPException(400, f"version {req.zone}/{parent_seg} has an unreadable saved request")

    how = "full" if "rooms_seed" in changed else "partial"
    n = _take_version(req.zone, zone_dir)
    try:
        info = VersionInfo(n=n, parent=parent_n, changed=changed, how=how)
        resp = None
        if how == "partial":
            try:
                resp = _generate(gen_req, req.zone, n, saved=body, version_meta=info.model_dump(),
                                 partial=(parent_dir, changes))
            except (partial.NoSavedStages, partial.StaleStages) as exc:
                logger.warning("partial rebuild of %s/%s fell back to full: %s",
                               req.zone, parent_seg, exc)
                info = VersionInfo(n=n, parent=parent_n, changed=changed, how="full")
        if resp is None:
            # A decor change built in full still keeps the parent's room graph: measured
            # with the parent's reason (A4); a rooms reroll is the pipeline's own.
            reason = (partial.parent_quality_reason(parent_dir, req.zone)
                      if how == "partial" else None)
            resp = _generate(gen_req, req.zone, n, saved=body, version_meta=info.model_dump(),
                             quality_reason=reason)
    finally:
        _release_version(req.zone, n)
    return RebuildResponse(**resp.model_dump(), version_info=info)


# ---------------------------------------------------------------------------
# Edits (zone-generator-edits Req 3): the next version of a zone from an edit of a version
# ---------------------------------------------------------------------------

#: How many candidates an edit that draws seeds (``regenerate``, ``reroll_*``) builds before it
#: gives up: each failed gate tries the next seed, as Generate retries (umbrella 19.8).
EDIT_CANDIDATES = 5


class EditRequest(BaseModel):
    """An edit of one version of a zone: its ``ops`` (``ai.edits``). ``version`` is ``2`` or
    ``"v2"``. ``seed`` salts the ops' random draws (omit for a fresh one). ``text`` is read
    only to refuse an edit in words (S-464)."""
    model_config = ConfigDict(extra="ignore")

    zone: StrictStr
    version: StrictInt | StrictStr
    text: Optional[StrictStr] = None
    ops: Optional[list[Any]] = None
    seed: Optional[StrictInt] = None


class EditResponse(BaseModel):
    """What an edit did. ``applied``: a new version was written (``version``, ``how``,
    ``build``: its files as a rebuild's response). Not applied: nothing on disk changed, and
    ``help`` (no ops were given), ``invalid`` (ops that fail the op schema),
    ``rejected`` (ops that can't apply here, each with its reason) or ``diagnostics`` (every
    candidate failed the gate) says why. ``notes`` always lists what happened to each op."""
    applied: bool
    zone: str
    parent: int
    version: Optional[int] = None
    ops: list[dict[str, Any]] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    affected: dict[str, list[str]] = Field(default_factory=lambda: {"rooms": [], "corridors": []})
    how: Optional[str] = None
    help: Optional[str] = None
    invalid: list[dict[str, Any]] = Field(default_factory=list)
    rejected: list[dict[str, Any]] = Field(default_factory=list)
    diagnostics: list[dict[str, Any]] = Field(default_factory=list)
    build: Optional[RebuildResponse] = None


def _edit_diagnostics(e: GenerationFailed) -> list[dict]:
    """A failed candidate's gate report: each attempt's seed, failed checks and reasons."""
    return [{"seed": f.seed, "attempt": f.attempt, "checks": list(f.checks),
             "reasons": list(f.reasons), "reachable_rooms": f.reachable_rooms,
             "total_rooms": f.total_rooms} for f in e.failures]


def _set_in_request(body: dict, key: str, value: Any) -> None:
    """``key`` set to ``value`` (``None``: taken out) in the request's ``plan`` and
    ``controls``, as a rebuild sets ``room_decor_seeds``."""
    for part in ("plan", "controls"):
        if isinstance(body.get(part), dict):
            d = {k: v for k, v in body[part].items() if k != key}
            if value is not None:
                d[key] = value
            body[part] = d


def _edited_request(saved: dict, result) -> dict:
    """The request an edit's version saves: the parent's, with what the edit changed that a
    request can say (the decor seed, the room decor seeds, the decor level), and its purposes,
    locks, regions and resizes added to the parent's ``edits`` (``generators.edits.lasting_ops``) for a
    build that plans it again to replay (S-50-Req-1). A ``regenerate`` is the parent's request
    at the new seed, its stage seeds left to follow it and no ``edits``: a new zone. A replan
    (``set_verticality``, ``set_topology``) sets its plan fields (``result.plan``) and keeps
    the parent's seeds."""
    from generators.edits import lasting_ops
    body = dict(saved)
    doc = result.doc
    if result.seed is not None:
        body["seed"] = result.seed
        for key in REBUILD_SEEDS:
            body.pop(key, None)
        _set_in_request(body, "room_decor_seeds", None)
        body.pop("edits", None)
        return body
    kept = list(body.get("edits") or ()) + lasting_ops(result.applied)
    if kept:
        body["edits"] = kept
    for key, value in result.plan.items():
        # A replan (``set_verticality``, S-61-Req-1; ``set_topology``, S-73-Req-1): the plan
        # field set, the seeds kept.
        _set_in_request(body, key, value)
    if "decor_seed" in result.changed:
        body["decor_seed"] = doc.get("decor_seed")
    if "decor_seed" in result.changed or "room_decor_seeds" in result.changed:
        _set_in_request(body, "room_decor_seeds", doc.get("room_decor_seeds") or None)
    if "decor" in result.changed:
        _set_in_request(body, "decor", doc.get("decor"))
    return body


def _build_edit(zone: str, n: int, parent_n: int, parent_dir: Path, saved: dict, result):
    """Build one candidate of an edit as version ``n``: ``regenerate`` plans again from the
    parent's request at the new seed; a partial edit builds the edited spec from the parent's
    saved stages, and in full when they are missing or the edit changed the TER
    (``StaleStages``, decision 4); a full edit builds the edited spec in full. Returns
    ``(GenerateResponse, VersionInfo)``; a gate failure raises ``GenerationFailed``."""
    from generators import rebuild as partial
    body = _edited_request(saved, result)
    try:
        gen_req = GenerateRequest.model_validate(body)
    except ValueError:
        raise HTTPException(400, f"version {zone}/v{parent_n} has an unreadable saved request")
    info = VersionInfo(n=n, parent=parent_n, changed=list(result.changed), how=result.how)

    def build(**how):
        return _generate(gen_req, zone, n, saved=body, version_meta=info.model_dump(),
                         raise_failed=True, **how)

    if result.seed is not None or result.plan:
        # A ``regenerate``: planned again at the edit's seed; a ``set_verticality`` or
        # ``set_topology``: planned again at the parent's seeds with the new plan, its kept
        # edits replayed (S-61-Req-1, S-73-Req-1).
        # Either is measured as an edit (A4).
        return build(quality_reason=REASON_EDIT), info
    if result.how == "partial":
        try:
            return build(edited=(parent_dir, result.doc, True)), info
        except (partial.NoSavedStages, partial.StaleStages) as exc:
            logger.warning("partial edit of %s/v%s built in full: %s", zone, parent_n, exc)
            info = VersionInfo(n=n, parent=parent_n, changed=list(result.changed), how="full")
    return build(edited=(parent_dir, result.doc, False)), info


def _write_edit_block(zone: str, n: int, block: dict) -> None:
    """The ``edit`` block into version ``n``'s sidecar (Req 3.3), with the ``tint``: the floor
    of each room and corridor in its ``affected``, from version ``n``'s own spec
    (``generators.edit_tint``; S-50-Req-2), which the page fills."""
    from generators.edit_tint import edit_tint
    root = OutputRoot(OUTPUT_DIR)
    path = root.path(zone, f"v{n}", f"{zone}.zone.json")
    data = _read_json(path) or {}
    spec_doc = _read_json(root.path(zone, f"v{n}", f"{zone}.spec.json")) or {}
    affected = block.get("affected") or {}
    block = {**block, "tint": edit_tint(spec_doc, affected.get("rooms") or (),
                                        affected.get("corridors") or ())}
    data["edit"] = block
    root.write_text(str(path), json.dumps(data, indent=2))


def edit_zone(req: EditRequest) -> EditResponse:
    """The edit route's work, shared with the CLI's ``--edit`` (Req 3.6)."""
    zone_dir = _zone_dir(req.zone)
    parent_seg = _version_segment(req.version)
    parent_n = int(parent_seg[1:])
    if req.text is not None:
        raise HTTPException(400, "an edit is a list of ops, not text: send ops")
    if req.ops is None:
        raise HTTPException(400, "an edit names its ops")
    if req.seed is not None and not (SEED_MIN <= req.seed <= SEED_MAX):
        raise HTTPException(400, f"seed must be between {SEED_MIN} and {SEED_MAX}")
    parent_dir = _version_dirs(zone_dir).get(parent_n)
    if parent_dir is None:
        raise HTTPException(404, f"no version {req.zone}/{parent_seg}")
    saved = _read_saved_request(parent_dir, req.zone)
    if saved is None:
        raise HTTPException(404, f"version {req.zone}/{parent_seg} has no saved request "
                                 "(built before versions)")
    spec_doc = _read_json(parent_dir / f"{req.zone}.spec.json")
    if spec_doc is None:
        raise HTTPException(404, f"version {req.zone}/{parent_seg} has no saved spec")

    with _VERSIONS_LOCK:
        if req.zone in _EDITING or _VERSIONS_TAKEN.get(req.zone):
            raise HTTPException(429, f"zone {req.zone} is building; try again when it finishes")
        _EDITING.add(req.zone)
    try:
        return _edit_locked(req, zone_dir, parent_n, parent_dir, saved, spec_doc)
    finally:
        with _VERSIONS_LOCK:
            _EDITING.discard(req.zone)


def _edit_locked(req: EditRequest, zone_dir: Path, parent_n: int, parent_dir: Path,
                 saved: dict, spec_doc: dict) -> EditResponse:
    """``edit_zone`` once it holds the zone: read the ops, apply them, build the candidates."""
    import random

    from ai.edits import HELP, validate as validate_ops
    from generators.edits import apply_edits

    out: dict[str, Any] = {"applied": False, "zone": req.zone, "parent": parent_n}
    ops, bad = validate_ops(req.ops, spec_doc)
    notes = [b["reason"] for b in bad]
    invalid = [{"op": b["op"], "reason": b["reason"]} for b in bad if b["why"] == "schema"]
    if invalid:
        return EditResponse(**out, notes=notes, invalid=invalid)
    rejected = [{"op": b["op"], "reason": b["reason"]} for b in bad]
    if not ops:
        return EditResponse(**out, notes=notes, rejected=rejected,
                            help=None if rejected else HELP)

    base = req.seed if req.seed is not None else random.SystemRandom().randint(SEED_MIN, SEED_MAX)
    plan = saved.get("plan") if isinstance(saved.get("plan"), dict) else None
    result = apply_edits(spec_doc, ops, base, parent_n, plan)
    if result.how is None:
        return EditResponse(**out, notes=notes + result.notes,
                            rejected=rejected + [{"op": r["op"], "reason": r["reason"]}
                                                 for r in result.rejected])

    n = _take_version(req.zone, zone_dir, edit=True)
    diagnostics: list[dict] = []
    built = None
    try:
        for k in range(EDIT_CANDIDATES):
            if k:
                # The next seed; an edit that draws nothing builds exactly one candidate.
                nxt = apply_edits(spec_doc, ops, (base + k) % (SEED_MAX + 1), parent_n, plan)
                if nxt.applied == result.applied:
                    break
                result = nxt
            try:
                built = _build_edit(req.zone, n, parent_n, parent_dir, saved, result)
            except GenerationFailed as e:
                diagnostics += _edit_diagnostics(e)
                continue
            break
        notes = notes + result.notes
        rejected += [{"op": r["op"], "reason": r["reason"]} for r in result.rejected]
        if built is None:
            return EditResponse(**out, ops=result.applied, notes=notes, rejected=rejected,
                                affected=result.affected, diagnostics=diagnostics)
        resp, info = built
        _write_edit_block(req.zone, n, {"ops": result.applied, "notes": notes,
                                        "affected": result.affected})
    finally:
        _release_version(req.zone, n)
    out.update(applied=True, version=n, how=info.how)
    return EditResponse(**out, ops=result.applied, notes=notes, rejected=rejected,
                        affected=result.affected, diagnostics=diagnostics,
                        build=RebuildResponse(**resp.model_dump(), version_info=info))


@app.post("/api/edit", response_model=EditResponse)
def edit(req: EditRequest):
    """The next version of ``zone`` from ``version`` and the ``ops`` that edit it
    (zone-generator-edits Req 3; ``/api/controls`` lists them). They are validated,
    then apply to the version's saved spec
    (``generators.edits.apply_edits``) and the result is built as the next version, with
    step 16's ``version`` block and an ``edit`` block (``{ops, notes, affected}``) in its sidecar.

    ``applied: false`` (HTTP 200) when nothing was built: no ops (``help``), invalid ops,
    every op rejected, or every candidate failing the gate; nothing on disk changes then. An
    unknown zone or version is a 404, a bad body a 400, and an edit of a zone that is already
    building (an edit, or a rebuild) a 429 (decision 5)."""
    return edit_zone(req)


@app.get("/api/zones/{zone}/versions")
def list_versions(zone: str):
    """Every finished version of a zone, by number (partial-rebuild Req 1.3): ``n``,
    ``parent``, ``changed``, ``how`` (from its sidecar's ``version`` block; v1 has none),
    its ``seeds``, ``created`` and ``took_ms`` (from its ``request.json``; ``created``
    falls back to the sidecar's time), ``edit`` (an edit's ``{text, ops}``, from its sidecar's
    ``edit`` block, ``text`` only on one made in
    words before S-464; ``None`` for a version no edit made), ``quality`` (``{degraded, reason}``
    from its sidecar's ``quality`` entry; ``None`` for a version with none), ``districts`` (its
    Districts' Purposes from its sidecar; ``[]`` when it has none), ``textures`` (its request's
    Textures choice, ``""`` for Default), ``texture_override`` (the env override that drew
    it, ``""`` when the choice did), ``pack`` (the art pack its request asked for, ``""`` for
    none) and the URLs that open it."""
    zone_dir = _zone_dir(zone)
    versions = []
    for n, vdir in sorted(_version_dirs(zone_dir).items()):
        sidecar_path = vdir / f"{zone}.zone.json"
        sidecar = _read_json(sidecar_path)
        if sidecar is None:
            continue                       # not a finished build
        block = sidecar.get("version") or {}
        made = sidecar.get("edit") if isinstance(sidecar.get("edit"), dict) else None
        saved = _read_json(vdir / f"{zone}.request.json") or {}
        created = saved.get("created")
        if created is None:
            created = datetime.fromtimestamp(sidecar_path.stat().st_mtime,
                                             tz=timezone.utc).isoformat(timespec="seconds")
        base = f"/api/zones/{zone}/v{n}"
        q = sidecar.get("quality")
        versions.append({
            "n": n, "parent": block.get("parent"), "changed": list(block.get("changed", [])),
            "how": block.get("how"), "seeds": sidecar.get("seeds"),
            "created": created, "took_ms": saved.get("took_ms"),
            "edit": ({"text": made.get("text"), "ops": list(made.get("ops") or [])}
                     if made is not None else None),
            # zone-generator-quality Req 4.4: null for a version built before step 19.
            "quality": ({"degraded": bool(q.get("degraded")), "reason": q.get("reason")}
                        if isinstance(q, dict) else None),
            # districts spec Req 4.4: each District's Purpose, in id order; [] for a
            # one-District version and for one built before step 20.
            "districts": [str(d.get("purpose", "")) for d in sidecar.get("districts") or ()
                          if isinstance(d, dict)],
            # S-229-Req-1: its request's Textures choice; "" (Default) for one saved without it.
            "textures": str(saved.get("textures") or ""),
            # S-238-Req-1: the env override that drew it; "" when the choice did.
            "texture_override": str(saved.get("texture_override") or ""),
            # S-483-Req-3: the art pack its request asked for; "" when none.
            "pack": str(saved.get("pack") or ""),
            "glb_url": f"{base}/{zone}.glb", "zone_url": f"{base}/{zone}.zone.json",
            "map_url": f"{base}/{zone}.map.svg", "eqg_url": f"{base}/{zone}.eqg",
        })
    if not versions:
        raise HTTPException(404, f"zone {zone} has no finished version")
    return {"zone": zone, "versions": versions}


# ---------------------------------------------------------------------------
# The room view (decor-rules Req 4): re-decorate one room of a build
# ---------------------------------------------------------------------------

class RoomDecorRequest(BaseModel):
    """One room of an accepted build to re-decorate. ``decor_seed``, ``control`` and
    ``decor_layers`` default to what the build's Decor ran with (its sidecar). ``decor_layers``
    names extra layers on top of the dungeon theme's and race's, as ``/api/generate``'s does
    (``[]``: the theme's alone)."""
    model_config = ConfigDict(extra="ignore")

    zone: StrictStr
    version: StrictInt | StrictStr = 1
    room: StrictStr
    decor_seed: Optional[StrictInt] = None
    control: Optional[StrictStr] = None
    decor_layers: Optional[list[StrictStr]] = None


#: The room view's per-build inputs (RoomContexts, sidecar defaults, the built wall mesh),
#: by (zone, version): (rooms file mtime, ``room_view.Build``). The rules are never kept.
_ROOM_BUILDS: dict[tuple[str, str], tuple[int, Any]] = {}
ROOM_BUILDS_KEPT = 4
#: Room GLBs kept per room in a build folder (older rerolls are removed).
ROOM_GLBS_KEPT = 8


def _room_build(zone: str, version: str, build_dir: Path):
    """The build's room view inputs, read once per (zone, version) while its rooms file is
    unchanged."""
    from generators.decor.room_view import _file, load_build
    rooms = _file(build_dir, zone, ".rooms.json")
    if not rooms.is_file():
        raise HTTPException(404, f"build {zone}/{version} has no RoomContexts "
                                 "(built with Decor none)")
    mtime = rooms.stat().st_mtime_ns
    key = (zone, version)
    with _ROOM_BUILDS_LOCK:                 # the start's warm and a draw read it once between them
        hit = _ROOM_BUILDS.get(key)
        if hit is None or hit[0] != mtime:
            build = load_build(build_dir, zone)
            _ROOM_BUILDS.pop(key, None)
            while len(_ROOM_BUILDS) >= ROOM_BUILDS_KEPT:
                _ROOM_BUILDS.pop(next(iter(_ROOM_BUILDS)))
            _ROOM_BUILDS[key] = hit = (mtime, build)
    return hit[1]


_ROOM_BUILDS_LOCK = threading.Lock()


def _newest_room_build() -> Optional[tuple[str, str, Path]]:
    """The output root's newest build with RoomContexts, as (zone, version, folder); None
    when it has none."""
    best = None
    for rooms in Path(OUTPUT_DIR).glob("*/v*/*.rooms.json"):
        zone, version = rooms.parent.parent.name, rooms.parent.name
        if (rooms.name.lower() != f"{zone.lower()}.rooms.json" or not re.fullmatch(r"v[0-9]{1,6}", version)
                or not _safe_segment(zone)):
            continue
        try:
            mtime = rooms.stat().st_mtime_ns
        except OSError:
            continue
        if best is None or mtime > best[0]:
            best = (mtime, zone, version, rooms.parent)
    return None if best is None else best[1:]


def _room_view_start() -> None:
    """The room view's warm at Server start (S-92-Req-1), in the background: its one-time
    loads (``room_view.preload``: the GLB writer, the packs' catalogue and models), then the
    newest build's inputs, every model it kept and its floor warm, so the
    room view opens and rerolls at once once the Server has started. A failure is logged and
    left for the draw to meet again."""
    from generators.decor.room_view import preload
    try:
        preload()
        newest = _newest_room_build()
        if newest is None:
            return
        _warm_build(*newest)
    except Exception:  # noqa: BLE001 - a warm never fails the Server
        logger.exception("warming the room view at start failed")


def _warm_build(zone: str, version: str, build_dir: Path) -> None:
    """One build's room view warm: its inputs, every model it kept and its floor (joined).
    It gives way to a room being drawn between one model and the next (S-109-Req-1)."""
    from generators.decor.room_view import built_keys, meshes_for, preload
    build = _room_build(zone, version, build_dir)
    preload()
    meshes = meshes_for()
    for key in built_keys(build.side()):
        _give_way()
        meshes.get(key)
    _give_way()
    _room_warm((zone, version), build).join()


# A room being drawn goes ahead of the warms (S-109-Req-1): the warm and the draw share one
# GIL, so a warm running alongside slowed a room opened just as its build was shown from 0.4 s
# to 0.67 s. ``_drawing`` counts the draws in flight; a warm gives way to them, between one model
# and the next as it reads the build's models, and at every Python call of its floor warm (a
# trace on that thread alone, ``_warm_trace``), then goes on once no draw is left.

#: The longest a warm waits for the draws in flight (s). A guard, not a timing: a draw waiting on
#: something the paused warm holds (a lock, a module being imported) would otherwise wait for
#: good. Once it has waited this long for one run of draws it doesn't wait for them again.
WARM_YIELD_MAX = 2.0
_DRAWS = 0
_DRAWS_RUN = 0                              # counts each run of draws (0 draws to 1 or more)
_DRAWS_DONE = threading.Condition()
_WARM_GAVE_UP = threading.local()


@contextmanager
def _drawing():
    """A room view draw in flight: the warms give way to it while it runs."""
    global _DRAWS, _DRAWS_RUN
    with _DRAWS_DONE:
        if not _DRAWS:
            _DRAWS_RUN += 1
        _DRAWS += 1
    try:
        yield
    finally:
        with _DRAWS_DONE:
            _DRAWS -= 1
            if not _DRAWS:
                _DRAWS_DONE.notify_all()


@contextmanager
def _not_drawing():
    """A draw in flight that waits for a warm (S-112-Req-1): it stops counting while it waits,
    so the warm doesn't give way to the draw waiting for it."""
    global _DRAWS, _DRAWS_RUN
    with _DRAWS_DONE:
        counted = _DRAWS > 0
        if counted:
            _DRAWS -= 1
            if not _DRAWS:
                _DRAWS_DONE.notify_all()
    try:
        yield
    finally:
        if counted:
            with _DRAWS_DONE:
                if not _DRAWS:
                    _DRAWS_RUN += 1
                _DRAWS += 1


def _give_way() -> None:
    """Wait while a room is being drawn (at most ``WARM_YIELD_MAX`` per run of draws)."""
    if not _DRAWS or getattr(_WARM_GAVE_UP, "run", None) == _DRAWS_RUN:
        return
    with _DRAWS_DONE:
        run = _DRAWS_RUN
        if not _DRAWS_DONE.wait_for(lambda: not _DRAWS, WARM_YIELD_MAX):
            _WARM_GAVE_UP.run = run


def _warm_trace(frame, event, arg):
    """The floor warm's thread trace: at each Python call, give way to a draw in flight, unless
    a module is being imported on this thread (a draw importing it would wait on it)."""
    if _DRAWS:
        f = frame
        while f is not None and f.f_code.co_name != "<module>":
            f = f.f_back
        if f is None:
            _give_way()
    return None


#: The warm a shown build starts (S-100-Req-1), by (zone, version): its thread, while it runs.
_SHOWN_WARM: dict[tuple[str, str], threading.Thread] = {}


def _shown_warm(zone: str, version: str, build_dir: Path) -> None:
    try:
        _warm_build(zone, version, build_dir)
    except Exception:  # noqa: BLE001 - a warm never fails the Server
        logger.exception("warming the room view of %s/%s failed", zone, version)


class RoomWarmRequest(BaseModel):
    """A build the page shows, whose room view to warm."""
    model_config = ConfigDict(extra="ignore")

    zone: StrictStr
    version: StrictInt | StrictStr = 1


@app.post("/api/room_warm", status_code=202)
def room_warm(req: RoomWarmRequest):
    """Warm the room view of a build the page shows (S-100-Req-1): its inputs, the models it
    kept and its floor, in the background, so its first open and a reroll sent at once don't
    make them. The answer comes at once; ``warming`` is False when there's nothing to warm (a
    build with no RoomContexts). A build already warm, or warming, starts
    nothing new. The ids are checked as ``/api/room_decor`` checks them (400, unknown 404)."""
    from core.paths import OutsideOutputError
    zone = req.zone
    version = f"v{req.version}" if isinstance(req.version, int) else req.version
    if not re.fullmatch(r"v[0-9]{1,6}", version) or not all(_safe_segment(s) for s in (zone, version)):
        raise HTTPException(400, "zone and version must each be one safe name (a version: 1, or \"v1\")")
    try:
        build_dir = OutputRoot(OUTPUT_DIR).path(zone, version)
    except OutsideOutputError:
        raise HTTPException(400, "zone and version must name a build inside the output folder")
    if not build_dir.is_dir():
        raise HTTPException(404, f"no build {zone}/{version}")
    from generators.decor.room_view import _file
    if not _file(build_dir, zone, ".rooms.json").is_file():
        return {"zone": zone, "version": version, "warming": False}
    key = (zone, version)
    with _ROOM_WARM_LOCK:
        running = _SHOWN_WARM.get(key)
        if running is None or not running.is_alive():
            for k in [k for k, t in _SHOWN_WARM.items() if not t.is_alive()]:
                _SHOWN_WARM.pop(k)
            running = _SHOWN_WARM[key] = threading.Thread(
                target=_shown_warm, args=(zone, version, build_dir), daemon=True,
                name=f"room-shown-{zone}-{version}")
            running.start()
    return {"zone": zone, "version": version, "warming": True}


#: Each kept build's floor warm (S-69-Req-2), by (zone, version): (the ``room_view.Build`` it
#: warms, its thread). One per build, started when its room view opens.
_ROOM_WARM: dict[tuple[str, str], tuple[Any, threading.Thread]] = {}
_ROOM_WARM_LOCK = threading.Lock()


def _warm_floor(build) -> None:
    """Make the build's floor-cut check (its walk surface) and judge the build's own Props on
    it (``footprints.check_room_props``), so the floor it samples, its walls' and models'
    cover and its block components are kept for the first reroll. The verdict is the build's
    own and is not used. A failure is logged and left for the reroll to meet again."""
    from analyzer.footprints import check_room_props
    sys.settrace(_warm_trace)               # it gives way to a room being drawn (S-109-Req-1)
    try:
        check = build.cut_check()
        if check is None or check.shell.seed_face is None:
            return
        sh = check.shell
        check_room_props(sh.surface, sh.reachable, check.spec, check.decor, sh.mesh,
                         sh.seed_face, sh.agent)
    except Exception:  # noqa: BLE001 - a warm never fails a request
        logger.exception("warming the room view's floor of %s failed", build.name)
    finally:
        sys.settrace(None)


def _room_warm(key: tuple[str, str], build) -> threading.Thread:
    """The build's floor warm, started in the background on first call for this build."""
    with _ROOM_WARM_LOCK:
        hit = _ROOM_WARM.get(key)
        if hit is None or hit[0] is not build:
            for k in [k for k in _ROOM_WARM if k not in _ROOM_BUILDS and k != key]:
                _ROOM_WARM.pop(k)
            t = threading.Thread(target=_warm_floor, args=(build,), daemon=True,
                                 name=f"room-warm-{key[0]}-{key[1]}")
            _ROOM_WARM[key] = hit = (build, t)
            t.start()
        return hit[1]


def _floor_wait(key: tuple[str, str], build) -> None:
    """A reroll's wait for its build's whole floor (S-112-Req-1): the floor warm, started if
    it isn't running, joined while the draw doesn't count (``_not_drawing``)."""
    t = _room_warm(key, build)
    with _not_drawing():
        t.join()


def _room_warmed(zone: str, version: str, timeout: Optional[float] = None) -> bool:
    """Wait for the floor warm of (zone, version) to end; True when none is running."""
    hit = _ROOM_WARM.get((zone, version))
    if hit is not None:
        hit[1].join(timeout)
        return not hit[1].is_alive()
    return True


#: How tall the room view draws a Site's Structures (``room_view.SITE_STRUCTURE_HEIGHT``).
from generators.decor.room_view import SITE_STRUCTURE_HEIGHT  # noqa: E402,F401


@app.post("/api/room_decor")
def room_decor(req: RoomDecorRequest):
    """Re-decorate one room of an accepted build (decor-rules Req 4) from the build's saved
    RoomContexts, with the rule files read fresh, and answer its report (the Props with their
    recipe lines, the POIs with their Dressing, the drops with their reasons) with a
    ``glb_url``: the room alone, written into the build folder and served by the build-file
    route. Every id is a safe path segment inside the output root (400 otherwise); an unknown
    build or room is a 404; a rule file that fails its check is a 400 listing the failures."""
    from ai import schema
    from generators.decor.room_view import NoRoom, view_room
    from generators.decor.rules import CONTROLS
    from generators.topology.ruleset import RuleSetError
    from core.paths import OutsideOutputError

    zone = req.zone
    version = f"v{req.version}" if isinstance(req.version, int) else req.version
    if not re.fullmatch(r"v[0-9]{1,6}", version):
        raise HTTPException(400, "version must be a build version (1, or \"v1\")")
    if not all(_safe_segment(s) for s in (zone, version, req.room)):
        raise HTTPException(400, "zone and room must each be one safe name (letters, digits, _ . -)")
    if req.decor_seed is not None and not (SEED_MIN <= req.decor_seed <= SEED_MAX):
        raise HTTPException(400, f"decor_seed must be between {SEED_MIN} and {SEED_MAX}")
    if req.control is not None and req.control not in CONTROLS:
        raise HTTPException(400, f"control must be one of {', '.join(CONTROLS)}")
    rules_dir = schema.RULES_DECOR_DIR
    extra: Optional[tuple] = None
    if req.decor_layers is not None:
        try:
            extra = schema.decor_layers(req.decor_layers, rules_dir)
        except ValueError as exc:
            raise HTTPException(400, str(exc))

    root = OutputRoot(OUTPUT_DIR)
    try:
        build_dir = root.path(zone, version)
    except OutsideOutputError:
        raise HTTPException(400, "zone and version must name a build inside the output folder")
    if not build_dir.is_dir():
        raise HTTPException(404, f"no build {zone}/{version}")
    build = _room_build(zone, version, build_dir)
    # The floor-cut check's floor, made in the background so a reroll finds it kept
    # (S-69-Req-2), started after the draw so the draw doesn't share the CPU with it
    # (S-87-Req-2). A draw that runs the check (a reroll, another Decor level or layers) judges
    # its room's new Props on the floor round them first (S-112-Req-1); only when that can't
    # show they cut nothing does it wait for the warm's whole floor (``_floor_wait``) rather
    # than make the same floor alongside. The check itself (its walk surface) is made before
    # the draw counts, so a warm making it isn't held up giving way to the draw waiting for it.
    redraw = req.decor_seed is not None or req.control is not None or req.decor_layers is not None
    if redraw:
        check = build.cut_check()
        if check is not None:
            check.before_global = functools.partial(_floor_wait, (zone, version), build)

    # The room as the build dressed it, or drawn anew (a reroll, another Decor level or layers)
    # with the build's floor-cut check (S-57-Req-1, S-59-Req-2): ``room_view.view_room``, the
    # one redraw ``scripts/decor_room.py`` uses too.
    try:
        with _drawing():                    # the warms give way while it draws (S-109-Req-1)
            glb, report = view_room(build, req.room, control=req.control,
                                    extra_layers=extra, room_seed=req.decor_seed,
                                    rules_dir=rules_dir)
    except NoRoom:
        raise HTTPException(404, f"build {zone}/{version} has no room {req.room!r}; it has "
                                 + ", ".join(c.id for c in build.contexts))
    except RuleSetError as exc:
        raise HTTPException(400, {"message": "the decor rules fail their check",
                                  "errors": [str(e) for e in exc.errors]})
    _room_warm((zone, version), build)

    fname = f"room_{req.room}_{hashlib.sha1(glb).hexdigest()[:10]}.glb"
    target = root.write_bytes(f"{zone}/{version}/{fname}", glb)
    olds = sorted((p for p in build_dir.glob(f"room_{req.room}_*.glb") if p.name != target.name),
                  key=lambda p: p.stat().st_mtime_ns)
    for old in olds[:max(0, len(olds) - (ROOM_GLBS_KEPT - 1))]:
        root.path(zone, version, old.name).unlink(missing_ok=True)
    return {"zone": zone, "version": version, **report,
            "glb_url": f"/api/zones/{zone}/{version}/{fname}"}


def _eqmap_layer(stem: str, name: str) -> Optional[int]:
    """The layer of an EQ map file stem: ``<name>`` is 0, ``<name>_N`` is N."""
    if stem == name:
        return 0
    m = re.fullmatch(re.escape(name) + r"_([1-9])", stem)
    return int(m.group(1)) if m else None


def _build_artifacts(build_dir: Optional[Path], name: str,
                     version: int) -> list[ArtifactRef]:
    """The files actually present in an accepted build's directory, in panel
    order: map SVG, EQ map layers (ascending), archive, preview, sidecar."""
    if build_dir is None:
        return []
    base = f"/api/zones/{name}/v{version}"
    refs: list[ArtifactRef] = []

    def add(kind: str, rel: str, layer: Optional[int] = None) -> None:
        if (build_dir / rel).is_file():
            refs.append(ArtifactRef(kind=kind, filename=rel,
                                    url=f"{base}/{rel}", layer=layer))

    add("map_svg", f"{name}.map.svg")
    maps_dir = build_dir / MAPS_SUBDIR
    if maps_dir.is_dir():
        layers = sorted((layer, p.name) for p in maps_dir.glob("*.txt")
                        if (layer := _eqmap_layer(p.stem, name)) is not None)
        for layer, fname in layers:
            add("eqmap", f"{MAPS_SUBDIR}/{fname}", layer)
    add("eqg", f"{name}.eqg")
    add("glb", f"{name}.glb")
    add("sidecar", f"{name}.zone.json")
    return refs


@app.api_route("/api/zones/{zone_id}/{version}/{filename}", methods=["GET", "HEAD"])
@app.api_route("/api/zones/{zone_id}/{version}/{subdir}/{filename}",
               methods=["GET", "HEAD"])
def get_zone_file(zone_id: str, version: str, filename: str,
                  subdir: Optional[str] = None):
    """Serve one artifact from a per-build directory (GET and HEAD).

    An accepted build lives at ``OUTPUT_DIR/<zone_id>/v<version>/`` with its EQ
    map files under ``maps/``; ``maps`` is the only subfolder served. Every URL
    segment must be a single safe component (``SEGMENT_RE``, no ``..``), the
    extension must be in that folder's allow-list, and the resolved path must
    lie inside the build directory under ``OUTPUT_DIR``. Any failed check is a
    400 with no body, decided before any file access; a well-formed request for
    a file that is not present is a 404, also bodiless so HEAD and GET agree. ``FileResponse`` serves the bytes as
    stored and answers HEAD with the same headers and no body.
    """
    parts = (zone_id, version) + ((subdir,) if subdir is not None else ()) + (filename,)
    if not all(_safe_segment(seg) for seg in parts):
        return Response(status_code=400)
    if subdir is not None and subdir != MAPS_SUBDIR:
        return Response(status_code=400)

    allowed = MAPS_FILE_EXTS if subdir is not None else BUILD_FILE_EXTS
    if not filename.lower().endswith(allowed):
        return Response(status_code=400)

    # Belt-and-braces: resolve the candidate and confirm it is still inside the
    # build directory within OUTPUT_DIR. The segment checks already block
    # traversal, but re-checking after resolution means a path can never escape
    # even if those checks are later loosened.
    build_dir = (OUTPUT_DIR / zone_id / version).resolve()
    candidate = (build_dir / Path(*parts[2:])).resolve()
    if not OutputRoot(OUTPUT_DIR).contains(candidate) or build_dir not in candidate.parents:
        return Response(status_code=400)

    if not candidate.is_file():
        return Response(status_code=404)

    return FileResponse(str(candidate),
                        media_type=_MEDIA_BY_EXT.get(_file_extension(filename),
                                                     "application/octet-stream"))


# ---------------------------------------------------------------------------
# Feature galleries (step 342, S-342-Req-2; scripts/feature_gallery.py)
# ---------------------------------------------------------------------------

def _gallery_dir() -> Path:
    """Where scripts/feature_gallery.py writes its galleries: beside ``output/web``."""
    return OUTPUT_DIR.parent / "gallery"


@app.api_route("/api/gallery/{name}", methods=["GET", "HEAD"])
@app.api_route("/api/gallery/{name}/{filename}", methods=["GET", "HEAD"])
def get_gallery(name: str, filename: Optional[str] = None):
    """A gallery's ``gallery.json`` (its tiles), or one tile's ``.glb``. Each segment one safe
    path component, a tile a ``.glb``, inside the gallery folder (else 400); missing, 404."""
    parts = (name,) + ((filename,) if filename is not None else ())
    if not all(_safe_segment(seg) for seg in parts):
        return Response(status_code=400)
    if filename is not None and not filename.lower().endswith(".glb"):
        return Response(status_code=400)
    root = _gallery_dir().resolve()
    folder = (root / name).resolve()
    candidate = (folder / (filename or "gallery.json")).resolve()
    if folder.parent != root or candidate.parent != folder:
        return Response(status_code=400)
    if not candidate.is_file():
        return Response(status_code=404)
    return FileResponse(str(candidate), media_type="model/gltf-binary" if filename
                        else "application/json")


# ---------------------------------------------------------------------------
# The Export (step 17 Req 1.2, 4): a build renamed for a zone it takes over
# ---------------------------------------------------------------------------
#
# ``POST /api/export`` writes ``<build>/export/<short>/`` (generators.export) and answers
# its files' URLs; ``/api/zones/<zone>/v<n>/export/<short>/<file>`` (and ``.../maps/<file>``)
# serves them with the build route's checks, and ``<short>.bundle.zip`` is zipped there on
# its first request.

#: One Export at a time: a repeat Export replaces its folder, so two at once would race.
_EXPORT_LOCK = threading.Lock()


class ExportRequest(BaseModel):
    """A build to export. ``shortname`` blank or absent is the default (``arena``)."""
    model_config = ConfigDict(extra="ignore")

    zone: StrictStr
    version: StrictInt | StrictStr = 1
    shortname: Optional[StrictStr] = None
    clear_spawns: bool = False


@app.get("/api/shortnames")
def list_shortnames():
    """The Known_Zone_List for the export picker: installed zones first, then by name."""
    from analyzer.zonelist import DEFAULT_TARGET, known_shortnames
    zones = sorted(known_shortnames().values(), key=lambda z: (not z.in_install, z.shortname))
    return {"default": DEFAULT_TARGET,
            "zones": [{"shortname": z.shortname, "long_name": z.long_name,
                       "container": z.container, "in_install": z.in_install} for z in zones]}


def _export_artifacts(base: str, export_dir: Path, short: str) -> list[dict]:
    """The export folder's files with their URLs: archive, map layers, SQL, sidecar,
    install notes; then the bundle (made on request) when the SQL is there."""
    out: list[dict] = []

    def add(kind: str, rel: str, layer: Optional[int] = None) -> None:
        if (export_dir / rel).is_file():
            out.append({"kind": kind, "filename": rel, "url": f"{base}/{rel}", "layer": layer})

    add("eqg", f"{short}.eqg")
    maps_dir = export_dir / MAPS_SUBDIR
    if maps_dir.is_dir():
        layers = sorted((layer, p.name) for p in maps_dir.glob("*.txt")
                        if (layer := _eqmap_layer(p.stem, short)) is not None)
        for layer, fname in layers:
            add("eqmap", f"{MAPS_SUBDIR}/{fname}", layer)
    add("sql", f"{short}.sql")
    add("sidecar", f"{short}.zone.json")
    add("install", "INSTALL.txt")
    if (export_dir / f"{short}.sql").is_file():
        name = f"{short}.bundle.zip"
        out.append({"kind": "bundle", "filename": name, "url": f"{base}/{name}", "layer": None})
    return out


@app.post("/api/export")
def export_zone(req: ExportRequest):
    """Export a build as a takeover of an existing zone (step 17 Req 4.1). 400 for an
    unknown short name (``close`` holds up to 5 near names) or a bad id, 404 for an
    unknown build. A failed format check is still a 200: ``format.passed`` is false,
    ``sql_written`` is false and no bundle is offered."""
    from generators.export import EXPORT_DIR, ExportError, UnknownShortname, export_build, resolve_shortname
    try:
        short = resolve_shortname(req.shortname)
    except UnknownShortname as exc:
        raise HTTPException(400, {"message": str(exc), "shortname": exc.shortname,
                                  "close": exc.close})
    seg = _version_segment(req.version)
    zone_dir = _zone_dir(req.zone)
    build_dir = _version_dirs(zone_dir).get(int(seg[1:]))
    if build_dir is None:
        raise HTTPException(404, f"no build {req.zone}/{seg}")
    with _EXPORT_LOCK:
        try:
            res = export_build(build_dir, short, clear_spawns=req.clear_spawns)
        except ExportError as exc:
            raise HTTPException(404, f"build {req.zone}/{seg} can't be exported: {exc}")
    base = f"/api/zones/{req.zone}/{seg}/{EXPORT_DIR}/{short}"
    return {"zone": req.zone, "version": seg, "shortname": short,
            "clear_spawns": req.clear_spawns, "sql_written": res.sql_written,
            "format": res.format.to_dict() if res.format is not None else None,
            "warnings": list(res.warnings),
            "files": _export_artifacts(base, res.dir, short)}


def _export_file_allowed(short: str, filename: str, subdir: Optional[str]) -> bool:
    """The export folder's allow-list: its own named files at the top, map ``.txt`` in maps/."""
    if subdir is not None:
        return subdir == MAPS_SUBDIR and filename.lower().endswith(MAPS_FILE_EXTS)
    return filename in (f"{short}.eqg", f"{short}.zone.json", f"{short}.sql",
                        f"{short}.bundle.zip", "INSTALL.txt")


@app.api_route("/api/zones/{zone_id}/{version}/export/{short}/{filename}",
               methods=["GET", "HEAD"])
@app.api_route("/api/zones/{zone_id}/{version}/export/{short}/{subdir}/{filename}",
               methods=["GET", "HEAD"])
def get_export_file(zone_id: str, version: str, short: str, filename: str,
                    subdir: Optional[str] = None):
    """Serve one file of a build's Export, as :func:`get_zone_file` serves the build's: each
    segment one safe component, the name on the export folder's allow-list, the resolved
    path inside the export folder; any failed check is a bodiless 400, a missing file a
    bodiless 404. ``<short>.bundle.zip`` is (re)made from the folder when it is missing or
    older than a part; an export without SQL has no bundle (404)."""
    from generators.export import EXPORT_DIR, ExportError, write_bundle
    parts = (zone_id, version, short) + ((subdir,) if subdir is not None else ()) + (filename,)
    if not all(_safe_segment(seg) for seg in parts):
        return Response(status_code=400)
    if not VERSION_RE.fullmatch(version) or not _export_file_allowed(short, filename, subdir):
        return Response(status_code=400)

    build_dir = (OUTPUT_DIR / zone_id / version).resolve()
    export_dir = (build_dir / EXPORT_DIR / short).resolve()
    candidate = (export_dir / Path(*parts[3:])).resolve()
    if (not OutputRoot(OUTPUT_DIR).contains(candidate) or build_dir not in export_dir.parents
            or export_dir not in candidate.parents):
        return Response(status_code=400)

    if subdir is None and filename == f"{short}.bundle.zip" and export_dir.is_dir():
        with _EXPORT_LOCK:
            parts_mtime = max((p.stat().st_mtime_ns for p in export_dir.rglob("*")
                               if p.is_file() and p != candidate), default=0)
            if not candidate.is_file() or candidate.stat().st_mtime_ns < parts_mtime:
                try:
                    write_bundle(build_dir, short)
                except ExportError:
                    return Response(status_code=404)

    if not candidate.is_file():
        return Response(status_code=404)
    return FileResponse(str(candidate),
                        media_type=_MEDIA_BY_EXT.get(_file_extension(filename),
                                                     "application/octet-stream"))


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/version")
def version():
    """The code this process loaded at startup vs. the code on disk now.

    ``stale`` is True when HEAD moved or any server-side .py file changed
    (mtime/size) since startup — i.e. the running server needs a restart for
    its output to match the source tree.
    """
    current_commit = _current_commit()
    current_fp = _source_fingerprint()
    return {
        **BUILD_INFO,
        "current_commit": current_commit,
        "current_fingerprint": current_fp,
        "stale": (current_commit != BUILD_INFO["commit"]
                  or current_fp != BUILD_INFO["source_fingerprint"]),
    }


# ---------------------------------------------------------------------------
# The rule editor (step 417, S-417-Req-1): the rule files under rules/, their typed
# schemas, a check by each file's own loader, and a save that writes only a listed
# rule file under rules/ (generators/rule_schema.py; the page is web/rules.html).
# ---------------------------------------------------------------------------

class RuleEditRequest(BaseModel):
    """An edited rule file: its whole ``text``, or a form's ``data`` written into the file's
    text in place (a value that didn't change keeps its bytes)."""
    model_config = ConfigDict(extra="forbid")

    path: StrictStr
    text: Optional[StrictStr] = None
    data: Optional[dict] = None


def _rule_text(req: RuleEditRequest):
    """(the listed file's path, the text to check) or an HTTP error: 400 for a path that
    isn't a rule file, 422 for an edit that can't be written."""
    from generators import rule_schema
    if (req.text is None) == (req.data is None):
        raise HTTPException(422, "send the file's text or a form's data, one of the two")
    try:
        rule, path = rule_schema.resolve(req.path)
    except rule_schema.RulePathError as exc:
        raise HTTPException(400, str(exc))
    disk = path.read_bytes().decode("utf-8")
    if req.text is not None:
        return rule.path, rule_schema.same_endings(disk, req.text)
    try:
        return rule.path, rule_schema.apply_data(disk, req.data)
    except (rule_schema.EditError, ValueError) as exc:
        raise HTTPException(422, f"can't write that into {rule.path}: {exc}")


class RulePreviewRequest(RuleEditRequest):
    """An edited rule file (as :class:`RuleEditRequest`) and the preview's build: the room
    count, the first seed, the race and the theme (``rule_schema.preview``)."""

    rooms: StrictInt = 12
    seed: StrictInt = 1
    race: Optional[StrictStr] = None
    theme: Optional[StrictStr] = None


@app.get("/api/rules")
def list_rules():
    """Each rule family, its files and (where it has one) the schema its form is built from."""
    from generators import rule_schema
    return {"families": rule_schema.families(), "schemas": rule_schema.schemas(),
            "vocabulary": rule_schema.vocabulary()}


@app.get("/api/rules/file/{rel:path}")
def read_rule(rel: str):
    """One rule file: its text, its parsed data and its loader's check."""
    from generators import rule_schema
    try:
        return rule_schema.read(rel)
    except rule_schema.RulePathError as exc:
        raise HTTPException(400, str(exc))


@app.post("/api/rules/check")
def check_rule(req: RuleEditRequest):
    """The file's own loader on the edited file: ``errors`` are its lines (none: it loads);
    ``text`` is the file as a save would write it, ``data`` that text parsed (None if it isn't
    TOML), so the page's form can follow an edit made as text."""
    from generators import rule_schema
    rel, text = _rule_text(req)
    from generators import rule_refs
    errors = rule_schema.check_text(rel, text)
    data = rule_schema.parsed(text)
    return {"path": rel, "ok": not errors, "errors": errors, "text": text,
            "fields": rule_schema.error_fields(errors), "data": data,
            "never": rule_refs.never_match(rel, data) if data is not None else []}


@app.post("/api/rules/preview")
def preview_rule(req: RulePreviewRequest):
    """What the edited file grows, unsaved (``rule_schema.preview``): for a topology rule set or
    layer, sample graphs and each rule's diagram with the graphs it makes. ``kind`` is None for
    a file with no preview; ``errors`` are the loader's lines when it refuses the file."""
    from generators import rule_schema
    rel, text = _rule_text(req)
    if not 3 <= req.rooms <= 60 or req.seed < 0:
        raise HTTPException(422, "rooms must be 3 to 60 and seed 0 or more")
    return rule_schema.preview(rel, text, rooms=req.rooms, seed=req.seed, race=req.race,
                               theme=req.theme)


@app.post("/api/rules/save")
def save_rule(req: RuleEditRequest):
    """Write the edited file if its loader takes it (a 422 with the loader's lines if not)."""
    from generators import rule_schema
    rel, text = _rule_text(req)
    errors = rule_schema.save(rel, text)
    if errors:
        return JSONResponse(status_code=422, content={"path": rel, "ok": False, "errors": errors,
                                                      "text": text})
    from generators import rule_refs
    return {"path": rel, "ok": True, "errors": [], "text": text, "info": rule_refs.file_info(rel)}


# ---------------------------------------------------------------------------
# Serve the built front-end (if present). During development the Vite dev
# server runs separately on :5173; in production `vite build` fills web/dist.
# ---------------------------------------------------------------------------

def serve_scripts_as_javascript() -> None:
    """Pin ``.js`` and ``.mjs`` to ``text/javascript`` in ``mimetypes``, which StaticFiles and
    FileResponse ask for a file's Content-Type (P-1-29). On Windows ``mimetypes`` reads the
    registry, and a machine whose ``HKCR\\.js`` says ``text/plain`` (this one does) has the
    page's bundle served as text: the browser refuses a module script of that type, so none
    of main.ts runs and the page never asks for ``/api/zone_types``."""
    for ext in (".js", ".mjs"):
        mimetypes.add_type("text/javascript", ext)


serve_scripts_as_javascript()


@app.get("/licence.html")
def licence():
    """The page behind the viewer's "Licence and credits" button (S-501)."""
    return Response(licence_page(), media_type="text/html")


if WEB_DIST.exists():
    app.mount("/", StaticFiles(directory=str(WEB_DIST), html=True), name="web")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server.app:app", host=HOST, port=PORT, reload=False)
