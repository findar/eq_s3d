"""
server/browser.py
-----------------
Run the FastAPI app (``server/app.py``) inside the browser, under Pyodide.

The GitHub Pages build (``scripts/build_pages.py``, ``web/src/browser/``) ships this
repository's Python to the page, where a web worker loads it into Pyodide and answers the
viewer's ``/api/...`` requests by calling the same ASGI app the local server runs. Nothing is
ported: the routes, the planner and the generators are the ones in this tree.

Pyodide has no threads and no subprocesses, so before ``server.app`` is imported this module:

- runs ``anyio.to_thread.run_sync`` inline, which is how FastAPI runs a plain ``def`` route
  and how Starlette reads a ``FileResponse``;
- runs a ``threading.Thread`` inline when it is started (the room view's warm-ups), so a later
  ``join`` or ``is_alive`` sees a finished thread;
- answers the server's ``git`` calls from ``build.json`` (the commit the page was built from),
  so ``/api/version`` names that commit instead of "unknown";
- lets ``np.repeat``, ``np.bincount``, ``np.unravel_index`` and ``ufunc.reduceat`` take int64
  arrays, which numpy refuses on WebAssembly's 32-bit ``intp`` (``patch_numpy_intp``).

A visitor's saved edits to ``rules/`` and ``styles/`` are kept by ``server/browser_edits.py``.

``handle`` takes one request and returns its status, headers and body. It is also importable
under CPython, which is how ``tests/test_browser_bridge.py`` checks it without a browser.
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlsplit

logger = logging.getLogger("eq_s3d.browser")

ROOT = Path(__file__).resolve().parent.parent
BUILD_JSON = ROOT / "build.json"

_app: Any = None


# ---------------------------------------------------------------------------
# Runtime patches (no threads, no subprocesses)
# ---------------------------------------------------------------------------

async def _run_sync_inline(func, *args, abandon_on_cancel=False, cancellable=None,
                           limiter=None):
    """``anyio.to_thread.run_sync`` without a thread: call ``func`` here and now."""
    return func(*args)


_thread_join = threading.Thread.join
_thread_is_alive = threading.Thread.is_alive


def _thread_start_inline(self: threading.Thread) -> None:
    """Run the thread's target at once, on this thread; a failure is logged, as a thread's
    would be, and never reaches the caller."""
    self._eq_inline = True  # type: ignore[attr-defined]
    try:
        self.run()
    except Exception:  # noqa: BLE001 - a thread's error never reaches whoever started it
        logger.exception("background task %s failed", self.name)


def _thread_join_inline(self: threading.Thread, timeout: Optional[float] = None) -> None:
    if getattr(self, "_eq_inline", False):
        return None
    return _thread_join(self, timeout)


def _thread_is_alive_inline(self: threading.Thread) -> bool:
    if getattr(self, "_eq_inline", False):
        return False
    return _thread_is_alive(self)


def _build_info() -> dict:
    try:
        return json.loads(BUILD_JSON.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _git_from_build_json(args, *_a, **_kw):
    """``subprocess.run(["git", ...])`` answered from ``build.json``; anything else fails as a
    missing program would."""
    if not (isinstance(args, (list, tuple)) and args and args[0] == "git"):
        raise FileNotFoundError("no subprocesses in the browser")
    info = _build_info()
    rest = list(args[1:])
    if rest == ["rev-parse", "HEAD"]:
        out = info.get("commit", "")
    elif rest == ["rev-parse", "--abbrev-ref", "HEAD"]:
        out = info.get("branch", "")
    else:
        out = ""
    return subprocess.CompletedProcess(args, 0 if out or rest[:1] == ["status"] else 1,
                                       stdout=out, stderr="")


def _as_intp(x):
    """An integer array as numpy's index type (``intp``); anything else as given."""
    import numpy as np
    a = np.asarray(x)
    if a.dtype.kind in "iu" and a.dtype != np.intp:
        return a.astype(np.intp)
    return x


def patch_numpy_intp(force: bool = False) -> None:
    """On a 32-bit runtime (Pyodide's WebAssembly), let ``np.repeat``, ``np.bincount``,
    ``np.unravel_index`` and ``ufunc.reduceat`` take int64 counts and indices.

    numpy casts those arguments to ``intp`` with the "safe" rule, and ``intp`` is int32 there,
    so an int64 array (which the generators build on purpose, for keys that outgrow int32) is
    refused with "Cannot cast array data from dtype('int64') to dtype('int32')". On a 64-bit
    machine ``intp`` is int64 and nothing changes (``force`` wraps them anyway, for a test)."""
    import functools
    import numpy as np
    if getattr(np, "_eq_intp_patched", False) or (np.dtype(np.intp).itemsize >= 8 and not force):
        return
    repeat, bincount, unravel_index = np.repeat, np.bincount, np.unravel_index

    @functools.wraps(repeat)
    def _repeat(a, repeats, axis=None):
        return repeat(a, _as_intp(repeats), axis=axis)

    @functools.wraps(bincount)
    def _bincount(x, weights=None, minlength=0):
        return bincount(_as_intp(x), weights, minlength=minlength)

    @functools.wraps(unravel_index)
    def _unravel_index(indices, shape, order="C"):
        return unravel_index(_as_intp(indices), shape, order=order)

    np.repeat, np.bincount, np.unravel_index = _repeat, _bincount, _unravel_index
    # ``ufunc.reduceat`` casts its indices the same way, and a ufunc's methods can't be
    # replaced, so the ufuncs the generators call it on are swapped for a thin stand-in.
    for name in ("add", "minimum", "maximum", "fmin", "fmax", "logical_and", "logical_or"):
        setattr(np, name, _IntpUfunc(getattr(np, name)))
    np._eq_intp_patched = True


class _IntpUfunc:
    """A numpy ufunc whose ``reduceat`` takes int64 indices on a 32-bit runtime; every other
    use (calling it, ``reduce``, ``at``, ``accumulate``, attributes) goes to the ufunc."""

    def __init__(self, ufunc):
        self._ufunc = ufunc
        self.__name__ = ufunc.__name__
        self.__doc__ = ufunc.__doc__

    def __call__(self, *args, **kwargs):
        return self._ufunc(*args, **kwargs)

    def reduceat(self, array, indices, *args, **kwargs):
        return self._ufunc.reduceat(array, _as_intp(indices), *args, **kwargs)

    def __getattr__(self, name):
        return getattr(self._ufunc, name)

    def __repr__(self):
        return repr(self._ufunc)


def patch_runtime() -> None:
    """Make the runtime safe for ``server.app`` without threads or subprocesses."""
    patch_numpy_intp()
    import anyio.to_thread
    anyio.to_thread.run_sync = _run_sync_inline
    threading.Thread.start = _thread_start_inline
    threading.Thread.join = _thread_join_inline
    threading.Thread.is_alive = _thread_is_alive_inline
    subprocess.run = _git_from_build_json


def load_app():
    """Patch the runtime, import ``server.app`` and return its app (once)."""
    global _app
    if _app is not None:
        return _app
    patch_runtime()
    from server import app as server_app
    from core.paths import OutputRoot
    # What the server's startup (its lifespan) does, minus the room view's warm, which needs
    # an EverQuest install the browser never has.
    tempfile.tempdir = str(OutputRoot(server_app.OUTPUT_DIR).mkdir(".tmp"))
    _app = server_app.app
    return _app


# ---------------------------------------------------------------------------
# One request through the ASGI app
# ---------------------------------------------------------------------------

async def handle(method: str, url: str, headers: Optional[list] = None,
                 body: bytes = b"") -> tuple[int, list[tuple[str, str]], bytes]:
    """Answer one request with the app: ``(status, headers, body)``.

    ``url`` is a path with an optional query (``/api/zones/x/versions?a=1``); a full URL's
    origin is ignored. ``headers`` is a list of ``(name, value)`` pairs."""
    app = load_app()
    # From the page's worker these arrive as JavaScript objects (a Uint8Array, an array).
    if hasattr(body, "to_bytes"):
        body = body.to_bytes()
    if hasattr(headers, "to_py"):
        headers = headers.to_py()
    parts = urlsplit(str(url))
    path = parts.path or "/"
    raw_headers = [(str(k).lower().encode("latin-1"), str(v).encode("latin-1"))
                   for k, v in (headers or [])]
    if body and not any(k == b"content-length" for k, _ in raw_headers):
        raw_headers.append((b"content-length", str(len(body)).encode()))
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": str(method).upper(),
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("utf-8"),
        "query_string": parts.query.encode("latin-1"),
        "root_path": "",
        "headers": raw_headers,
        "client": ("127.0.0.1", 0),
        "server": ("127.0.0.1", 8000),
        "state": {},
    }
    sent_body = False

    async def receive():
        nonlocal sent_body
        if not sent_body:
            sent_body = True
            return {"type": "http.request", "body": bytes(body or b""), "more_body": False}
        return {"type": "http.disconnect"}

    status = 500
    out_headers: list[tuple[str, str]] = []
    chunks: list[bytes] = []

    async def send(message):
        nonlocal status, out_headers
        if message["type"] == "http.response.start":
            status = int(message["status"])
            out_headers = [(k.decode("latin-1"), v.decode("latin-1"))
                           for k, v in message.get("headers", [])]
        elif message["type"] == "http.response.body":
            chunks.append(bytes(message.get("body", b"")))

    try:
        await app(scope, receive, send)
    except Exception as exc:  # noqa: BLE001 - the page gets a 500, as from the server
        logger.exception("request %s %s failed", method, url)
        if not chunks:
            status = 500
            out_headers = [("content-type", "application/json")]
            chunks = [json.dumps({"detail": f"{type(exc).__name__}: {exc}"}).encode()]
    return status, out_headers, b"".join(chunks)

