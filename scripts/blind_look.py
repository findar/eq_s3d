#!/usr/bin/env python3
"""
scripts/blind_look.py
---------------------
The blind look (roadmap step 498): dungeons nobody picked, as shuffled pictures for judges who
know nothing of the project.

    python scripts/heavy.py run -- python scripts/blind_look.py build --name <run>
    python scripts/blind_look.py draw --name <run>

``build`` makes one dungeon a theme in ``output/blind/<run>/zones/``. ``draw`` writes the
judges' pictures to ``output/blind/<run>/judges/`` and what they show to
``output/blind/<run>/key.json``, which the judges never see. One picture of each zone holds a
planted fault, so every look also tests the judges. The same run name gives the same zones and
the same pictures, byte for byte. Stills are ``analyzer.still``'s: no ladders, doors, props or
shadows.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ai.schema import VALID_DUNGEON_THEMES  # noqa: E402
from analyzer import still  # noqa: E402
from generators.zone_spec import ZoneSpec  # noqa: E402

OUTPUT = ROOT / "output" / "blind"
PACK = "painted_all"
JOBS = 4
ROOMS = 16
#: A zone's honest pictures: this many rooms, each from two ends, and this many corridors.
ROOMS_SHOWN, CORRIDORS_SHOWN = 4, 2
PICTURES = 2 * ROOMS_SHOWN + CORRIDORS_SHOWN
#: A planted fault shows over at least this share of its picture, or it tests nobody.
FAULT_SHARE = 0.01
#: A pixel shows a fault when a colour in it moved by more than this (of 255), or, for a missing
#: face, when what is seen there is now this much farther off.
COLOUR_MOVED, DEPTH_MOVED = 24, 2.0
#: Faces this flat are a wall, and this far turned down a roof (the z of the face's normal).
WALL_UPRIGHT, ROOF_DOWN = 0.35, -0.7
#: A planted fault takes the faces this near the one it starts from.
HOLE_RADIUS, STRETCH_RADIUS = 5.0, 14.0
STRETCH = 3.0
#: Another theme's roof picture differs from the zone's by this much in mean colour (0 to 1).
OTHER_COLOUR = 0.1
#: Faces tried in one view before the next view.
SEEDS_A_VIEW = 4


# Building
# ---------------------------------------------------------------------------

def seed_of(run: str, theme: str) -> int:
    """The zone's seed: made from the two names, so nobody picks it."""
    return random.Random(f"{run} {theme}").randint(1, 2**31 - 1)


def build_zone(run: str, theme: str, pack: str) -> Tuple[str, Optional[str]]:
    """Build one theme's zone, replacing what an earlier build of this run left. Returns the
    theme, and why it did not build (None when it did)."""
    folder = OUTPUT / run / "zones" / theme
    shutil.rmtree(folder, ignore_errors=True)
    command = [sys.executable, str(ROOT / "main.py"), "generate", "--zone-type", "dungeon",
               "--layout", "graph", "--rooms", str(ROOMS), "--size", "medium",
               "--dungeon-theme", theme, "--decor", "none", "--seed", str(seed_of(run, theme)),
               "--output", str(folder), *(["--pack", pack] if pack else []), f"blind_{theme}"]
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, errors="replace",
                          creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
    if done.returncode == 0:
        return theme, None
    lines = [line.strip() for line in done.stderr.splitlines() if line.strip()]
    start = next((k for k, line in enumerate(lines) if line.startswith("error:")), -6)
    return theme, f"exit {done.returncode}: " + " | ".join(lines[start:][:6])


def built_zones(run: str) -> Dict[str, Path]:
    """Each theme this run has built, to its ``.eqg``."""
    return {path.parents[2].name: path
            for path in sorted((OUTPUT / run / "zones").glob("*/*/v1/*.eqg"))}


def build(args: argparse.Namespace) -> int:
    start = time.time()
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda theme: build_zone(args.name, theme, args.pack),
                                args.themes))
    refused = [(theme, why) for theme, why in results if why is not None]
    for theme, why in refused:
        print(f"NOT BUILT {theme} (seed {seed_of(args.name, theme)}): {why}")
    print(f"built {len(results) - len(refused)} of {len(results)} zones in "
          f"{time.time() - start:.0f} s")
    return 1 if refused else 0


# Choosing the views
# ---------------------------------------------------------------------------

def choose_views(found: Sequence[still.View], room_ids: Sequence[str],
                 rng: random.Random) -> List[still.View]:
    """Views from both ends of a few rooms and along a few corridors, topped up from the rest
    where a zone has too few of either."""
    rooms: Dict[str, List[still.View]] = {}
    corridors = []
    for view in found:
        if view.place in room_ids:
            rooms.setdefault(view.place, []).append(view)
        else:
            corridors.append(view)
    both = sorted(place for place, views in rooms.items() if len(views) == 2)
    chosen = [view for place in rng.sample(both, min(ROOMS_SHOWN, len(both)))
              for view in rooms[place]]
    chosen += rng.sample(corridors, min(CORRIDORS_SHOWN, len(corridors)))
    rest = [view for view in found if view not in chosen]
    return chosen + rng.sample(rest, min(PICTURES - len(chosen), len(rest)))


# Planted faults
# ---------------------------------------------------------------------------

@dataclass
class Fault:
    """A changed copy of a zone's mesh, seen from one view."""

    picture: still.Still
    shows: np.ndarray                   # (H, W) the pixels where the fault is seen
    view: still.View
    kind: str
    detail: str

    def record(self) -> dict:
        """What the key says of it. ``at`` and ``box`` are in the picture's pixels."""
        rows, columns = np.nonzero(self.shows)
        return {"kind": self.kind, "detail": self.detail,
                "share": round(float(self.shows.mean()), 4),
                "at": [int(np.median(columns)), int(np.median(rows))],
                "box": [int(columns.min()), int(rows.min()), int(columns.max()), int(rows.max())]}


def patch(zone: still.Zone, seed: int, radius: float) -> np.ndarray:
    """The faces of one stretch of wall or roof: face ``seed``, those of its picture turned much
    the same way with their middles within ``radius``, and the other half of its flat panel."""
    facing = zone.facing
    middle = zone.corners.mean(axis=1)
    turned = facing @ facing[seed]
    alike = (zone.material == zone.material[seed]) & (turned > 0.7)
    near = np.linalg.norm(middle - middle[seed], axis=1) <= radius
    shared = (np.abs(zone.corners[:, :, None] - zone.corners[seed][None, None]).max(axis=3)
              < 0.01).any(axis=2).sum(axis=1)
    panel = (turned > 0.999) & (shared >= 2)
    return np.nonzero((alike & near) | panel)[0]


def without_faces(zone: still.Zone, faces: np.ndarray) -> still.Zone:
    keep = np.ones(len(zone.corners), dtype=bool)
    keep[faces] = False
    return zone.keep(keep)


def stretched(zone: still.Zone, faces: np.ndarray, way: int) -> still.Zone:
    """The picture on ``faces`` drawn :data:`STRETCH` times as long along u (0) or v (1)."""
    uv = zone.uv.copy()
    middle = uv[faces, :, way].mean()
    uv[faces, :, way] = middle + (uv[faces, :, way] - middle) / STRETCH
    return replace(zone, uv=uv)


def repainted(zone: still.Zone, faces: np.ndarray, picture: np.ndarray) -> still.Zone:
    """``faces`` in ``picture``."""
    material = zone.material.copy()
    material[faces] = len(zone.pictures)
    return replace(zone, material=material, pictures=zone.pictures + (picture,),
                   names=zone.names + ("planted",))


def roof_picture(zone: still.Zone) -> Optional[np.ndarray]:
    """The picture most of the zone's roof wears."""
    roof = (zone.facing[:, 2] < ROOF_DOWN) & ~zone.liquid
    if not roof.any():
        return None
    corners = zone.corners[roof]
    area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0],
                                   corners[:, 2] - corners[:, 0]), axis=1)
    return zone.pictures[int(np.bincount(zone.material[roof], weights=area).argmax())]


def _colour_moved(before: still.Still, after: still.Still) -> np.ndarray:
    return np.abs(after.image.astype(np.int16) - before.image).max(axis=2) > COLOUR_MOVED


def _plant(kind: str, zone: still.Zone, seed: int, clean: still.Still, view: still.View,
           others: Dict[str, np.ndarray], rng: random.Random) -> Optional[Fault]:
    """One try: the fault of ``kind`` starting at face ``seed``, or None where it would not show."""
    if kind == "missing face":
        faces = patch(zone, seed, HOLE_RADIUS)
        if np.isin(clean.face, faces).mean() < FAULT_SHARE:
            return None
        after = still.draw(without_faces(zone, faces), view.eye, view.toward)
        shows = np.isin(clean.face, faces) & (after.depth > clean.depth + DEPTH_MOVED)
        detail = f"{len(faces)} faces of {zone.names[zone.material[seed]]} are gone"
    elif kind == "stretched picture":
        faces = patch(zone, seed, STRETCH_RADIUS)
        if np.isin(clean.face, faces).mean() < FAULT_SHARE:
            return None
        way = rng.randrange(2)
        after = still.draw(stretched(zone, faces, way), view.eye, view.toward)
        shows = _colour_moved(clean, after)
        detail = (f"{zone.names[zone.material[seed]]} on a wall is stretched {STRETCH:g} times "
                  f"along {'uv'[way]}")
    else:
        own = zone.pictures[zone.material[seed]]
        unlike = [theme for theme, picture in others.items() if np.linalg.norm(
            picture.mean(axis=(0, 1)) - own.mean(axis=(0, 1))) >= OTHER_COLOUR]
        if not unlike:
            return None
        theme = rng.choice(unlike)
        faces = np.nonzero((zone.material == zone.material[seed])
                           & (zone.facing[:, 2] < ROOF_DOWN))[0]
        if np.isin(clean.face, faces).mean() < FAULT_SHARE:
            return None
        after = still.draw(repainted(zone, faces, others[theme]), view.eye, view.toward)
        shows = _colour_moved(clean, after)
        detail = f"the roof of {zone.names[zone.material[seed]]} wears the roof of {theme}"
    if shows.mean() < FAULT_SHARE:
        return None
    return Fault(after, shows, view, kind, detail)


KINDS: Tuple[str, ...] = ("missing face", "stretched picture", "another theme's roof")
#: The faces each kind of fault can start from.
_STARTS: Dict[str, Callable[[np.ndarray], np.ndarray]] = {
    "missing face": lambda z: (np.abs(z) < WALL_UPRIGHT) | (z < ROOF_DOWN),
    "stretched picture": lambda z: np.abs(z) < WALL_UPRIGHT,
    "another theme's roof": lambda z: z < ROOF_DOWN,
}


def plant(kind: str, zone: still.Zone, spare: Sequence[still.View],
          others: Dict[str, np.ndarray], rng: random.Random) -> Optional[Fault]:
    """A fault of ``kind`` in one of the ``spare`` views, or of another kind where that one can't
    be made to show in any of them."""
    spare = rng.sample(list(spare), len(spare))
    for tried in (kind, *(other for other in KINDS if other != kind)):
        starts = _STARTS[tried](zone.facing[:, 2]) & ~zone.liquid
        for view in spare:
            clean = still.draw(zone, view.eye, view.toward)
            seen = clean.face[clean.face >= 0]
            seen = seen[starts[seen]]                   # a face a pixel: big ones are picked more
            for _ in range(SEEDS_A_VIEW if len(seen) else 0):
                seed = int(seen[rng.randrange(len(seen))])
                fault = _plant(tried, zone, seed, clean, view, others, rng)
                if fault is not None:
                    return fault
    return None


# Drawing the set
# ---------------------------------------------------------------------------

def draw_zone(run: str, theme: str, label: str, kind: str, eqgs: Dict[str, Path],
              judges: Path) -> Dict[str, dict]:
    """One zone's pictures, shuffled, as ``<label>_<nn>.png``. Returns each file's line of the
    key."""
    rng = random.Random(f"{run} {theme} views")
    eqg = eqgs[theme]
    zone = still.load(eqg)
    spec = ZoneSpec.load(eqg.with_suffix(".spec.json"))
    found = still.views(zone, spec, rng)
    chosen = choose_views(found, [room.id for room in spec.rooms], rng)
    others = {name: roof_picture(still.load(path))
              for name, path in eqgs.items() if name != theme}
    others = {name: picture for name, picture in others.items() if picture is not None}

    pictures = [(view, still.draw(zone, view.eye, view.toward), None) for view in chosen]
    fault = plant(kind, zone, [view for view in found if view not in chosen], others,
                  random.Random(f"{run} {theme} fault"))
    if fault is not None:
        pictures.append((fault.view, fault.picture, fault.record()))
    rng.shuffle(pictures)

    key = {}
    for number, (view, picture, planted) in enumerate(pictures, 1):
        name = f"{label}_{number:02d}.png"
        picture.save(judges / name)
        key[name] = {"theme": theme, "place": view.place,
                     "eye": [round(v, 2) for v in view.eye],
                     "toward": [round(v, 2) for v in view.toward], "planted": planted}
    return key


def draw(args: argparse.Namespace) -> int:
    start = time.time()
    eqgs = built_zones(args.name)
    if not eqgs:
        print(f"no zones in {OUTPUT / args.name}: run build first")
        return 1
    run = OUTPUT / args.name
    judges = run / "judges"
    shutil.rmtree(judges, ignore_errors=True)
    judges.mkdir(parents=True)

    rng = random.Random(f"{args.name} zones")
    themes = rng.sample(sorted(eqgs), len(eqgs))
    kinds = [KINDS[k % len(KINDS)] for k in range(len(themes))]
    rng.shuffle(kinds)
    jobs = [(args.name, theme, f"z{k:02d}", kind, eqgs, judges)
            for k, (theme, kind) in enumerate(zip(themes, kinds), 1)]
    with ProcessPoolExecutor(args.jobs) as pool:
        keys = list(pool.map(draw_zone, *zip(*jobs)))

    pictures = {name: line for key in keys for name, line in sorted(key.items())}
    (run / "key.json").write_text(json.dumps({"run": args.name, "pictures": pictures}, indent=1),
                                  encoding="utf-8", newline="\n")
    for theme, key in zip(themes, keys):
        planted = next((line["planted"] for line in key.values() if line["planted"]), None)
        fault = f"{planted['kind']}, {planted['share']:.1%}" if planted else "NO FAULT PLANTED"
        print(f"{theme:20s} {len(key):3d} pictures, {fault}")
    print(f"{len(pictures)} pictures in {judges}, the key beside it, in "
          f"{time.time() - start:.0f} s")
    return 0


def _run_name(text: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", text):
        raise argparse.ArgumentTypeError("a run's name is letters, digits, - and _")
    return text


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, function, help_text in (("build", build, "build the zones"),
                                      ("draw", draw, "draw and shuffle the judges' pictures")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--name", type=_run_name, required=True, help="the run's name")
        command.add_argument("--jobs", type=int, default=JOBS, help=f"at once (default {JOBS})")
        command.set_defaults(function=function)
        if name == "build":
            command.add_argument("--themes", nargs="+", choices=VALID_DUNGEON_THEMES,
                                 default=list(VALID_DUNGEON_THEMES), metavar="THEME")
            command.add_argument("--pack", default=PACK,
                                 help=f"the art pack (default {PACK}; \"\" for none)")
    args = parser.parse_args(argv)
    return args.function(args)


if __name__ == "__main__":
    sys.exit(main())
