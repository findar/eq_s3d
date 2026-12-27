"""
scripts/check_install.py
------------------------
Proves that an installed copy builds the same zones as the checkout.

It makes an environment in a temporary folder, installs the checkout into it (from a copy of
its files, so no ``build/`` is left behind or picked up), and runs the installed ``eq-s3d``
command from an empty folder with ``EQ_PATH`` and ``PYTHONPATH`` unset: a small dungeon,
wilderness and city at pinned seeds, each with ``--gltf``. It also checks that the licence and
the credits came with the package. Then it builds the same three from
the checkout and compares the files. One line for each check; exit 1 on any failure; what it
made is deleted (the temporary folder goes where ``TMP`` / ``TEMP`` point).

Usage::

    python scripts/check_install.py               # pip takes the libraries from the network
    python scripts/check_install.py --offline     # nothing is downloaded

``--offline``: the environment sees the system's libraries, and pip installs with no index from
a folder of wheels holding setuptools (``--wheels``). It needs setuptools 77.0.3 or later, as
``pyproject.toml`` says; the default, Python's own ``Lib/test/wheeldata``, holds an older one,
so name a folder that has a newer wheel. The system's libraries stand in for the declared ones,
so only the run without ``--offline`` (``.github/workflows/install.yml``) proves the dependency
list.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
#: Our own limit, so that nothing slips into the package by accident. It was 28 MB before the
#: painted liquids (S-500 task 17) and is 38 with them: each is a loop of 8 or 16 pictures.
MAX_WHEEL_MB = 45.0
#: The top-level names of the installed modules; ``server`` and ``scripts`` are not installed.
OURS = ("main", "ai", "analyzer", "core", "exporters", "generators", "packs", "scene", "rules",
        "styles", "assets", "server", "scripts")
NOT_COPIED = ("docs/", "tests/", "web/")
#: What ``pyproject.toml``'s ``license-files`` puts beside the installed package's metadata.
LICENCE_FILES = ("LICENSE", "CREDITS.md")
#: Name (the build's too), zone type and pinned seed.
ZONES = (("dungeon", "dungeon", 3), ("wilderness", "wilderness", 3), ("city", "city", 3))

#: Put in the environment by a ``.pth`` file: every process there writes, as it ends, where
#: each of its modules was loaded from, so the installed command itself can be asked.
RECORDER = """\
import atexit, json, os, sys


def _record():
    out = os.environ.get("CHECK_INSTALL_MODULES")
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump({n: getattr(m, "__file__", None) for n, m in list(sys.modules.items())}, f)


atexit.register(_record)
"""

#: Opens a ``.glb`` with the environment's trimesh and prints its face count.
FACES = """\
import sys, trimesh
scene = trimesh.load(sys.argv[1], force="scene")
print(sum(len(getattr(g, "faces", ())) for g in scene.geometry.values()))
"""


class Checks:
    """One printed line per check, and whether any failed."""

    def __init__(self) -> None:
        self.failed = 0

    def line(self, ok: bool, what: str, why: str = "") -> bool:
        self.failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {what}" + (f": {why}" if why else ""), flush=True)
        return ok


def run(cmd: list, cwd: Path, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def last_line(done: subprocess.CompletedProcess) -> str:
    lines = [s.strip() for s in (done.stdout + "\n" + done.stderr).splitlines() if s.strip()]
    errors = [s for s in lines if "error" in s.lower()]
    return (errors or lines or ["no output"])[-1]


def clean_env() -> dict:
    """This process's environment without anything that would change a build or its imports."""
    env = {k: v for k, v in os.environ.items()
           if k.upper() not in ("EQ_PATH", "PYTHONPATH", "PYTHONHOME")
           and not k.upper().startswith("EQ_S3D_")}
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def checkout_env() -> dict:
    """``clean_env`` for the checkout's builds, which would otherwise read its ``.env``
    (``core/env.py``): an empty value in the environment wins over the file."""
    env = clean_env()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["EQ_PATH"] = ""
    dotenv = ROOT / ".env"
    if dotenv.is_file():
        for raw in dotenv.read_text(encoding="utf-8-sig").splitlines():
            key = raw.partition("=")[0].strip().removeprefix("export ").strip()
            if key.startswith("EQ_"):
                env[key] = ""
    return env


def copy_checkout(to: Path) -> None:
    """The checkout's files, tracked or new, without the ignored ones and without the folders
    that hold nothing to install (most of its files, so most of the copying)."""
    listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                            cwd=ROOT, capture_output=True, check=True).stdout
    for rel in filter(None, listed.decode("utf-8").split("\0")):
        source = ROOT / rel
        if source.is_file() and not rel.startswith(NOT_COPIED):
            (to / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, to / rel)


def install(checks: Checks, tmp: Path, offline: bool, wheels: Path) -> Path | None:
    """Make the environment and install the checkout; its Python, or None on a failure."""
    env_dir, source, dist = tmp / "env", tmp / "src", tmp / "dist"
    env = clean_env()
    made = run([sys.executable, "-m", "venv", *(["--system-site-packages"] if offline else []),
                env_dir], tmp, env)
    if not checks.line(made.returncode == 0, "make an environment",
                       "" if made.returncode == 0 else last_line(made)):
        return None
    python = env_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    copy_checkout(source)
    pip = [python, "-m", "pip", "--disable-pip-version-check", "--no-cache-dir"]
    from_folder = ["--no-index", "--find-links", wheels] if offline else []
    built = run([*pip, "wheel", "--no-deps", *from_folder, "--wheel-dir", dist, source], tmp, env)
    found = sorted(dist.glob("*.whl"))
    if not checks.line(built.returncode == 0 and len(found) == 1, "build the package",
                       "" if found else last_line(built)):
        return None
    mb = found[0].stat().st_size / 1e6
    checks.line(mb < MAX_WHEEL_MB, f"the wheel is under {MAX_WHEEL_MB:g} MB", f"{mb:.1f} MB")
    offline_flags = ["--no-deps", *from_folder] if offline else []
    done = run([*pip, "install", *offline_flags, found[0]], tmp, env)
    if not checks.line(done.returncode == 0, "install it",
                       "" if done.returncode == 0 else last_line(done)):
        return None
    return python


def check_licence_files(checks: Checks, site: Path) -> None:
    """The licence and the credits are in the installed package's ``licenses`` folder."""
    held = {f.name for f in site.glob("eq_s3d-*.dist-info/licenses/*")}
    missing = sorted(set(LICENCE_FILES) - held)
    checks.line(not missing, "installed: the licence and the credits came with the package",
                f"missing {', '.join(missing)}" if missing else ", ".join(LICENCE_FILES))


def build(checks: Checks, label: str, command: list, zone: tuple, cwd: Path, env: dict,
          home: Path) -> Path | None:
    """One zone through ``command``; its build folder, or None on a failure. ``home`` is where
    every module of ours must come from."""
    name, zone_type, seed = zone
    out, record = cwd / "out", cwd / f"{name}-modules.json"
    started = time.monotonic()
    done = run([*command, "generate", name, "--zone-type", zone_type, "--size", "small",
                "--seed", seed, "--gltf", "--output", out],
               cwd, {**env, "CHECK_INSTALL_MODULES": str(record)})
    seconds = time.monotonic() - started
    if not checks.line(done.returncode == 0, f"{label} {name}: the command exits 0",
                       f"{seconds:.0f} s" if done.returncode == 0
                       else f"exit {done.returncode}, {last_line(done)}"):
        return None
    checks.line("Traversability: validated" in done.stdout, f"{label} {name}: passed the walk gate")
    modules = json.loads(record.read_text(encoding="utf-8")) if record.is_file() else {}
    ours = {m: f for m, f in modules.items() if f and m.split(".")[0] in OURS}
    stray = sorted(f"{m} from {f}" for m, f in ours.items()
                   if not Path(f).resolve().is_relative_to(home))
    where = "the installed copy" if label == "installed" else "the checkout"
    checks.line("generators.builder" in ours and not stray,
                f"{label} {name}: every module of ours came from {where}",
                f"{len(stray)} did not, e.g. {stray[0]}" if stray
                else f"{len(ours)} modules" if ours else "no module list was written")
    builds = sorted(out.glob(f"{name}_*/v1"))
    return builds[0] if len(builds) == 1 else None


def compare(checks: Checks, name: str, installed: Path, checkout: Path) -> None:
    """The two builds' files: an ``.eqg`` ends in its write time (4 bytes), a ``.glb`` doesn't."""
    for rel, drop in ((f"{name}.eqg", 4), (f"{name}.glb", 0), (f"gltf/{name}.glb", 0)):
        a, b = installed / rel, checkout / rel
        what = f"{name}: {rel} is the same from both"
        if not (a.is_file() and b.is_file()):
            checks.line(False, what, "a build did not write it")
            continue
        x, y = a.read_bytes(), b.read_bytes()
        checks.line(x[:len(x) - drop] == y[:len(y) - drop], what, f"{len(x)} and {len(y)} bytes")


def check(checks: Checks, tmp: Path, offline: bool, wheels: Path) -> None:
    python = install(checks, tmp, offline, wheels)
    if python is None:
        return
    env = clean_env()
    purelib = run([python, "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
                  tmp, env).stdout.strip()
    site = Path(purelib).resolve()
    check_licence_files(checks, site)
    (site / "_check_install_record.py").write_text(RECORDER, encoding="utf-8")
    (site / "_check_install_record.pth").write_text("import _check_install_record\n",
                                                    encoding="utf-8")
    command = python.parent / ("eq-s3d.exe" if os.name == "nt" else "eq-s3d")
    away, here = tmp / "away", tmp / "checkout"
    away.mkdir()
    here.mkdir()
    for zone in ZONES:
        name = zone[0]
        installed = build(checks, "installed", [command], zone, away, env, site)
        if installed is not None:
            glb = installed / "gltf" / f"{name}.glb"
            opened = run([python, "-c", FACES, glb], away, env)
            faces = int(opened.stdout.strip() or 0) if opened.returncode == 0 else 0
            checks.line(faces > 0, f"installed {name}: the .glb opens in trimesh",
                        f"{faces} faces" if opened.returncode == 0 else last_line(opened))
        checkout = build(checks, "checkout", [python, ROOT / "main.py"], zone, here,
                         checkout_env(), ROOT)
        if installed is not None and checkout is not None:
            compare(checks, name, installed, checkout)
    edit = run([command, "--edit", "zone", "1", "set_decor_level"], away, env)
    said = edit.stderr.strip().splitlines()
    checks.line(edit.returncode == 2 and len(said) == 1 and "server" in said[0],
                "installed --edit exits 2 with one line, as it has no server",
                f"exit {edit.returncode}, {said[-1] if said else 'nothing said'}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check that an installed copy builds what the "
                                                 "checkout builds")
    parser.add_argument("--offline", action="store_true", help="download nothing")
    parser.add_argument("--wheels", type=Path,
                        default=Path(sysconfig.get_path("stdlib")) / "test" / "wheeldata",
                        help="with --offline: the folder of wheels pip installs setuptools "
                             "(77.0.3 or later) from")
    args = parser.parse_args(argv)
    checks = Checks()
    started = time.monotonic()
    tmp = Path(tempfile.mkdtemp(prefix="eq_s3d_install_")).resolve()
    try:
        check(checks, tmp, args.offline, args.wheels.resolve())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    checks.line(not tmp.exists(), "deleted what it made", "" if not tmp.exists() else str(tmp))
    print(f"{'failed: ' + str(checks.failed) + ' check(s)' if checks.failed else 'all passed'} "
          f"in {time.monotonic() - started:.0f} s")
    return 1 if checks.failed else 0


if __name__ == "__main__":
    sys.exit(main())
