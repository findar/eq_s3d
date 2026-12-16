"""
server/browser_edits.py
-----------------------
Keep a visitor's edits to the config files on the GitHub Pages build.

In the browser the repository lives in Pyodide's in-memory file system, so an editor that
saves a file (the rules page today, recipe and other editors later) changes that copy and the
next build uses it, but a reload starts again from the bundle. This module gives the web worker
(``web/src/browser/worker.ts``) what it needs to keep those edits in the browser's IndexedDB:

- ``snapshot_config`` records each editable file's hash as the bundle ships it;
- ``changed_config`` lists every editable file that now differs from that (after any save), so
  the worker can mirror it, whichever route wrote it;
- ``apply_edits`` writes saved edits back over a fresh bundle before the app loads, and names
  any whose bundle copy changed since the edit was made (a newer deploy);
- ``reload_edits`` puts the bundle's config files back from its zip and applies the saved edits
  again, when another page of the site in the same browser changed them (the rule editor in
  one tab, the viewer in another: each runs its own Python);
- ``export_edits`` and ``import_edits`` turn the edits into a zip of repo-relative files and
  back, so they can move between browsers or be unzipped at the repo root and committed.

Only files under ``rules/`` and ``styles/`` count; every path is checked before it is read or
written. Edits travel as JSON with base64 content, to keep the worker's side simple.
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import time
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent

#: The folders whose files a visitor may edit and keep.
EDITABLE_DIRS = ("rules", "styles")
#: Limits on an imported zip: a file's size and the number of files.
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_FILES = 500

_SEGMENT = re.compile(r"[A-Za-z0-9_.-]+")

_baseline: Dict[str, str] = {}                     # path -> sha256 of the bundle's copy
_bases: Dict[str, Optional[str]] = {}              # path -> the bundle hash an edit was made on
_stats: Dict[str, Tuple[int, int, str, int]] = {}  # path -> (size, mtime_ns, sha256, hashed_at_ns)
_RACY_NS = 2_000_000_000                           # mtime this close to the hash: rehash


class EditPathError(ValueError):
    """A path that isn't an editable file's."""


def safe_rel(rel: str) -> str:
    """``rel`` if it names a file under an editable folder; raises :class:`EditPathError`."""
    if not isinstance(rel, str) or not rel:
        raise EditPathError("an empty path")
    segs = rel.split("/")
    if (len(segs) < 2 or segs[0] not in EDITABLE_DIRS
            or not all(_SEGMENT.fullmatch(s) and s not in (".", "..") for s in segs)):
        raise EditPathError(f"not an editable config path: {rel!r}")
    return "/".join(segs)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _files(root: Path) -> List[str]:
    out = []
    for d in EDITABLE_DIRS:
        base = root / d
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts:
                rel = p.relative_to(root).as_posix()
                try:
                    out.append(safe_rel(rel))
                except EditPathError:
                    continue
    return sorted(out)


def _hash_now(root: Path, rel: str) -> str:
    """The file's hash, rehashed only when its size or modification time moved.

    A hash taken within ``_RACY_NS`` of the file's modification time isn't trusted: a same-size
    write in the same mtime tick (coarse on some drives) would otherwise read as unchanged. This
    is git's "racy file" rule."""
    st = (root / rel).stat()
    known = _stats.get(rel)
    if (known and known[0] == st.st_size and known[1] == st.st_mtime_ns
            and known[3] - st.st_mtime_ns > _RACY_NS):
        return known[2]
    hashed_at = time.time_ns()
    h = _sha((root / rel).read_bytes())
    _stats[rel] = (st.st_size, st.st_mtime_ns, h, hashed_at)
    return h


def snapshot_config(root: Path = ROOT) -> int:
    """Record the bundle's editable files (call before ``apply_edits``); how many there are."""
    _baseline.clear()
    _bases.clear()
    _stats.clear()
    for rel in _files(root):
        _baseline[rel] = _hash_now(root, rel)
    return len(_baseline)


def _edit(rel: str, data: Optional[bytes], base: Optional[str]) -> dict:
    e = {"path": rel, "base": base}
    if data is None:
        e["deleted"] = True
    else:
        e["data"] = base64.b64encode(data).decode("ascii")
    return e


def changed_config(root: Path = ROOT) -> str:
    """Every editable file that differs from the bundle, as a JSON list of edits: a changed or
    new file with its content, a removed bundle file as ``deleted``. Each keeps the bundle hash
    its edit was made on."""
    edits = []
    present = set()
    for rel in _files(root):
        present.add(rel)
        h = _hash_now(root, rel)
        if _baseline.get(rel) != h:
            base = _bases.get(rel, _baseline.get(rel))
            edits.append(_edit(rel, (root / rel).read_bytes(), base))
    for rel in sorted(set(_baseline) - present):
        edits.append(_edit(rel, None, _bases.get(rel, _baseline[rel])))
    return json.dumps(edits)


def _parse(edits_json: str) -> List[dict]:
    raw = json.loads(edits_json) if edits_json else []
    if not isinstance(raw, list):
        raise ValueError("edits must be a list")
    return raw


def apply_edits(edits_json: str, root: Path = ROOT) -> str:
    """Write saved edits over the files. Returns JSON: ``applied`` paths, ``conflicts`` (paths
    whose bundle copy changed since the edit was made) and ``skipped`` (paths refused)."""
    applied, conflicts, skipped = [], [], []
    for e in _parse(edits_json):
        try:
            rel = safe_rel(e.get("path") if isinstance(e, dict) else None)
        except EditPathError:
            skipped.append(str(e.get("path") if isinstance(e, dict) else e))
            continue
        base = e.get("base")
        path = root / rel
        if e.get("deleted"):
            if path.is_file():
                path.unlink()
        else:
            try:
                data = base64.b64decode(e.get("data") or "", validate=True)
            except (ValueError, TypeError):
                skipped.append(rel)
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        _bases[rel] = base
        if base != _baseline.get(rel):
            conflicts.append(rel)
        applied.append(rel)
    return json.dumps({"applied": applied, "conflicts": conflicts, "skipped": skipped})


def reload_edits(bundle_zip: str, edits_json: str, root: Path = ROOT) -> str:
    """Make the editable files the bundle's again (from ``bundle_zip``, the zip the page
    unpacked) with ``edits_json`` written over them, as on a fresh load, then drop the
    functools caches that hold rule files read before. Returns ``apply_edits``'s JSON."""
    with zipfile.ZipFile(bundle_zip) as zf:
        shipped = {}
        for info in zf.infolist():
            if info.is_dir():
                continue
            try:
                shipped[safe_rel(info.filename)] = info
            except EditPathError:
                continue
        for rel in _files(root):
            if rel not in shipped:
                (root / rel).unlink()
        for rel, info in shipped.items():
            data = zf.read(info)
            path = root / rel
            if not path.is_file() or path.read_bytes() != data:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
    snapshot_config(root)
    result = apply_edits(edits_json, root)
    try:
        from generators.rule_schema import forget_cached_reads
        forget_cached_reads()
    except ImportError:
        pass
    return result


def export_edits(root: Path = ROOT) -> bytes:
    """The current edits as a zip of repo-relative files. The zip's comment lists each path's
    bundle hash and the deleted paths, so ``import_edits`` can bring them back exactly."""
    edits = json.loads(changed_config(root))
    buf = io.BytesIO()
    meta = {"eq_s3d_edits": 1, "bases": {}, "deleted": []}
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for e in edits:
            meta["bases"][e["path"]] = e["base"]
            if e.get("deleted"):
                meta["deleted"].append(e["path"])
            else:
                zf.writestr(e["path"], base64.b64decode(e["data"]))
        zf.comment = json.dumps(meta).encode("utf-8")
    return buf.getvalue()


def import_edits(zip_bytes: bytes) -> str:
    """The edits in a zip made by ``export_edits`` (or any zip of files under ``rules/`` and
    ``styles/``), as a JSON list of edits. Nothing is written: the worker stores them and the
    page reloads, so they go in through ``apply_edits`` like any saved edit."""
    if hasattr(zip_bytes, "to_bytes"):          # a JS Uint8Array, under Pyodide
        zip_bytes = zip_bytes.to_bytes()
    zf = zipfile.ZipFile(io.BytesIO(bytes(zip_bytes)))
    try:
        meta = json.loads(zf.comment.decode("utf-8")) if zf.comment else {}
    except ValueError:
        meta = {}
    bases = meta.get("bases") if isinstance(meta.get("bases"), dict) else {}
    infos = [i for i in zf.infolist() if not i.is_dir()]
    if len(infos) > MAX_FILES:
        raise ValueError(f"too many files in the zip ({len(infos)}; at most {MAX_FILES})")
    edits = []
    for info in infos:
        rel = safe_rel(info.filename)
        if info.file_size > MAX_FILE_BYTES:
            raise ValueError(f"{rel} is too big ({info.file_size} bytes)")
        edits.append(_edit(rel, zf.read(info), _base_for(rel, bases)))
    for rel in meta.get("deleted") or []:
        rel = safe_rel(rel)
        edits.append(_edit(rel, None, _base_for(rel, bases)))
    return json.dumps(edits)


def _base_for(rel: str, bases: dict) -> Optional[str]:
    """The bundle hash an imported file was edited on: the zip's own record, or (a plain zip
    of files) the bundle this page runs, so it isn't reported as made on an older version."""
    base = bases.get(rel)
    return base if isinstance(base, str) else _baseline.get(rel)
