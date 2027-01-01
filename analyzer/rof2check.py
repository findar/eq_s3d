"""
analyzer/rof2check.py
---------------------
The RoF2 Format_Checker (Tier-1 format gate).

Given a built ``.eqg`` and the :class:`~generators.zone_spec.ZoneSpec` it was
built from, :func:`check_eqg` runs a fixed set of structural checks and returns
a :class:`FormatReport`. The pipeline gate (task 20.3) merges
``report.to_dict()`` into the ``.zone.json`` Sidecar and rejects a build whose
report does not pass.

Design contract (`docs/pillars/P-2-traversable/slices/S-M1-controls-traversability`,
"#### Format_Checker", Req 9.1 / 9.3 / 9.4):

* **The checker is TOTAL.** It NEVER raises. Every structural fault — a corrupt
  archive, a TER that will not parse, a bad material index — becomes a FAILED
  :class:`FormatCheck` carrying a human-readable message that names the check,
  not an exception that crashes the gate. Each check function is wrapped in
  ``try/except Exception`` by the driver; an escaping exception becomes
  ``FormatCheck(name, False, [f"{name}: raised {type(e).__name__}: {e}"])``.
* **Every check is always present.** A corrupt archive yields a report with one
  entry per check name, the root cause named on the check that owns it, and the
  checks that DEPEND on that unreadable input marked "skipped" (still failing)
  while INDEPENDENT checks still run. So the report is a complete, specific
  diagnosis — never a single bare crash. (This is what Property 14 asserts.)
* **No ``normals_resolve`` check.** The umbrella "RoF2 format check" had one;
  M1 drops it deliberately (Req 9.4). The hygiene test (task 20.8) asserts its
  absence, so do NOT add it back.

The eleven checks, in order, with the input each depends on::

    pfs_reads         archive bytes            (independent — always runs)
    required_files    pfs_reads entries
    ter_roundtrip     the ter_<name>.ter entry
    zon_roundtrip     the <name>.zon entry
    zon_model_ref     ZON parse (+ entries for placed models)
    material_indices  TER parse (+ placed models)
    diffuse_textures  TER parse + entries (+ placed models)
    collision_policy  TER parse
    safe_point        TER parse
    bounds_sane       TER parse
    name_consistent   entries + ZON + Sidecar

Placed models (wilderness trees, trees spec Req 8.3) ride on three existing
checks rather than new ones, so the check list stays fixed: ``zon_model_ref``
also requires every ZON object's model index to resolve and every model after
``models[0]`` to be a packed ``.mod`` that re-reads byte for byte;
``material_indices`` also covers each model's polygons and requires every
shader (TER and models) to be in :data:`KNOWN_SHADERS`; ``diffuse_textures``
also covers each model's materials.

The comparison with stock (S-462-Req-1) rides on existing checks too. A file's version must
be one stock's files of that kind use (:data:`STOCK_VERSIONS`): ``ter_roundtrip`` for the
TER, ``zon_roundtrip`` for the ZON, ``zon_model_ref`` for every packed ``.mod``, placed or
not (a door's is placed by the server). ``diffuse_textures`` compares the pixel format of
every packed DDS, named by a material or not (an animation's later frames), with
:data:`STOCK_DDS_FORMATS`.

A stored light (``.lit``, S-504-Req-1) rides on two of them as well. The client ignores one
whose count isn't its mesh's vertex count, so ``ter_roundtrip`` fails such a terrain's and
``zon_model_ref`` such a placed object's.

``passed = all(c.passed for c in checks)`` (Req 9.1). ``name_consistent`` is the
build half of umbrella Req 9.7 by default. Given ``expected_name`` (an Export's
Target_Shortname, step 17), the checks expect that name instead of the spec's
Build_Name, ``name_consistent`` compares the Sidecar's ``shortname`` rather than
its ``name``, and it also requires the name to be on the Known_Zone_List (the
Export half of 9.7). Without ``expected_name`` nothing changes.
"""

from __future__ import annotations

import json
import math
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from core.pfs import RawEntry, read_directory
from core.ter import (
    FLAG_PASSABLE,
    MAGIC_MODEL,
    MAGIC_TERRAIN,
    PROP_DIFFUSE,
    PROP_DIFFUSE1,
    PROP_FALLBACK,
    PROP_TYPE_STRING,
    SHADER_ADD,
    SHADER_ALPHA,
    SHADER_BLEND,
    SHADER_BOUNDARY,
    SHADER_CHROMA,
    SHADER_OPAQUE,
    TerFile,
)
from core.zon import ZON_MAGIC, ZonFile
from generators.zone_spec import ZoneSpec

# AgentModel is only needed for its slope cap default; import lazily to keep the
# dependency surface small (analyzer.traverse pulls in numpy + routing).
from analyzer.traverse import AgentModel


# ---------------------------------------------------------------------------
# Tunable constants (design "Constants", `analyzer/rof2check.py`)
# ---------------------------------------------------------------------------

#: Material-name prefixes that MAY carry a passable (non-collidable) polygon —
#: liquid surfaces a player swims through. None are emitted in M1, so in M1
#: every polygon must be collidable; the prefix list keeps ``collision_policy``
#: honest for when liquids land.
LIQUID_SURFACE_PREFIXES: Tuple[str, ...] = ("liquid_",)

#: Material-name prefixes of a hidden wall (step 329, ``geometry.HIDDEN_PREFIX``): a panel in
#: a room's wall texture that a player walks through, as stock's 120 walkable panels in 25
#: zones are (the S-325 survey), so it MAY be passable too.
HIDDEN_WALL_PREFIXES: Tuple[str, ...] = ("hidden_",)

#: ``bounds_sane`` rejects any vertex coordinate whose magnitude reaches this.
MAX_COORD: float = 30000.0

#: ``safe_point`` tolerances: a standable face must come within ``SAFE_POINT_XY``
#: units of the spec safe point in XY, and its plane Z at the closest point must
#: lie in ``[safe_z - SAFE_POINT_DZ, safe_z]`` (on or just above the floor).
SAFE_POINT_XY: float = 50.0
SAFE_POINT_DZ: float = 10.0

#: Shaders ``material_indices`` accepts: step 268 added the wilderness ground's
#: per-vertex blend (``SHADER_BLEND``, a stock shader).
KNOWN_SHADERS: Tuple[str, ...] = (
    SHADER_OPAQUE, SHADER_ALPHA, SHADER_CHROMA, SHADER_BOUNDARY, SHADER_BLEND, SHADER_ADD,
)

#: Texture properties besides ``e_TextureDiffuse0`` that must name a packed DDS when a
#: material has them (a blend's second texture and fallback, step 268).
_OTHER_TEXTURES: Tuple[str, ...] = (PROP_DIFFUSE1, PROP_FALLBACK)

#: The versions stock files have, by magic, each with its count of files over the 1057
#: ``.eqg`` of a RoF2 install (S-462, 2026-12-21). ZON version 2 is left out on purpose:
#: one stock file (``guardian.eqg``) has it, but the client loaded ours and hid every object
#: (``docs/LESSONS.md``, "File formats").
STOCK_VERSIONS: Dict[bytes, Dict[int, int]] = {
    ZON_MAGIC: {1: 34},
    MAGIC_TERRAIN: {1: 1, 2: 33, 3: 170},
    MAGIC_MODEL: {1: 1331, 2: 2860, 3: 42981},
}

_DDPF_FOURCC = 0x4

#: The DDS pixel formats stock textures have, with their count of files over the same
#: install. A compressed format is its FourCC; an uncompressed one is ``(flags, bits per
#: pixel, red, green, blue, alpha mask)`` as in the header, since the masks say which
#: channel is which. We write A8R8G8B8 (``generators/textures/dds.py``).
STOCK_DDS_FORMATS: Dict[object, int] = {
    b"DXT5": 21550,
    b"DXT1": 6037,
    b"DXT3": 953,
    b"\x3f\0\0\0": 4,                                             # Q8W8V8U8
    b"\x75\0\0\0": 1,                                             # CxV8U8
    (0x41, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000): 10674,         # A8R8G8B8
    (0x41, 16, 0xF00, 0xF0, 0xF, 0xF000): 1474,                    # A4R4G4B4
    (0x40, 24, 0xFF0000, 0xFF00, 0xFF, 0): 1014,                   # R8G8B8
    (0x40, 32, 0xFF0000, 0xFF00, 0xFF, 0): 7,                      # X8R8G8B8
    (0x40, 16, 0xF800, 0x7E0, 0x1F, 0): 4,                         # R5G6B5
    (0x41, 16, 0x7C00, 0x3E0, 0x1F, 0x8000): 2,                    # A1R5G5B5
    (0x20001, 16, 0xFF, 0, 0, 0xFF00): 1,                          # A8L8
}


# ---------------------------------------------------------------------------
# Result structures
# ---------------------------------------------------------------------------

@dataclass
class FormatCheck:
    """One check's result.

    ``name`` is the stable check id (e.g. ``"ter_roundtrip"``). ``passed`` is the
    verdict. ``messages`` carries zero or more human-readable lines; by
    convention every line STARTS with ``"<name>: "`` so a reader (and Property
    14) can attribute it to this check. A passing check usually has no messages.

    A check whose input could not be read reports ``skipped=True`` AND
    ``passed=False`` — it did not run, so it cannot vouch for the archive, but it
    is distinguished from a check that ran and found a real fault. ``passed``
    (not ``skipped``) is what the gate reads.
    """

    name: str
    passed: bool
    messages: List[str] = field(default_factory=list)
    skipped: bool = False

    def to_dict(self) -> dict:
        d = {"name": self.name, "passed": self.passed, "messages": list(self.messages)}
        if self.skipped:
            d["skipped"] = True
        return d


@dataclass
class FormatReport:
    """The whole Format_Checker verdict: one :class:`FormatCheck` per check.

    ``passed`` is ``all(c.passed for c in checks)`` (Req 9.1) — a skipped check
    fails the report, because a build whose TER could not even be parsed has not
    earned a pass. ``messages`` flattens every check's messages; ``failed_checks``
    names the checks the gate (task 20.3) records in its failure log;
    ``to_dict()`` is the shape merged into the Sidecar.
    """

    passed: bool
    checks: List[FormatCheck]

    @property
    def messages(self) -> List[str]:
        out: List[str] = []
        for c in self.checks:
            out.extend(c.messages)
        return out

    @property
    def failed_checks(self) -> List[str]:
        """Names of the checks that did not pass (failed or skipped)."""
        return [c.name for c in self.checks if not c.passed]

    def to_dict(self) -> dict:
        # {"passed", "checks": [{"name", "passed", "messages"[, "skipped"]}]}
        return {"passed": self.passed, "checks": [c.to_dict() for c in self.checks]}


# ---------------------------------------------------------------------------
# The ordered list of check names (single source of truth; no normals_resolve)
# ---------------------------------------------------------------------------

CHECK_NAMES: Tuple[str, ...] = (
    "pfs_reads",
    "required_files",
    "ter_roundtrip",
    "zon_roundtrip",
    "zon_model_ref",
    "material_indices",
    "diffuse_textures",
    "collision_policy",
    "safe_point",
    "bounds_sane",
    "name_consistent",
)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _ok(name: str, messages: Optional[List[str]] = None) -> FormatCheck:
    return FormatCheck(name=name, passed=True, messages=messages or [])


def _fail(name: str, message: str) -> FormatCheck:
    return FormatCheck(name=name, passed=False, messages=[f"{name}: {message}"])


def _skip(name: str, dependency: str) -> FormatCheck:
    """A dependent check whose input could not be read (Req 9.3)."""
    return FormatCheck(
        name=name,
        passed=False,
        messages=[f"{name}: skipped, {dependency} unreadable"],
        skipped=True,
    )


def _is_power_of_two(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


def _entry_by_name(entries: List[RawEntry], name: str) -> Optional[RawEntry]:
    """Case-insensitive lookup of a named entry whose data was recovered."""
    target = name.lower()
    for e in entries:
        if e.name is not None and e.name.lower() == target:
            return e
    return None


def _winding_normal_z(a, b, c) -> Tuple[float, float]:
    """Return ``(nz, length)`` of the un-normalised face normal's Z component.

    Uses the same winding convention as :mod:`analyzer.traverse`:
    ``n = (v1->v2) x (v1->v3)``. ``length`` is the normal's magnitude; a
    degenerate (zero-area) triangle has ``length == 0``.
    """
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    length = math.sqrt(nx * nx + ny * ny + nz * nz)
    return nz, length


def _point_seg_dist_xy(px, py, ax, ay, bx, by) -> float:
    """Distance in XY from point P to segment AB."""
    dx, dy = bx - ax, by - ay
    seg2 = dx * dx + dy * dy
    if seg2 <= 1e-18:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / seg2
    t = max(0.0, min(1.0, t))
    cx, cy = ax + t * dx, ay + t * dy
    return math.hypot(px - cx, py - cy)


def _point_in_tri_xy(px, py, tri) -> bool:
    ax, ay = tri[0][0], tri[0][1]
    bx, by = tri[1][0], tri[1][1]
    cx, cy = tri[2][0], tri[2][1]
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(det) < 1e-12:
        return False
    l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
    l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
    l3 = 1.0 - l1 - l2
    return l1 >= -1e-9 and l2 >= -1e-9 and l3 >= -1e-9


def _tri_xy_dist_to_point(px, py, tri) -> float:
    """XY distance from ``(px, py)`` to a triangle's XY footprint (0 inside)."""
    if _point_in_tri_xy(px, py, tri):
        return 0.0
    return min(
        _point_seg_dist_xy(px, py, tri[0][0], tri[0][1], tri[1][0], tri[1][1]),
        _point_seg_dist_xy(px, py, tri[1][0], tri[1][1], tri[2][0], tri[2][1]),
        _point_seg_dist_xy(px, py, tri[2][0], tri[2][1], tri[0][0], tri[0][1]),
    )


def _plane_z_at(px, py, tri) -> Optional[float]:
    """Z of the triangle's plane at ``(px, py)`` (None if the plane is vertical)."""
    a, b, c = tri
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    if abs(nz) < 1e-12:
        return None
    # Plane: nx*(x-ax) + ny*(y-ay) + nz*(z-az) = 0
    return a[2] - (nx * (px - a[0]) + ny * (py - a[1])) / nz


# ---------------------------------------------------------------------------
# Individual checks. Each returns ONE FormatCheck and may raise; the driver
# wraps every call so a raise becomes a named failed check.
# ---------------------------------------------------------------------------

def _check_pfs_reads(data: bytes, entries: List[RawEntry],
                     archive_errors: List[str]) -> FormatCheck:
    """Header valid; every entry inflated to its recorded size; every name block
    name has an entry. Independent — always runs (uses the non-raising
    ``read_directory`` so a malformed archive is a failed check, not a crash)."""
    name = "pfs_reads"
    messages: List[str] = []
    for err in archive_errors:
        messages.append(f"{name}: archive unreadable: {err}")
    if archive_errors:
        return FormatCheck(name=name, passed=False, messages=messages)

    if not entries:
        return _fail(name, "no directory entries recovered")

    for e in entries:
        if e.error is not None:
            label = e.name if e.name is not None else f"crc 0x{e.crc:08x}"
            messages.append(f"{name}: entry {label}: {e.error}")

    if messages:
        return FormatCheck(name=name, passed=False, messages=messages)
    return _ok(name)


def _check_required_files(entries: List[RawEntry], ter_name: str,
                          zon_name: str) -> FormatCheck:
    name = "required_files"
    present = {e.name.lower() for e in entries if e.name is not None}
    missing = [n for n in (ter_name, zon_name) if n.lower() not in present]
    if missing:
        return _fail(name, f"missing entries: {', '.join(missing)}")
    return _ok(name)


def _version_problem(raw: bytes, magic: bytes, label: str) -> Optional[str]:
    """Why ``raw`` isn't a ``magic`` file of a version stock uses, or ``None``."""
    if raw[:4] != magic:
        return f"{label} is not an {magic.decode()} file"
    (version,) = struct.unpack_from("<I", raw, 4)
    stock = STOCK_VERSIONS[magic]
    if version not in stock:
        return (
            f"{label} is {magic.decode()} version {version}, not one the client is known "
            f"to take ({', '.join(map(str, stock))})"
        )
    return None


def _lit_problem(entries: List[RawEntry], stem: str, mesh: TerFile) -> Optional[str]:
    """Why ``<stem>.lit``, the stored light of ``mesh``, is one the client would not take:
    ``EQGP``, the vertex count, four bytes a vertex. ``None`` when it fits, or there is none."""
    entry = _entry_by_name(entries, f"{stem}.lit")
    if entry is None or entry.data is None:
        return None
    if entry.data[:4] != b"EQGP":
        return f"{entry.name} is not an EQGP file"
    (count,) = struct.unpack_from("<I", entry.data, 4)
    vertices = len(mesh.column("x"))
    if count != vertices or len(entry.data) != 8 + 4 * count:
        return (f"{entry.name} holds {count} colours in {len(entry.data)} bytes, "
                f"and its mesh has {vertices} vertices")
    return None


def _check_terrain(raw: bytes, parse: Callable[[bytes], TerFile], entry_label: str,
                   entries: List[RawEntry]) -> FormatCheck:
    """``ter_roundtrip``: the terrain's file, and its stored light if it has one."""
    name = "ter_roundtrip"
    check = _check_roundtrip(name, raw, parse, entry_label, MAGIC_TERRAIN)
    if not check.passed:
        return check
    problem = _lit_problem(entries, entry_label.rpartition(".")[0], parse(raw))
    return _fail(name, problem) if problem else check


def _check_roundtrip(name: str, raw: bytes, parse: Callable[[bytes], object],
                     entry_label: str, magic: bytes) -> FormatCheck:
    """The named entry has a stock version, and ``parse(raw).to_bytes() == raw``."""
    problem = _version_problem(raw, magic, entry_label)
    if problem:
        return _fail(name, problem)
    obj = parse(raw)
    out = obj.to_bytes()
    if out != raw:
        return _fail(
            name,
            f"{entry_label} does not round-trip: re-serialised {len(out)} bytes "
            f"!= original {len(raw)} bytes",
        )
    return _ok(name)


def _check_zon_model_ref(zon: ZonFile, expected: str,
                         entries: List[RawEntry]) -> FormatCheck:
    name = "zon_model_ref"
    if not zon.models:
        return _fail(name, "ZON has no models")
    got = zon.models[0]
    if got != expected:
        return _fail(name, f"models[0] is {got!r}, expected {expected!r}")
    n = len(zon.models)
    for obj in zon.objects:
        if obj.model_id < 0 or obj.model_id >= n:
            return _fail(
                name,
                f"object {obj.name!r} model index {obj.model_id} out of range [0, {n})",
            )
    meshes: Dict[str, TerFile] = {}
    for model in zon.models[1:]:
        entry = _entry_by_name(entries, model)
        if entry is None or entry.data is None:
            return _fail(name, f"model {model!r} is not packed")
        if entry.data[:4] != MAGIC_MODEL:
            return _fail(name, f"model {model!r} is not an EQGM model")
        meshes[model] = TerFile.from_bytes(entry.data)
        if meshes[model].to_bytes() != entry.data:
            return _fail(name, f"model {model!r} does not round-trip")
    for obj in zon.objects:
        mesh = meshes.get(zon.models[obj.model_id])     # the terrain's own object has none
        problem = None if mesh is None else _lit_problem(entries, obj.name, mesh)
        if problem:
            return _fail(name, problem)
    for e in entries:
        if e.name is not None and e.data is not None and e.name.lower().endswith(".mod"):
            problem = _version_problem(e.data, MAGIC_MODEL, f"model {e.name!r}")
            if problem:
                return _fail(name, problem)
    return _ok(name)


def _placed_models(zon: Optional[ZonFile],
                   entries: List[RawEntry]) -> List[Tuple[str, TerFile]]:
    """The placed models that parse, as ``(label, TerFile)`` pairs. A model that
    is missing or will not parse is ``zon_model_ref``'s failure to report, so it
    is left out here rather than reported twice."""
    out: List[Tuple[str, TerFile]] = []
    if zon is None:
        return out
    for model in zon.models[1:]:
        entry = _entry_by_name(entries, model)
        if entry is None or entry.data is None:
            continue
        try:
            out.append((f"model {model!r} ", TerFile.from_bytes(entry.data)))
        except Exception:  # noqa: BLE001 — zon_model_ref reports it
            continue
    return out


def _check_material_indices(ter: TerFile,
                            models: List[Tuple[str, TerFile]] = ()) -> FormatCheck:
    name = "material_indices"
    for label, mesh in (("", ter), *models):
        n = len(mesh.materials)
        for i, p in enumerate(mesh.polygons):
            if p.material < 0 or p.material >= n:
                return _fail(
                    name,
                    f"{label}polygon {i} material index {p.material} out of "
                    f"range [0, {n})",
                )
        for mat in mesh.materials:
            if mat.shader not in KNOWN_SHADERS:
                return _fail(
                    name,
                    f"{label}material {mat.index} {mat.name!r} has unknown "
                    f"shader {mat.shader!r}",
                )
    return _ok(name)


def _check_diffuse_textures(ter: TerFile, entries: List[RawEntry],
                            models: List[Tuple[str, TerFile]] = ()) -> FormatCheck:
    name = "diffuse_textures"
    for label, mesh in (("", ter), *models):
        problem = _material_textures_problem(mesh, entries)
        if problem:
            return _fail(name, f"{label}{problem}")
    for e in entries:
        if e.name is not None and e.data is not None and (
                e.name.lower().endswith(".dds") or e.data[:4] == b"DDS "):
            problem = _pixel_format_problem(e.data)
            if problem:
                return _fail(name, f"{e.name!r} {problem}")
    return _ok(name)


def _pixel_format_problem(dds: bytes) -> Optional[str]:
    """Why ``dds``'s pixel format isn't one stock uses, or ``None``."""
    if len(dds) < 128 or dds[:4] != b"DDS ":
        return "is not a DDS file"
    # DDS_PIXELFORMAT is at file offset 76: size, flags, FourCC, bits, then the R, G, B, A masks
    flags, fourcc, bits, *masks = struct.unpack_from("<I4s5I", dds, 80)
    if flags & _DDPF_FOURCC:
        fmt, text = fourcc, f"FourCC {fourcc!r}"
    else:
        fmt = (flags, bits, *masks)
        text = (f"{bits}-bit, flags 0x{flags:x}, RGBA masks "
                + "/".join(f"{m:08x}" for m in masks))
    if fmt in STOCK_DDS_FORMATS:
        return None
    return f"has a pixel format no stock texture uses ({text})"


def _material_textures_problem(ter: TerFile, entries: List[RawEntry]) -> Optional[str]:
    """The first material whose diffuse texture is missing or malformed, as a
    message, or ``None`` when every material's texture is a packed DDS. A blend's
    second texture and fallback (``_OTHER_TEXTURES``) are held to the same."""
    for mat in ter.materials:
        diffuse = None
        for prop in mat.properties:
            if prop.name == PROP_DIFFUSE and prop.type == PROP_TYPE_STRING:
                diffuse = prop.value_s
                break
        if not diffuse:
            return (
                f"material {mat.index} {mat.name!r} has no {PROP_DIFFUSE}"
            )
        others = [prop.value_s for prop in mat.properties
                  if prop.name in _OTHER_TEXTURES and prop.type == PROP_TYPE_STRING]
        for texture in (diffuse, *others):
            problem = _texture_problem(mat, texture, entries)
            if problem:
                return problem
    return None


def _texture_problem(mat, diffuse: str, entries: List[RawEntry]) -> Optional[str]:
    """Why ``mat``'s texture ``diffuse`` isn't a packed power-of-two DDS, or ``None``."""
    entry = _entry_by_name(entries, diffuse)
    if entry is None or entry.data is None:
        return (
            f"material {mat.index} {mat.name!r} → {diffuse!r} is not packed"
        )
    dds = entry.data
    if len(dds) < 128 or dds[:4] != b"DDS ":
        return (
            f"material {mat.index} {mat.name!r} → {diffuse!r} is not a DDS file"
        )
    # Layout: [0..4) 'DDS ' magic, then the 124-byte DDS_HEADER:
    #   header+0  = dwSize (124)  → file offset 4
    #   header+8  = dwHeight      → file offset 12
    #   header+12 = dwWidth       → file offset 16
    (hsize,) = struct.unpack_from("<I", dds, 4)
    (height,) = struct.unpack_from("<I", dds, 12)
    (width,) = struct.unpack_from("<I", dds, 16)
    if hsize != 124:
        return (
            f"material {mat.index} {mat.name!r} → {diffuse!r} DDS header size "
            f"{hsize} (expected 124)"
        )
    if not (_is_power_of_two(width) and _is_power_of_two(height)):
        return (
            f"material {mat.index} {mat.name!r} → {diffuse!r} is {width}×{height} "
            f"(not a power of two)"
        )
    return None


def _check_collision_policy(ter: TerFile) -> FormatCheck:
    name = "collision_policy"
    collidable = 0
    for i, p in enumerate(ter.polygons):
        passable = bool(p.flags & FLAG_PASSABLE)
        mat = ter.materials[p.material] if 0 <= p.material < len(ter.materials) else None
        if passable and mat is not None and mat.shader == SHADER_BOUNDARY:
            # S-326: a material the client never draws is an invisible wall, lid or
            # floor (stock's ``M0000_MDF``): it is only there to be collided with.
            return _fail(
                name,
                f"polygon {i} is passable but material {p.material} {mat.name!r} is "
                f"hidden ({SHADER_BOUNDARY}): an invisible wall must collide",
            )
        if passable:
            mat_name = ""
            if 0 <= p.material < len(ter.materials):
                mat_name = ter.materials[p.material].name.lower()
            allowed = any(mat_name.startswith(pre)
                          for pre in LIQUID_SURFACE_PREFIXES + HIDDEN_WALL_PREFIXES)
            if not allowed:
                return _fail(
                    name,
                    f"polygon {i} is passable but material {p.material} "
                    f"{mat_name!r} is not a liquid surface or a hidden wall",
                )
        else:
            collidable += 1
    if collidable == 0:
        return _fail(name, "no collidable polygons")
    return _ok(name)


def _check_safe_point(ter: TerFile, spec: ZoneSpec, agent: AgentModel) -> FormatCheck:
    name = "safe_point"
    sx, sy, sz = spec.safe_point
    min_up = agent.min_up_normal
    verts = ter.vertices
    best_dist = None
    for p in ter.polygons:
        a = verts[p.v1]
        b = verts[p.v2]
        c = verts[p.v3]
        tri = ((a.x, a.y, a.z), (b.x, b.y, b.z), (c.x, c.y, c.z))
        nz, length = _winding_normal_z(*tri)
        if length <= 0.0:
            continue
        # Standable: |nz| / |n| >= cos(slope). Either winding of an up-ish face.
        if abs(nz) / length < min_up:
            continue
        dist = _tri_xy_dist_to_point(sx, sy, tri)
        if dist > SAFE_POINT_XY:
            continue
        # Z of the standable plane at the closest XY point to the safe point.
        if _point_in_tri_xy(sx, sy, tri):
            px, py = sx, sy
        else:
            px, py = _closest_xy_on_tri(sx, sy, tri)
        pz = _plane_z_at(px, py, tri)
        if pz is None:
            continue
        if (sz - SAFE_POINT_DZ) <= pz <= sz:
            return _ok(name)
        best_dist = dist if best_dist is None else min(best_dist, dist)
    if best_dist is None:
        return _fail(
            name,
            f"no standable floor within {SAFE_POINT_XY:g}u of safe point "
            f"({sx:g}, {sy:g}, {sz:g})",
        )
    return _fail(
        name,
        f"standable floor near safe point ({sx:g}, {sy:g}, {sz:g}) but its Z is "
        f"outside [{sz - SAFE_POINT_DZ:g}, {sz:g}]",
    )


def _closest_xy_on_tri(px, py, tri) -> Tuple[float, float]:
    """Closest point in XY on a triangle's footprint (edges only; inside handled
    by the caller)."""
    best = None
    best_d = None
    edges = ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0]))
    for (a, b) in edges:
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg2 = dx * dx + dy * dy
        if seg2 <= 1e-18:
            cx, cy = a[0], a[1]
        else:
            t = ((px - a[0]) * dx + (py - a[1]) * dy) / seg2
            t = max(0.0, min(1.0, t))
            cx, cy = a[0] + t * dx, a[1] + t * dy
        d = math.hypot(px - cx, py - cy)
        if best_d is None or d < best_d:
            best_d, best = d, (cx, cy)
    return best


def _check_bounds_sane(ter: TerFile) -> FormatCheck:
    name = "bounds_sane"
    for i, v in enumerate(ter.vertices):
        for axis, c in (("x", v.x), ("y", v.y), ("z", v.z)):
            if not math.isfinite(c):
                return _fail(name, f"vertex {i} {axis}={c} is not finite")
            if abs(c) >= MAX_COORD:
                return _fail(
                    name,
                    f"vertex {i} {axis}={c:g} exceeds |{MAX_COORD:g}|",
                )
    if not ter.vertices:
        return _fail(name, "TER has no vertices")
    return _ok(name)


def _check_name_consistent(build: str, entries: List[RawEntry],
                           archive_stem: str, ter_name: str, zon_name: str,
                           zon: Optional[ZonFile],
                           sidecar_name: Optional[str], *,
                           sidecar_key: str = "name",
                           known: Optional[bool] = None) -> FormatCheck:
    """``build`` is the expected name (lower case). ``sidecar_key`` names the
    Sidecar field ``sidecar_name`` came from. ``known`` is the Known_Zone_List
    membership of ``build`` for an Export (``None`` at build time: not checked)."""
    name = "name_consistent"
    problems: List[str] = []

    if known is False:
        problems.append(f"short name {build!r} is not on the Known_Zone_List")

    if archive_stem.lower() != build:
        problems.append(f"archive stem {archive_stem!r} != {build!r}")

    present = {e.name.lower() for e in entries if e.name is not None}
    if ter_name.lower() not in present:
        problems.append(f"TER entry {ter_name!r} missing")
    if zon_name.lower() not in present:
        problems.append(f"ZON entry {zon_name!r} missing")

    expected_ref = f"TER_{build.upper()}.TER"
    if zon is not None:
        if not zon.models:
            problems.append("ZON model ref missing")
        elif zon.models[0] != expected_ref:
            problems.append(f"ZON model ref {zon.models[0]!r} != {expected_ref!r}")

    if sidecar_name is not None and sidecar_name.lower() != build:
        problems.append(f"Sidecar {sidecar_key} {sidecar_name!r} != {build!r}")

    if problems:
        return _fail(name, "; ".join(problems))
    return _ok(name)


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

def _wrap(name: str, fn: Callable[[], FormatCheck]) -> FormatCheck:
    """Run ``fn`` so any exception becomes a named failed check (Req 9.3)."""
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 — totality is the point
        return FormatCheck(
            name=name,
            passed=False,
            messages=[f"{name}: raised {type(e).__name__}: {e}"],
        )


def check_eqg(eqg_path: Path, spec: ZoneSpec, *,
              sidecar_path: Optional[Path] = None,
              agent: Optional[AgentModel] = None,
              expected_name: Optional[str] = None) -> FormatReport:
    """Run the eleven RoF2 format checks on a built ``.eqg``.

    NEVER raises. Returns a :class:`FormatReport` with one :class:`FormatCheck`
    per name in :data:`CHECK_NAMES`, in that order. A check whose input could not
    be read is marked skipped (and fails); independent checks still run. See the
    module docstring for the dependency graph.

    Parameters
    ----------
    eqg_path:
        Path to the built archive.
    spec:
        The :class:`ZoneSpec` the archive was built from — supplies the
        Build_Name (``spec.name``) and the safe point.
    sidecar_path:
        Optional path to the ``.zone.json`` Sidecar; when given, its ``name`` is
        compared in ``name_consistent``.
    agent:
        Optional :class:`AgentModel` (slope cap for ``safe_point``); a default is
        used when omitted.
    expected_name:
        An Export's Target_Shortname (umbrella Req 9.7, second half). When
        given, the archive, TER/ZON entries and ZON model reference must use it
        instead of ``spec.name``, ``name_consistent`` reads the Sidecar's
        ``shortname`` and also requires the name to be on the Known_Zone_List.
        ``None`` (every build-time caller) keeps the build checks unchanged.
    """
    agent = agent or AgentModel()
    eqg_path = Path(eqg_path)
    exporting = expected_name is not None
    build = (expected_name.strip() if exporting else spec.name).lower()
    sidecar_key = "shortname" if exporting else "name"
    ter_name = f"ter_{build}.ter"
    zon_name = f"{build}.zon"
    archive_stem = eqg_path.stem

    checks: List[FormatCheck] = []

    # --- Read the archive once, non-raising -------------------------------
    data = b""
    try:
        data = eqg_path.read_bytes()
    except Exception as e:  # noqa: BLE001
        # The whole archive is unreadable: pfs_reads fails with the reason and
        # every dependent skips. Build a report directly.
        reason = f"could not read {eqg_path.name}: {type(e).__name__}: {e}"
        pfs = FormatCheck("pfs_reads", False, [f"pfs_reads: {reason}"])
        checks.append(pfs)
        for n in CHECK_NAMES[1:]:
            checks.append(_skip(n, "pfs_reads"))
        return FormatReport(passed=False, checks=checks)

    entries: List[RawEntry] = []
    archive_errors: List[str] = []
    try:
        entries, archive_errors = read_directory(data)
    except Exception as e:  # noqa: BLE001 — read_directory is non-raising, belt+braces
        archive_errors = [f"directory read raised {type(e).__name__}: {e}"]

    # --- pfs_reads (independent) ------------------------------------------
    pfs_check = _wrap(
        "pfs_reads",
        lambda: _check_pfs_reads(data, entries, archive_errors),
    )
    checks.append(pfs_check)
    archive_readable = pfs_check.passed

    # --- Locate the TER/ZON entries and parse them (best effort) ----------
    ter_entry = _entry_by_name(entries, ter_name)
    zon_entry = _entry_by_name(entries, zon_name)

    ter_obj: Optional[TerFile] = None
    ter_parse_error: Optional[str] = None
    if ter_entry is not None and ter_entry.data is not None:
        try:
            ter_obj = TerFile.from_bytes(ter_entry.data, name=build)
        except Exception as e:  # noqa: BLE001
            ter_parse_error = f"{type(e).__name__}: {e}"

    zon_obj: Optional[ZonFile] = None
    if zon_entry is not None and zon_entry.data is not None:
        try:
            zon_obj = ZonFile.from_bytes(zon_entry.data)
        except Exception as e:  # noqa: BLE001
            zon_obj = None

    # --- required_files (depends on pfs_reads entries) --------------------
    checks.append(
        _wrap("required_files",
              lambda: _check_required_files(entries, ter_name, zon_name))
    )

    # --- ter_roundtrip (depends on the TER entry) -------------------------
    if ter_entry is None or ter_entry.data is None:
        checks.append(_skip("ter_roundtrip", f"entry {ter_name}"))
    else:
        checks.append(
            _wrap("ter_roundtrip",
                  lambda: _check_terrain(
                      ter_entry.data,
                      # The parse above is of these same bytes (step 35 task 14:
                      # a giant zone's TER takes most of a second to parse).
                      lambda b: ter_obj if ter_obj is not None
                      else TerFile.from_bytes(b, name=build), ter_name, entries))
        )

    # --- zon_roundtrip (depends on the ZON entry) -------------------------
    if zon_entry is None or zon_entry.data is None:
        checks.append(_skip("zon_roundtrip", f"entry {zon_name}"))
    else:
        checks.append(
            _wrap("zon_roundtrip",
                  lambda: _check_roundtrip(
                      "zon_roundtrip", zon_entry.data, ZonFile.from_bytes, zon_name,
                      ZON_MAGIC))
        )

    # --- zon_model_ref (depends on ZON parse) -----------------------------
    expected_ref = f"TER_{build.upper()}.TER"
    if zon_obj is None:
        checks.append(_skip("zon_model_ref", f"ZON {zon_name}"))
    else:
        checks.append(
            _wrap("zon_model_ref",
                  lambda: _check_zon_model_ref(zon_obj, expected_ref, entries))
        )

    try:
        models = _placed_models(zon_obj, entries)
    except Exception:  # noqa: BLE001 — zon_model_ref owns model faults
        models = []

    # --- The TER-derived checks (depend on TER parse) ---------------------
    ter_dep = f"TER {ter_name}" if ter_parse_error is None else f"TER {ter_name} ({ter_parse_error})"
    for cname, cfn in (
        ("material_indices", lambda: _check_material_indices(ter_obj, models)),
        ("diffuse_textures", lambda: _check_diffuse_textures(ter_obj, entries, models)),
        ("collision_policy", lambda: _check_collision_policy(ter_obj)),
        ("safe_point", lambda: _check_safe_point(ter_obj, spec, agent)),
        ("bounds_sane", lambda: _check_bounds_sane(ter_obj)),
    ):
        if ter_obj is None:
            checks.append(_skip(cname, ter_dep))
        else:
            checks.append(_wrap(cname, cfn))

    # --- name_consistent (entries + ZON + Sidecar) ------------------------
    sidecar_name: Optional[str] = None
    if sidecar_path is not None:
        try:
            sp = Path(sidecar_path)
            if sp.exists():
                sidecar_name = json.loads(sp.read_text()).get(sidecar_key)
        except Exception:  # noqa: BLE001 — a bad Sidecar is a name_consistent fail, caught below
            sidecar_name = None
    known: Optional[bool] = None
    if exporting:
        try:
            from analyzer.zonelist import is_known
            known = is_known(build)
        except Exception:  # noqa: BLE001 — an unreadable list fails the check
            known = False
    if not archive_readable:
        # The directory could not be read: names cannot be compared.
        checks.append(_skip("name_consistent", "pfs_reads"))
    else:
        checks.append(
            _wrap("name_consistent",
                  lambda: _check_name_consistent(
                      build, entries, archive_stem, ter_name, zon_name,
                      zon_obj, sidecar_name, sidecar_key=sidecar_key,
                      known=known))
        )

    # Keep the canonical order (checks were appended in order, but be explicit).
    by_name = {c.name: c for c in checks}
    ordered = [by_name[n] for n in CHECK_NAMES]
    passed = all(c.passed for c in ordered)
    return FormatReport(passed=passed, checks=ordered)
