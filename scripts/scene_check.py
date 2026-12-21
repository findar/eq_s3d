"""
scripts/scene_check.py
----------------------
Whether an EverQuest archive can be written from the neutral scene alone (step 463 task 2). It
builds the equivalence corpus's cases (``scripts/equiv.py``) and, each time a build is about to
write its ``.eqg``, converts what the build holds to a scene, saves it, loads it back, writes the
archive from that and compares it with the build's own, entry by entry and then whole, less the
write time it ends with. Each case is also compared with its record in the corpus: the build goes
on after the conversion, so a converter that changed what it reads shows there.

    python scripts/heavy.py run -- python scripts/scene_check.py     # the full list
    python scripts/scene_check.py --fast
    python scripts/scene_check.py city_small tint_lava

Exits 1 on a difference, naming the case and the entry; 2 when it can't run. No build calls the
converter yet, so this watches one by wrapping the builder's own calls. Once builds write through
the exporter (task 3) ``equiv.py`` proves the same and this script goes.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import multiprocessing
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Tuple
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import equiv  # noqa: E402

#: What each step of the round trip took, over a build's archives.
STEPS = ("convert", "save", "load", "export")


def compare(old, new) -> List[str]:
    """One line per difference between two archives' entries, or their containers'."""
    was = {f.name: f.data for f in old.files}
    now = {f.name: f.data for f in new.files}
    lines = [f"{name}: {'missing from' if name in was else 'only in'} the scene's archive"
             for name in sorted(was.keys() ^ now.keys())]
    for name in sorted(was.keys() & now.keys()):
        a, b = was[name], now[name]
        if a != b:
            at = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            lines.append(f"{name}: differs from byte {at} ({len(a)} bytes, the scene's {len(b)})")
    if not lines and old.to_bytes()[:-4] != new.to_bytes()[:-4]:
        lines.append(f"{equiv.WHOLE}: its entries are equal and its container is not")
    return lines


@contextlib.contextmanager
def watching(work: Path) -> Iterator[dict]:
    """While open, every archive a build writes is made again from its scene. Yields what was
    found: ``archives`` counted, ``problems`` named, and the ``seconds`` of each step."""
    from core.eqg import EqgZone
    from exporters import eq
    from generators import builder, door_model, to_scene
    from scene import load, save

    found: dict = {"archives": 0, "problems": [], "seconds": dict.fromkeys(STEPS, 0.0)}
    held: dict = {}

    def keep(name, call):
        """``call``, its answer kept for the write that follows."""
        def kept(*args, **kwargs):
            held[name] = call(*args, **kwargs)
            return held[name]
        return kept

    place = builder.ZoneBuilder._build_zon

    def place_kept(self, ter_filename, veg=None, sites=None, decor=None, ladders=None):
        held.update(spec=self.spec, trees=veg, sites=sites, decor=decor, ladders=ladders)
        return place(self, ter_filename, veg, sites, decor, ladders)

    def again(zone):
        """The archive ``zone`` is about to write, made from its scene."""
        layers = {k: held[k] for k in ("trees", "sites", "decor", "ladders", "doors")}
        # The converter must find the layers' and the loops' pictures itself.
        theirs = {f.lower() for x in layers.values() if x is not None for f in x.textures}
        theirs |= {f for flip in held["flips"].values() for f in flip["files"]}
        own = {f: data for f, data in zone._textures.items() if f not in theirs}
        clock = [time.perf_counter()]
        scene = to_scene.to_scene(held["spec"], zone._terrain, textures=own, flips=held["flips"],
                                  lights=zone._placement.lights, **layers)
        clock.append(time.perf_counter())
        with tempfile.TemporaryDirectory(dir=work) as folder:
            path = Path(folder) / "build.scene"
            save(scene, path)
            clock.append(time.perf_counter())
            back = load(path)
        clock.append(time.perf_counter())
        if back != scene:
            found["problems"].append("the scene: not equal once saved and loaded")
        clock[-1] = time.perf_counter()
        out = eq.archive(back)
        clock.append(time.perf_counter())
        for step, a, b in zip(STEPS, clock, clock[1:]):
            found["seconds"][step] += b - a
        return out

    write = EqgZone.write

    def write_checked(self, *args, **kwargs):
        found["archives"] += 1
        try:
            found["problems"] += compare(self.build_archive(), again(self))
        except Exception as exc:                # noqa: BLE001 - named against the case
            found["problems"].append(f"no archive from the scene: {type(exc).__name__}: {exc}")
        return write(self, *args, **kwargs)

    with mock.patch.object(builder.ZoneBuilder, "_build_zon", place_kept), \
            mock.patch.object(builder, "painted_flips", keep("flips", builder.painted_flips)), \
            mock.patch.object(door_model, "doors_for", keep("doors", door_model.doors_for)), \
            mock.patch.object(EqgZone, "write", write_checked):
        yield found


def run(job: Tuple[equiv.Case, str]) -> dict:
    """Build a case under watch: what ``watching`` found, with the case's difference from its
    record in ``record``."""
    case, work = job
    with watching(Path(work)) as found:
        built = equiv._run_named(job)
    old = equiv.load(case)
    if "error" in built:
        found["problems"].append(f"the build failed: {built['error']}")
    elif not found["archives"]:
        found["problems"].append("it wrote no archive")
    elif old is not None:
        found["record"] = equiv.diff(old, json.loads(json.dumps(built)))
    return found


def check(cases: Sequence[equiv.Case], work: Path, jobs: int = 1) -> int:
    """Check each case and print what was found; 1 on any difference."""
    todo = [(case, str(work)) for case in cases]
    bad: List[str] = []
    archives = 0
    total: Dict[str, float] = dict.fromkeys(STEPS, 0.0)
    with contextlib.ExitStack() as stack:
        results = map(run, todo)
        if jobs > 1:
            pool = stack.enter_context(multiprocessing.get_context("spawn").Pool(
                min(jobs, equiv.MAX_JOBS), maxtasksperchild=4))
            results = pool.imap(run, todo, chunksize=1)
        for case, found in zip(cases, results):
            lines = found["problems"] + [f"against its record: {x}"
                                         for x in found.get("record", ())]
            archives += found["archives"]
            for step in STEPS:
                total[step] += found["seconds"][step]
            print(f"{'DIFFERS' if lines else 'same':8}{case.name:28}{found['archives']} archives, "
                  + ", ".join(f"{s} {t:.2f} s" for s, t in found["seconds"].items()), flush=True)
            for line in lines[:equiv.SHOWN]:
                print(f"    {case.name}: {line}")
            if len(lines) > equiv.SHOWN:
                print(f"    {case.name}: and {len(lines) - equiv.SHOWN} more")
            if lines:
                bad.append(case.name)
    print(f"{len(cases) - len(bad)} of {len(cases)} cases the same, {archives} archives; in all "
          + ", ".join(f"{s} {t:.1f} s" for s, t in total.items()))
    if bad:
        print("DIFFERENT: " + ", ".join(bad))
    return 1 if bad else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[3])
    ap.add_argument("cases", nargs="*", metavar="case", help="these cases only (default: all)")
    ap.add_argument("--fast", action="store_true", help="the corpus's fast list")
    ap.add_argument("--jobs", type=int, default=1,
                    help=f"builds side by side, at most {equiv.MAX_JOBS}")
    ap.add_argument("--out", help="the folder builds go in, each removed once read")
    args = ap.parse_args(argv)
    cases = equiv.choose(args.cases, args.fast)

    from generators.decor.stock import eq_path_from_env
    if eq_path_from_env() is None and any(case.install for case in cases):
        print("scene_check: set EQ_PATH to the EverQuest install: the cases are recorded with "
              "one", file=sys.stderr)
        return 2
    return check(cases, equiv.work_folder(args.out), args.jobs)


if __name__ == "__main__":
    sys.exit(main())
