"""
tests/conftest.py
-----------------
Shared pytest configuration for the Property_Suite and the rest of the tests.

Two responsibilities (M0 design, "tests/conftest.py"):

1. Hypothesis profiles. Registered at import time, before the Hypothesis
   plugin's ``pytest_configure`` applies ``--hypothesis-profile``, so that
   ``default`` is active for the Default_Run and ``thorough`` is available via
   ``--hypothesis-profile thorough``. ``default`` uses ``derandomize=True`` and
   ``database=None`` so two runs on the same commit evaluate the same examples
   with no replay of a saved failure. In a run with parallel workers no profile
   has a per-example deadline or Hypothesis's "too slow" health check: there
   both time the other workers as much as the test.

2. Fixtures for the no-API / no-network properties (P16): ``no_api_keys`` and
   ``no_network``.

3. ``shared_results``: results the gate sweeps share across xdist workers
   (world-sockets task 13), on disk under the session's temp root.

4. The build log (``EQ_S3D_BUILD_LOG``, shared-builds task 1).

5. ``@pytest.mark.spread``: sweep pieces dealt to the head of every xdist
   worker's first batch (site-band-split task 1).

6. One pool of constants for the random draws, so a random-draw test draws
   the same cases whatever else its process has loaded (S-492-Req-5).

7. ``--part <k>/<n>``: the test files of one of n parts, dealt by their
   recorded seconds, so n machines share the suite (S-492-Req-3).
"""

from __future__ import annotations

import os

# The suite tests the shipped themes. The list of themes is built from the theme files when
# ``ai/schema.py`` loads, and a folder named in ``EQ_S3D_THEMES`` adds its themes to it, so a
# setting left in the caller's shell would change what every test sees. Dropped here, before
# anything of ours is imported (a fixture would run too late: test modules import first). Every
# worker of a parallel run loads this file. A test that needs the setting sets it itself.
os.environ.pop("EQ_S3D_THEMES", None)

import argparse
import hashlib
import importlib
import inspect
import json
import os
import pickle
import socket
import statistics
import tempfile
import time
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from typing import Callable, Hashable, List, Sequence

import pytest
from hypothesis import HealthCheck, settings
from hypothesis.internal.conjecture import providers
from hypothesis.internal.constants_ast import Constants, constants_from_module
from hypothesis.internal.floats import float_to_int
from sortedcontainers import SortedSet

# ---------------------------------------------------------------------------
# 1. Hypothesis profiles (registered at import, before profile selection)
# ---------------------------------------------------------------------------

# Whether this process is one of several parallel workers. How long an example or a draw takes
# then depends on what runs beside it, so nothing is failed for it (S-492-Req-1).
_PARALLEL = "PYTEST_XDIST_WORKER" in os.environ
#: The health checks every profile leaves out.
_UNCHECKED = [HealthCheck.too_slow] if _PARALLEL else []

settings.register_profile(
    "default",
    max_examples=100,
    derandomize=True,
    database=None,
    deadline=None if _PARALLEL else 200,
    suppress_health_check=_UNCHECKED,
)
settings.register_profile(
    "thorough",
    max_examples=500,
    derandomize=False,
    deadline=None,
    suppress_health_check=_UNCHECKED,
)  # default DirectoryBasedExampleDatabase
# The quick tier (``-m "not slow and not gate" --hypothesis-profile quick``):
# ``default`` at a quarter of the examples, so ``scaled(n)`` runs n/4.
settings.register_profile("quick", parent=settings.get_profile("default"), max_examples=25)
settings.load_profile("default")


# ---------------------------------------------------------------------------
# 2. Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _restore_tempdir():
    """`main.main(["generate", ...])` points the process-wide
    `tempfile.tempdir` at its output's `.tmp`, which a test's `tmp_path`
    deletes later; every later test on that worker then fails in scipy's temp
    files with FileNotFoundError. Put it back after each test."""
    import tempfile
    saved = tempfile.tempdir
    yield
    tempfile.tempdir = saved


# API-key environment variables the no_api_keys fixture clears.
_API_ENV_VARS = (
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "STABILITY_API_KEY",
    "EQ_S3D_TEXTURE_PROVIDER",
)


@pytest.fixture
def no_api_keys(monkeypatch):
    """Guarantee the no-API default selection path.

    Deletes every API-key / provider-override environment variable and resets
    the forced texture provider to ``None`` so auto-selection runs
    with no key present. Keys are read through ``core.env.env_value`` (``os``
    environment first, then ``.env``); this fixture also points
    ``core.env.DOTENV_PATH`` at a missing file so a developer's real ``.env``
    can never leak a key into a test asserting no-key behaviour.
    """
    import core.env
    import generators.textures.factory as texture_factory

    for name in _API_ENV_VARS:
        monkeypatch.delenv(name, raising=False)

    # Neutralise the project .env: point the reader at a path that does not
    # exist, so dotenv_values() returns an empty mapping.
    monkeypatch.setattr(core.env, "DOTENV_PATH", core.env.DOTENV_PATH.parent / ".env.nonexistent-for-tests")

    texture_factory.set_provider(None)
    try:
        yield
    finally:
        # Restore auto-select so a forced value can't leak into other tests.
        texture_factory.set_provider(None)


# Loopback host strings that always pass through the network guard.
_LOOPBACK_HOSTS = frozenset({"localhost", "::1", "ip6-localhost"})


def _host_of(address):
    """Extract the host component of a socket address, or None for AF_UNIX /
    unrecognised shapes (which are treated as loopback / pass-through)."""
    if isinstance(address, (str, bytes)):
        # AF_UNIX path — not a network target.
        return None
    if isinstance(address, (tuple, list)) and address:
        return address[0]
    return None


def _is_loopback(address) -> bool:
    """True if the address is loopback or a non-network (AF_UNIX) target.

    Loopback is 127.0.0.0/8, ``::1`` and the localhost host strings. On Windows
    ``socket.socketpair()`` connects over loopback, and the anyio portal
    TestClient starts creates one, so these must pass through (finding 4).
    """
    host = _host_of(address)
    if host is None:
        # AF_UNIX or an unrecognised shape — not a reachable network target.
        return True
    host = str(host)
    if host in _LOOPBACK_HOSTS:
        return True
    if host.startswith("127."):
        return True
    if host == "::1":
        return True
    # IPv4-mapped loopback, e.g. "::ffff:127.0.0.1".
    if host.lower().startswith("::ffff:127."):
        return True
    return False


@pytest.fixture
def no_network(monkeypatch):
    """Block every non-loopback network operation and record the attempt.

    Patches ``socket.socket.connect``, ``socket.socket.connect_ex``,
    ``socket.socket.bind`` and ``socket.getaddrinfo``. Loopback
    (127.0.0.0/8, ``::1``, ``localhost``) and AF_UNIX pass through to the real
    implementation; anything else is appended to the yielded ``attempts`` list
    and raises ``OSError``. ``bind`` records non-loopback binds the same way, so
    Req 8.3 / 8.4 can assert that no foreign listener opens. Tests assert
    ``attempts == []``.
    """
    attempts: list = []

    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex
    real_bind = socket.socket.bind
    real_getaddrinfo = socket.getaddrinfo

    def guarded_connect(self, address, *args, **kwargs):
        if _is_loopback(address):
            return real_connect(self, address, *args, **kwargs)
        attempts.append(("connect", address))
        raise OSError("no_network: blocked connect to %r" % (address,))

    def guarded_connect_ex(self, address, *args, **kwargs):
        if _is_loopback(address):
            return real_connect_ex(self, address, *args, **kwargs)
        attempts.append(("connect_ex", address))
        raise OSError("no_network: blocked connect_ex to %r" % (address,))

    def guarded_bind(self, address, *args, **kwargs):
        if _is_loopback(address):
            return real_bind(self, address, *args, **kwargs)
        attempts.append(("bind", address))
        raise OSError("no_network: blocked bind to %r" % (address,))

    def guarded_getaddrinfo(host, *args, **kwargs):
        if host is None or _is_loopback((host, None)):
            return real_getaddrinfo(host, *args, **kwargs)
        attempts.append(("getaddrinfo", host))
        raise OSError("no_network: blocked getaddrinfo for %r" % (host,))

    monkeypatch.setattr(socket.socket, "connect", guarded_connect)
    monkeypatch.setattr(socket.socket, "connect_ex", guarded_connect_ex)
    monkeypatch.setattr(socket.socket, "bind", guarded_bind)
    monkeypatch.setattr(socket, "getaddrinfo", guarded_getaddrinfo)

    yield attempts


# ---------------------------------------------------------------------------
# 3. Results shared across xdist workers (world-sockets task 13)
# ---------------------------------------------------------------------------

class SharedResults:
    """A memo every worker of one pytest session shares, ON DISK.

    xdist workers are separate processes, so a session fixture's memory is per
    worker: two sweep tests needing the same build on two workers would each
    make it. Here a result lives in a pickle under the session's temp root
    (``pytest-N/shared-results``, new each session, so a code change between
    runs can never be read back stale).

    ``get_many(keys, compute)`` claims each key it can (an ``O_EXCL`` lock file)
    and computes it, skips a key another worker is computing, then waits for
    those. A sweep split into many small tests is so made by every worker that
    picks one up, and the test that compares the sweep's rates reads what they
    made (and makes what nobody has started). A claimant always computes before
    it waits, so two workers never wait on each other. A claimant that fails
    drops its lock and re-raises; a waiter then claims the key and computes it
    (its own failure shows in its own test).

    Readers can't change a shared result: every read unpickles a fresh copy, and
    the claimant hands its caller an unpickled copy too.
    """

    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _paths(self, key: Hashable):
        h = hashlib.sha1(repr(key).encode("utf-8")).hexdigest()[:24]
        return self.root / f"{h}.pkl", self.root / f"{h}.lock"

    @staticmethod
    def _load(path: Path):
        return pickle.loads(path.read_bytes())

    def _claim(self, lock: Path) -> bool:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            return True
        except FileExistsError:
            return False

    def _compute(self, key, compute, res: Path, lock: Path):
        try:
            data = pickle.dumps(compute(key))
        except BaseException:
            lock.unlink(missing_ok=True)
            raise
        tmp = res.with_name(f"{res.name}.{os.getpid()}.tmp")
        tmp.write_bytes(data)
        os.replace(tmp, res)
        return pickle.loads(data)

    def get_many(self, keys: Sequence[Hashable], compute: Callable, *,
                 timeout_s: float = 3600.0) -> List:
        out, waiting = {}, []
        for key in dict.fromkeys(keys):
            res, lock = self._paths(key)
            if res.exists():
                out[key] = self._load(res)
            elif self._claim(lock):
                out[key] = self._compute(key, compute, res, lock)
            else:
                waiting.append(key)
        for key in waiting:
            res, lock = self._paths(key)
            start = time.monotonic()
            while not res.exists():
                if not lock.exists() or time.monotonic() - start > timeout_s:
                    # The claimant failed (or hung): make it here.
                    if not lock.exists() and not self._claim(lock):
                        continue
                    out[key] = self._compute(key, compute, res, lock)
                    break
                time.sleep(0.25)
            else:
                out[key] = self._load(res)
        return [out[k] for k in keys]

    def get(self, key: Hashable, compute: Callable):
        return self.get_many([key], compute)[0]


@pytest.fixture(scope="session")
def shared_results(tmp_path_factory) -> SharedResults:
    """The session's :class:`SharedResults`. Under xdist each worker's basetemp
    is ``pytest-N/popen-gwK``; their parent is the one session root they share."""
    base = tmp_path_factory.getbasetemp()
    root = base.parent if os.environ.get("PYTEST_XDIST_WORKER") else base
    return SharedResults(root / "shared-results")


# ---------------------------------------------------------------------------
# 4. The build log (shared-builds task 1): EQ_S3D_BUILD_LOG=<folder>
# ---------------------------------------------------------------------------

def _install_build_log(folder: Path) -> None:
    """Log every ``ZoneBuilder.build``, ``generate_validated`` and ``plan_to_spec`` call this
    process makes, one JSON line each, to ``<folder>/<worker>.jsonl``: the test
    running, a key for what decides the output, and the wall time.
    ``scripts/build_log_report.py`` counts the repeats. A build's key is the
    spec's repr (taken before the build, which writes texel densities into it)
    with its options; a ``generate_validated`` call's key is the keys of the
    builds it made with its options, so two calls with one key built one zone.
    Builds in a subprocess (the CLI run as a script) are not seen."""
    import dataclasses
    import json
    import threading

    import generators.builder as builder
    import generators.pipeline as pipeline

    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{os.environ.get('PYTEST_XDIST_WORKER', 'main')}-{os.getpid()}.jsonl"
    local = threading.local()

    def write(row: dict) -> None:
        row["test"] = os.environ.get("PYTEST_CURRENT_TEST", "").rsplit(" (", 1)[0]
        with out.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def digest(text: str) -> str:
        return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]

    def plain(value):
        # Every field, never a repr (``ZoneSpec.__repr__`` is a summary, and a
        # numpy repr elides).
        if hasattr(value, "tolist"):
            return value.tolist()
        if isinstance(value, (set, frozenset)):
            return sorted(map(repr, value))
        return repr(value)

    def spec_text(spec, opts) -> str:
        return json.dumps([dataclasses.asdict(spec), opts], sort_keys=True, default=plain)

    real_build = builder.ZoneBuilder.build

    def build(self, output_dir="output", write_glb=True, ter_version=2, saved=None):
        opts = (write_glb, ter_version, saved is not None)
        key = digest(spec_text(self.spec, opts))
        # The same zone under another name (the name only names files, unless
        # the spec has no seed).
        alias = (digest(spec_text(dataclasses.replace(self.spec, name=""), opts))
                 if self.spec.seed is not None else key)
        start = time.perf_counter()
        try:
            return real_build(self, output_dir, write_glb, ter_version, saved)
        finally:
            seconds = time.perf_counter() - start
            stack = getattr(local, "calls", None)
            if stack:
                stack[-1].append(alias)
            write({"kind": "build", "key": key, "alias": alias, "s": round(seconds, 3),
                   "nested": bool(stack)})

    real_gv = pipeline.generate_validated

    def generate_validated(spec_factory, **kw):
        stack = local.__dict__.setdefault("calls", [])
        stack.append([])
        start = time.perf_counter()
        try:
            return real_gv(spec_factory, **kw)
        finally:
            seconds = time.perf_counter() - start
            keys = stack.pop()
            opts = {k: kw.get(k) for k in ("write_glb", "ter_version", "max_attempts",
                                            "gated_zone_types", "validate_enabled",
                                            "verticality", "quality_bands", "mode")}
            write({"kind": "validated", "key": digest(repr((keys, sorted(opts.items(), key=str)))),
                   "s": round(seconds, 3), "builds": len(keys)})

    import ai.expand as expand

    real_pts = expand.plan_to_spec

    def plan_to_spec(plan, seed=None, edges=None, trees=None, trees_source="cli",
                     sites_source=None, warnings=None):
        # A spec draw (the layout alone, no mesh): the sweeps' main cost. Its key
        # is the plan without its name, so two sweeps' draws of one zone meet.
        stack = getattr(local, "calls", None)
        fields = dataclasses.asdict(plan)
        fields.pop("name", None)
        key = digest(json.dumps([fields, seed, edges, trees, trees_source, sites_source],
                                sort_keys=True, default=plain))
        start = time.perf_counter()
        try:
            return real_pts(plan, seed, edges, trees, trees_source, sites_source, warnings)
        finally:
            write({"kind": "spec", "key": key, "s": round(time.perf_counter() - start, 3),
                   "nested": bool(stack)})

    builder.ZoneBuilder.build = build
    pipeline.generate_validated = generate_validated
    expand.plan_to_spec = plan_to_spec
    # Modules that imported the name before this ran keep the real one; point
    # them at the logged one too.
    import sys
    for mod in list(sys.modules.values()):
        if mod is not pipeline and getattr(mod, "generate_validated", None) is real_gv:
            mod.generate_validated = generate_validated
        if mod is not expand and getattr(mod, "plan_to_spec", None) is real_pts:
            mod.plan_to_spec = plan_to_spec


def pytest_xdist_auto_num_workers(config):
    """``-n auto`` leaves a fifth of the machine free (the user, 2026-12-09:
    "allow me to have at least 20% of the cpu so i can reliably test"), so
    the look server and browser stay smooth during a run: 9 workers of 12."""
    return max(1, int((os.cpu_count() or 1) * 0.8))


def _below_normal_priority() -> None:
    """Run the test process (and so each xdist worker) below normal
    priority, so a look in the browser always comes first."""
    if os.name != "nt":
        return
    import ctypes
    BELOW_NORMAL_PRIORITY_CLASS = 0x4000
    kernel32 = ctypes.windll.kernel32
    kernel32.SetPriorityClass(kernel32.GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS)


def pytest_configure(config):
    _below_normal_priority()
    config.addinivalue_line(
        "markers", "spread: a sweep piece run first on every xdist worker (section 5)")
    folder = os.environ.get("EQ_S3D_BUILD_LOG")
    if folder:
        _install_build_log(Path(folder))


def gated_key(fields: dict, seed: int, max_attempts: int, timeout_s: float) -> tuple:
    """The :func:`gated_attempts` key for a plan of ``fields`` (``ZonePlan``
    keywords, no name) on sweep seed ``seed``. The plan is every field of the
    validated ``ZonePlan`` but its name, so two sweeps asking for one zone in
    different words (the vertical sweep's ``moderate``, the graph sweep's
    default) meet on one key, so one build."""
    from ai.schema import ZonePlan
    d = asdict(ZonePlan(name="sweep", **fields).validate())
    d.pop("name")
    plan = tuple(sorted((k, tuple(v) if isinstance(v, list) else v) for k, v in d.items()))
    return ("gated", plan, seed, max_attempts, timeout_s)


def gated_attempts(key: tuple) -> object:
    """``("gated", plan fields, seed, max_attempts, timeout_s)`` -> the pipeline's
    build -> gate -> retry loop on ``random.Random(seed)``: the attempts it took,
    or None when the budget ran out. Every sweep builds through this, so a zone
    two sweeps share is built once. The build goes in a temporary folder.

    The quality Draws judge the plan's own verticality, as the CLI and the Server
    pass it (``main.py``, ``request["plan"]``). Left out, the meter judged every plan
    by ``moderate``'s bands, so a ``flat`` plan failed every Draw (32 plans drawn and
    measured) and built the lowest score."""
    import random

    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.pipeline import GenerationFailed, generate_validated

    _tag, fields, seed, max_attempts, timeout_s = key
    plan = ZonePlan(name="sweep", **{k: list(v) if isinstance(v, tuple) else v
                                     for k, v in fields}).validate()
    with tempfile.TemporaryDirectory(prefix="sweep", ignore_cleanup_errors=True) as tmp:
        try:
            vb = generate_validated(lambda s: plan_to_spec(plan, seed=s),
                                    zone_type=plan.zone_type, zone_id=plan.name,
                                    output_dir=Path(tmp), write_glb=False,
                                    rng=random.Random(seed), failure_log=None,
                                    max_attempts=max_attempts, timeout_s=timeout_s,
                                    verticality=plan.verticality)
        except GenerationFailed:
            return None
    assert vb.validated
    return vb.attempts


# ---------------------------------------------------------------------------
# 5. Sweep pieces first on every worker (site-band-split task 1)
# ---------------------------------------------------------------------------

def _worker_blocks(n: int, workers: int) -> List[int]:
    """The sizes of the first batches ``--dist worksteal`` sends: each worker in
    turn takes ``len(pending) // workers_left`` of the collection, in order."""
    sizes, left = [], n
    for i in range(workers):
        sizes.append(left // (workers - i))
        left -= sizes[-1]
    return sizes


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    """Put ``@pytest.mark.spread`` tests at the head of every worker's first
    batch, dealt round-robin; nothing else moves relative to anything else.

    A sweep split into piece tests (each builds a few zones on
    ``shared_results``) and a collector that reads them all only spreads if the
    pieces run early on many workers. In collection order a file's pieces sit
    in one worker's batch, and worksteal hands the batch's TAIL (the collector)
    to the first idle worker: the collector then builds most of the sweep
    serially while the pieces wait their turn (step 141). Each head goes in at
    the first module boundary at or after its batch's start, so no module is
    split and no module or class fixture is set up twice. Runs after ``-m`` and
    ``-k`` deselect, on every worker the same; a no-op without xdist."""
    workers = int(getattr(config, "workerinput", {}).get("workercount", 0))
    spread = [it for it in items if it.get_closest_marker("spread")]
    if workers < 2 or not spread:
        return
    rest = [it for it in items if not it.get_closest_marker("spread")]
    heads = [spread[i::workers] for i in range(workers)]
    starts, at = [], 0
    for size in _worker_blocks(len(items), workers):
        starts.append(at)
        at += size
    out, block = [], 0
    for k, it in enumerate(rest):
        boundary = k == 0 or it.module is not rest[k - 1].module
        while boundary and block < workers and len(out) >= starts[block]:
            out += heads[block]
            block += 1
        out.append(it)
    for h in heads[block:]:
        out += h
    items[:] = out


# ---------------------------------------------------------------------------
# 6. The same draws in every process (S-492-Req-5)
# ---------------------------------------------------------------------------

# Hypothesis mixes into its draws the constants written in every module of ours
# that the process has loaded so far, whatever ``derandomize`` says, so a test
# drew other cases in a full run than alone. Here the pool is made of all the
# product's modules instead, and stays that whatever is loaded later.

_ROOT = Path(__file__).resolve().parent.parent
#: The packages whose modules are the product.
_PRODUCT = ("core", "scene", "exporters", "analyzer", "generators", "ai", "server")


def _product_modules() -> List[str]:
    """The dotted name of every module in the product's packages, in order."""
    names = []
    for package in _PRODUCT:
        for path in sorted((_ROOT / package).rglob("*.py")):
            parts = path.relative_to(_ROOT).with_suffix("").parts
            if parts[-1] == "__init__":
                parts = parts[:-1]
            names.append(".".join(parts))
    return names


@lru_cache(maxsize=None)
def _product_constants() -> Constants:
    """The pool of constants of every product module, made on the first call
    (about 9 s). Its sets are sorted, so each process draws from it in one
    order."""
    found = Constants(integers=SortedSet(), floats=SortedSet(key=float_to_int),
                      bytes=SortedSet(), strings=SortedSet())
    for name in _product_modules():
        of_module = constants_from_module(importlib.import_module(name))
        for kind in ("integer", "float", "bytes", "string"):
            found.set_for_type(kind).update(of_module.set_for_type(kind))
    providers.CONSTANTS_CACHE.cache.clear()     # it holds picks from another pool
    return found


# A version of Hypothesis without this function is left as it is, and
# ``tests/test_same_draws.py`` says so.
if hasattr(providers, "_get_local_constants"):
    providers._get_local_constants = _product_constants


def _draws_at_random(item) -> bool:
    """Whether the test is a Hypothesis test, or calls ``@given`` inside."""
    if item.get_closest_marker("hypothesis"):
        return True
    function = getattr(item, "function", None)
    return function is not None and "@given(" in inspect.getsource(function)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    """Make the pool before a random-draw test's fixtures run. Made during a
    draw, its seconds would count against the draw ("too slow"), and a module
    first imported there would keep whatever the test had patched."""
    if _draws_at_random(item):
        _product_constants()


# ---------------------------------------------------------------------------
# 7. One part of the suite (S-492-Req-3): --part <k>/<n>
# ---------------------------------------------------------------------------

#: Each test file's seconds in a full run, written by ``scripts/tier.py parts``.
PARTS_FILE = _ROOT / "tests" / "parts.json"


def all_test_files() -> List[str]:
    """Every test file as ``tests/.../test_x.py``, in the same order on every machine."""
    tests = _ROOT / "tests"
    found = {*tests.rglob("test_*.py"), *tests.rglob("*_test.py")}
    return sorted(path.relative_to(_ROOT).as_posix() for path in found)


def recorded_seconds() -> dict:
    """``parts.json``: each recorded test file's seconds."""
    return json.loads(PARTS_FILE.read_text(encoding="utf-8"))


def deal(files: Sequence[str], seconds: dict, parts: int) -> List[List[str]]:
    """The files dealt into ``parts`` lists: longest first, each to the part with
    the fewest seconds so far (the earliest of equals). A file with no record
    counts as the middle value of the records."""
    middle = statistics.median(seconds.values()) if seconds else 1.0
    cost = {name: seconds.get(name, middle) for name in files}
    dealt: List[List[str]] = [[] for _ in range(parts)]
    totals = [0.0] * parts
    for name in sorted(files, key=lambda name: (-cost[name], name)):
        lightest = totals.index(min(totals))
        dealt[lightest].append(name)
        totals[lightest] += cost[name]
    return dealt


def part_of(word: str) -> tuple:
    """``"3/8"`` as ``(3, 8)``: the third of eight parts."""
    k, _, n = word.partition("/")
    if not (k.isdigit() and n.isdigit() and 1 <= int(k) <= int(n)):
        raise argparse.ArgumentTypeError(f"{word!r} is not <k>/<n> with 1 <= k <= n")
    return int(k), int(n)


@lru_cache(maxsize=None)
def _files_left_out(k: int, n: int) -> frozenset:
    """The test files that are not in part k of n."""
    files = all_test_files()
    return frozenset(files) - set(deal(files, recorded_seconds(), n)[k - 1])


def pytest_addoption(parser):
    parser.addoption("--part", type=part_of, metavar="K/N",
                     help="run only the test files of part K of N (tests/parts.json)")


def pytest_ignore_collect(collection_path, config):
    """Under ``--part``, leave out the other parts' test files, unimported."""
    part = config.getoption("part", default=None)
    if part is None or not collection_path.is_relative_to(_ROOT):
        return None
    name = collection_path.relative_to(_ROOT).as_posix()
    return True if name in _files_left_out(*part) else None
