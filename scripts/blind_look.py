#!/usr/bin/env python3
"""
scripts/blind_look.py
---------------------
The blind look (roadmap step 498): dungeons nobody picked, and real ones of the game among
them, as shuffled pictures for judges who know nothing of the project. The page
``docs/acceptance/BLIND.md`` says how to run it and what a pass is.

    python scripts/heavy.py run -- python scripts/blind_look.py build --name <run>
    python scripts/heavy.py run -- python scripts/blind_look.py draw --name <run>
    python scripts/blind_look.py score --name <run> judge1.json judge2.json ...
    python scripts/heavy.py run -- python scripts/blind_look.py count --name <run>

``build`` makes one dungeon a theme in ``output/blind/<run>/zones/``. ``draw`` deals sets of
ten pictures to judges, a folder each in ``output/blind/<run>/judges/``, and writes what they
show to ``output/blind/<run>/key.json``, which the judges never see: two sets of different
views for each of our zones, a real dungeon for each judge, and test sets with planted faults,
so every look also tests the judges. A look at one or two themes plants them in zones of
other themes, which ``build`` makes in ``output/blind/<run>/planted/``; ``draw`` stops at a look
with no planted fault, unless ``--without-faults`` lets a trial go on. ``score`` turns the judges' answers into the table.
``count`` counts the known kinds of fault in the run's zones (``analyzer.look_faults``). The
same run name gives the same zones and the same pictures, byte for byte. Stills are
``analyzer.still``'s: no ladders, doors, props or shadows. A real dungeon's stills hold its
publisher's pictures: ``output/`` is not in git, and none of them goes anywhere else.
"""

from __future__ import annotations

import argparse
import json
import math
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
from analyzer import look_faults, still  # noqa: E402
from core.env import env_value  # noqa: E402

OUTPUT = ROOT / "output" / "blind"
JOBS = 4
#: The seeds tried for a theme before the look goes without it.
DRAWS = 5
ROOMS = 16
#: Pictures in a set; sets a zone of ours, each of other views; views a zone has ready for its
#: test set, from which the planted faults pick theirs; planted faults in a test set.
SET_SIZE = 10
SETS_A_ZONE = 2
TEST_VIEWS = 20
FAULTS_A_TEST_SET = 4
#: The rule for a pass, as ``docs/acceptance/BLIND.md`` gives it: how far under the real
#: dungeons' score a theme may be, how many of its pictures may show a fault at once, what
#: share of the planted faults must be found for the look to count, and how far outside the
#: key's box, in pixels, a judge's place still finds one.
UNDER_THE_REAL = 0.5
AT_ONCE_ALLOWED = 5
FOUND_SHARE = 2 / 3
BOX_MARGIN = 40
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

def seed_of(run: str, theme: str, draw: int = 0) -> int:
    """The zone's seed: made from the two names, so nobody picks it. ``draw`` 0 is the first;
    each later one is the run's next for the theme, for a seed the build refused."""
    words = f"{run} {theme} {draw}" if draw else f"{run} {theme}"
    return random.Random(words).randint(1, 2**31 - 1)


def _generate(folder: Path, theme: str, seed: int, pack: str) -> Optional[str]:
    """Build ``theme``'s zone at ``seed`` into ``folder``, cleared first. Why it did not
    build, or None when it did."""
    shutil.rmtree(folder, ignore_errors=True)
    command = [sys.executable, str(ROOT / "main.py"), "generate", "--zone-type", "dungeon",
               "--layout", "graph", "--rooms", str(ROOMS), "--size", "medium",
               "--dungeon-theme", theme, "--decor", "none", "--seed", str(seed),
               "--output", str(folder), *(["--pack", pack] if pack else []), f"blind_{theme}"]
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, errors="replace",
                          creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
    if done.returncode == 0:
        return None
    lines = [line.strip() for line in done.stderr.splitlines() if line.strip()]
    start = next((k for k, line in enumerate(lines) if line.startswith("error:")), -6)
    return f"exit {done.returncode}: " + " | ".join(lines[start:][:6])


def build_zone(run: str, theme: str, pack: str,
               place: str = "zones") -> Tuple[str, Optional[int], List[Tuple[int, str]]]:
    """Build one theme's zone in ``place``, replacing what an earlier build of this run left. A seed the
    build refuses gives way to the run's next one for the theme, up to :data:`DRAWS` in all, as
    a person who presses Generate gets another. Returns the theme, the seed that built (None
    when none did) and each refused seed with why."""
    refused: List[Tuple[int, str]] = []
    for draw in range(DRAWS):
        seed = seed_of(run, theme, draw)
        why = _generate(OUTPUT / run / place / theme, theme, seed, pack)
        if why is None:
            return theme, seed, refused
        refused.append((seed, why))
    return theme, None, refused


def built_zones(run: str, place: str = "zones") -> Dict[str, Path]:
    """Each theme this run has built in ``place``, to its ``.eqg``: ``zones`` holds those the
    look judges, ``planted`` those made only to hold planted faults."""
    return {path.parents[2].name: path
            for path in sorted((OUTPUT / run / place).glob("*/*/v1/*.eqg"))}


def build(args: argparse.Namespace) -> int:
    start = time.time()
    wanted = [(theme, "zones") for theme in args.themes]
    wanted += [(theme, "planted") for theme in planted_themes(args.themes, args.name)]
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda one: build_zone(args.name, one[0], args.pack, one[1]),
                                wanted))
    for theme, _seed, refused in results:
        for seed, why in refused:
            print(f"refused {theme} (seed {seed}): {why}")
    lost = [theme for theme, seed, _refused in results if seed is None]
    for theme in lost:
        print(f"NOT BUILT {theme}: all {DRAWS} seeds were refused")
    print(f"built {len(results) - len(lost)} of {len(results)} zones in "
          f"{time.time() - start:.0f} s")
    return 1 if lost else 0


# Dealing
# ---------------------------------------------------------------------------

@dataclass
class Set:
    """Ten pictures of one place, for one judge."""

    what: str                           # "ours", "real" or "test"
    zone: str                           # a theme, or a real dungeon's name
    judge: int                          # from 1
    part: int = 0                       # of an "ours" set: which ten of the zone's views
    name: str = ""                      # z01 and on, which says nothing of the above


def planted_themes(themes: Sequence[str], run: str) -> List[str]:
    """The themes whose zones hold the planted faults of a look at one or two ``themes``: one a
    judge, none of them judged, picked by the run's name. None for a look at more themes, which
    plants its faults in other views of the judged zones."""
    if len(themes) >= 3:
        return []
    others = sorted(set(VALID_DUNGEON_THEMES) - set(themes))
    return random.Random(f"{run} planted themes").sample(others, SETS_A_ZONE)


def judges_for(zones: int) -> Tuple[int, int]:
    """How many judges and test sets a look at this many of our zones has. A judge is dealt
    four sets, one of them real: the other three are ours or tests. A test set is a quarter of
    the zones, or what fills the judges' hands. One or two zones leave no judge without the
    zone, so each judge's test is of a zone outside the look (:func:`planted_themes`)."""
    ours = SETS_A_ZONE * zones
    if zones < 3:
        return SETS_A_ZONE, SETS_A_ZONE
    judges = math.ceil((ours + math.ceil(zones / 4)) / 3)
    return judges, 3 * judges - ours


def deal(themes: Sequence[str], reals: Sequence[str], run: str) -> List[Set]:
    """The sets of a look, in the order of their names: each theme's zone to two judges, one
    real dungeon of ``reals`` to each judge (none where ``reals`` is empty), and each test set
    to a judge who has not that zone, or, with one or two themes, of a theme that is not
    judged. ``run`` shuffles it all."""
    rng = random.Random(f"{run} deal")
    zones = rng.sample(sorted(themes), len(themes))
    judges, tests = judges_for(len(zones))
    order = rng.sample(range(1, judges + 1), judges)
    testers, others = order[:tests], order[tests:]
    # Judges take their zones in turn off one round of them after another, so nobody gets the
    # same zone twice. In a small look every judge holds every zone, and the test besides.
    small = len(zones) < 3
    turns = iter(zones * (judges if small else SETS_A_ZONE))
    held = {judge: [next(turns) for _ in range(len(zones) if small
                                               else 3 - (judge in testers))]
            for judge in testers + others}
    sets, seen = [], {}
    for judge in sorted(held):
        for zone in held[judge]:
            sets.append(Set("ours", zone, judge, part=seen.get(zone, 0)))
            seen[zone] = seen.get(zone, 0) + 1
    tested = planted_themes(zones, run) if small else _test_zones(testers, held, zones, rng)
    sets += [Set("test", zone, judge) for judge, zone in zip(testers, tested)]
    real = random.Random(f"{run} real").sample(sorted(reals), min(judges, len(reals)))
    sets += [Set("real", name, judge) for judge, name in enumerate(real, 1)]
    names = rng.sample([f"z{number:02d}" for number in range(1, len(sets) + 1)], len(sets))
    for one, name in zip(sets, names):
        one.name = name
    return sorted(sets, key=lambda one: one.name)


def _test_zones(testers: Sequence[int], held: Dict[int, List[str]], zones: Sequence[str],
                rng: random.Random) -> List[str]:
    """One zone for each of ``testers``, all different, none of them in that judge's hand."""
    def pick(rest: Sequence[int], taken: List[str]) -> Optional[List[str]]:
        if not rest:
            return taken
        for zone in rng.sample(list(zones), len(zones)):
            if zone not in held[rest[0]] and zone not in taken:
                found = pick(rest[1:], taken + [zone])
                if found is not None:
                    return found
        return None

    found = pick(list(testers), [])
    if found is None:
        raise ValueError("no way to give each test to a judge without that zone")
    return found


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


# Drawing the sets
# ---------------------------------------------------------------------------

def draw_place(run: str, sets: Sequence[Set], eqgs: Dict[str, Path], folder: Optional[str],
               judges: Path) -> Tuple[Dict[str, dict], str]:
    """Draw every set of one place (all of ``sets`` are of it): our zone of that theme, or the
    real dungeon read from the client's ``folder``. Returns each file's line of the key, and a
    line to print."""
    zone_name, real = sets[0].zone, sets[0].what == "real"
    zone = still.load_real(zone_name, folder) if real else still.load(eqgs[zone_name])
    tested = [one for one in sets if one.what == "test"]
    before_test = SET_SIZE * (1 if real else SETS_A_ZONE)
    wanted = before_test + (TEST_VIEWS if tested else 0)
    views = still.open_views(zone, random.Random(f"{run} {zone_name} views"), wanted)
    key, notes = {}, []
    if len(views) < wanted:
        notes.append(f"ONLY {len(views)} of {wanted} views")
    for one in sets:
        if one.what == "test":
            pictures = _test_pictures(run, zone_name, zone, views[before_test:], eqgs)
        else:
            mine = views[SET_SIZE * one.part:SET_SIZE * (one.part + 1)]
            pictures = [(view, still.draw(zone, view.eye, view.toward), None) for view in mine]
        random.Random(f"{run} {one.name} order").shuffle(pictures)
        out = judges / str(one.judge)
        for number, (view, picture, planted) in enumerate(pictures, 1):
            name = f"{one.name}_{number:02d}.png"
            picture.save(out / name)
            key[name] = {"judge": one.judge, "set": one.name, "what": one.what,
                         "zone": zone_name, "place": view.place,
                         "eye": [round(v, 2) for v in view.eye],
                         "toward": [round(v, 2) for v in view.toward], "planted": planted}
        faults = [planted["kind"] for _, _, planted in pictures if planted]
        notes.append(f"{one.name} {one.what} to judge {one.judge}"
                     + (f", planted: {'; '.join(sorted(faults))}" if one.what == "test" else ""))
    return key, f"{zone_name:20s} " + " | ".join(notes)


def _test_pictures(run: str, theme: str, zone: still.Zone, spare: Sequence[still.View],
                   eqgs: Dict[str, Path]) -> list:
    """A test set's ten pictures of views from ``spare``: a fault of each kind and one more of
    any kind, and clean views to fill the set. Returns (view, picture, planted) as they come."""
    others = {name: roof_picture(still.load(path))
              for name, path in eqgs.items() if name != theme}
    others = {name: picture for name, picture in others.items() if picture is not None}
    rng = random.Random(f"{run} {theme} fault")
    kinds = [*KINDS, *rng.choices(KINDS, k=FAULTS_A_TEST_SET - len(KINDS))]
    pictures, used = [], []
    for kind in kinds:
        fault = plant(kind, zone, [view for view in spare if view not in used], others, rng)
        if fault is not None:
            used.append(fault.view)
            pictures.append((fault.view, fault.picture, fault.record()))
    clean = [view for view in spare if view not in used][:SET_SIZE - len(pictures)]
    return pictures + [(view, still.draw(zone, view.eye, view.toward), None) for view in clean]


def draw(args: argparse.Namespace) -> int:
    start = time.time()
    eqgs = built_zones(args.name)
    if not eqgs:
        print(f"no zones in {OUTPUT / args.name}: run build first")
        return 1
    folder = env_value("EQ_PATH")
    reals = still.REAL_DUNGEONS if folder else ()
    if not folder:
        print("EQ_PATH is not set: no real dungeon is drawn, so no theme can pass by this run")
    sets = deal(sorted(eqgs), reals, args.name)
    planted = built_zones(args.name, "planted")
    for theme in planted_themes(sorted(eqgs), args.name):
        if theme in planted:
            eqgs[theme] = planted[theme]
    unbuilt = sorted({one.zone for one in sets if one.what != "real" and one.zone not in eqgs})
    if unbuilt:
        print(f"no zone to plant faults in for {', '.join(unbuilt)}: run build again")
        sets = [one for one in sets if one.what == "real" or one.zone in eqgs]
    if not any(one.what == "test" for one in sets) and not args.without_faults:
        return _stop_without_faults()
    eqgs = dict(sorted(eqgs.items()))
    run = OUTPUT / args.name
    judges = run / "judges"
    shutil.rmtree(judges, ignore_errors=True)
    for number in sorted({one.judge for one in sets}):
        (judges / str(number)).mkdir(parents=True)

    places: Dict[Tuple[bool, str], List[Set]] = {}
    for one in sets:
        places.setdefault((one.what == "real", one.zone), []).append(one)
    jobs = [(args.name, places[place], eqgs, folder, judges) for place in sorted(places)]
    with ProcessPoolExecutor(args.jobs) as pool:
        results = list(pool.map(draw_place, *zip(*jobs)))

    pictures = {name: line for key, _ in results for name, line in key.items()}
    for _, note in results:
        print(note)
    if not any(line["planted"] for line in pictures.values()) and not args.without_faults:
        shutil.rmtree(judges)
        (run / "key.json").unlink(missing_ok=True)
        return _stop_without_faults()
    (run / "key.json").write_text(
        json.dumps({"run": args.name, "pictures": dict(sorted(pictures.items()))}, indent=1),
        encoding="utf-8", newline="\n")
    print(f"{len(pictures)} pictures for {len({one.judge for one in sets})} judges in {judges}, "
          f"the key beside it, in {time.time() - start:.0f} s")
    return 0


def _stop_without_faults() -> int:
    """Say that this look would not count, and give the command's exit code."""
    print("STOPPED: no planted fault, so this look would not count and nobody should judge it. "
          "--without-faults draws it anyway, for a trial.")
    return 1


# Scoring
# ---------------------------------------------------------------------------

def read_answers(pictures: Dict[str, dict], answers: Sequence[Tuple[str, dict]]
                 ) -> Tuple[Dict[str, dict], Dict[str, List[str]]]:
    """The judges' answers, each (file name, its content), against the key's ``pictures``.
    Returns each picture's answer, and each set's "what gives it away" texts. Raises
    ValueError, naming them, where a picture is not the key's, is answered twice or is left
    out, or a score is not 1 to 5."""
    judged: Dict[str, dict] = {}
    away: Dict[str, List[str]] = {}
    for source, content in answers:
        for answer in content["pictures"]:
            name = answer["file"]
            if name not in pictures:
                raise ValueError(f"{source}: {name} is not a picture of this run")
            if name in judged:
                raise ValueError(f"{source}: {name} is answered twice")
            if answer["score"] not in (1, 2, 3, 4, 5):
                raise ValueError(f"{source}: {name} has the score {answer['score']!r}")
            judged[name] = answer
        for said in content.get("zones", []):
            if said.get("gives_it_away"):
                away.setdefault(said["zone"], []).append(said["gives_it_away"])
    missing = sorted(set(pictures) - set(judged))
    if missing:
        raise ValueError(f"no answer for {', '.join(missing)}")
    return judged, away


def at_once(answer: dict) -> bool:
    """Whether the judge saw a fault in this picture at once."""
    return any(fault["noticed"] == "at once" for fault in answer["faults"])


def found(planted: dict, answer: dict) -> bool:
    """Whether a fault of the answer, of any kind, lies in the planted fault's box, widened."""
    left, top, right, bottom = planted["box"]
    return any(left - BOX_MARGIN <= fault["x"] <= right + BOX_MARGIN
               and top - BOX_MARGIN <= fault["y"] <= bottom + BOX_MARGIN
               for fault in answer["faults"])


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


def tally(pictures: Dict[str, dict], judged: Dict[str, dict]) -> dict:
    """The rule for a pass over one look. ``reals`` is each real dungeon's score, ``bar`` what
    they give (None with none), ``planted`` a (file, judge, kind, found) for each planted
    fault, ``counts`` whether enough of them were found, and ``themes`` each theme's score,
    (judge, score) pairs, pictures with a fault at once and whether it passed."""
    reals: Dict[str, List[int]] = {}
    ours: Dict[str, List[str]] = {}
    planted = []
    for name, line in sorted(pictures.items()):
        if line["what"] == "real":
            reals.setdefault(line["zone"], []).append(judged[name]["score"])
        elif line["what"] == "ours":
            ours.setdefault(line["zone"], []).append(name)
        elif line["planted"]:
            planted.append((name, line["judge"], line["planted"]["kind"],
                            found(line["planted"], judged[name])))
    scores = {name: _mean(values) for name, values in reals.items()}
    bar = _mean(list(scores.values())) - UNDER_THE_REAL if scores else None
    counts = bool(planted) and sum(row[3] for row in planted) >= FOUND_SHARE * len(planted) - 1e-9
    themes = {}
    for theme, names in ours.items():
        by_judge: Dict[int, List[int]] = {}
        for name in names:
            by_judge.setdefault(pictures[name]["judge"], []).append(judged[name]["score"])
        score = _mean([judged[name]["score"] for name in names])
        seen = sum(at_once(judged[name]) for name in names)
        themes[theme] = {
            "score": score,
            "judges": [(judge, _mean(values)) for judge, values in sorted(by_judge.items())],
            "at_once": seen, "pictures": len(names),
            "passed": (counts and bar is not None and score >= bar - 1e-9
                       and seen <= AT_ONCE_ALLOWED),
        }
    return {"reals": scores, "bar": bar, "planted": planted, "counts": counts, "themes": themes}


def report(pictures: Dict[str, dict], judged: Dict[str, dict],
           away: Dict[str, List[str]]) -> str:
    """What ``score`` prints: the bar, the table, the planted faults and every fault seen at
    once in our own sets."""
    result = tally(pictures, judged)
    return "\n\n".join([_bar_lines(result), _table(pictures, result, away),
                        _planted_lines(result), _to_check(pictures, judged)])


def _bar_lines(result: dict) -> str:
    if result["bar"] is None:
        return "No bar: no real dungeon was judged, so no theme can pass by this run."
    reals = result["reals"]
    each = ", ".join(f"{name} {score:.1f}" for name, score in sorted(reals.items()))
    return (f"Bar: {result['bar']:.2f}, the mean of {len(reals)} real dungeons "
            f"({result['bar'] + UNDER_THE_REAL:.2f}) less {UNDER_THE_REAL}: {each}.")


def _table(pictures: Dict[str, dict], result: dict, away: Dict[str, List[str]]) -> str:
    rows = ["| Theme | Score | Judges' scores | At once | Passes | What gives it away most |",
            "|---|---|---|---|---|---|"]
    for theme, row in sorted(result["themes"].items(), key=lambda item: -item[1]["score"]):
        sets = sorted({line["set"] for line in pictures.values()
                       if line["zone"] == theme and line["what"] == "ours"})
        said = " / ".join(text for one in sets for text in away.get(one, []))
        judges = ", ".join(f"{score:.1f} (judge {judge})" for judge, score in row["judges"])
        said = said.replace("|", "/").replace("\n", " ")
        rows.append(f"| {theme} | {row['score']:.2f} | {judges} | "
                    f"{row['at_once']} of {row['pictures']} | "
                    f"{'yes' if row['passed'] else 'no'} | {said} |")
    return "\n".join(rows)


def _planted_lines(result: dict) -> str:
    planted = result["planted"]
    if not planted:
        return "No planted fault in this run, so THE LOOK DOES NOT COUNT."
    hits = sum(row[3] for row in planted)
    lines = [f"Planted faults: {hits} of {len(planted)} found (needs "
             f"{math.ceil(FOUND_SHARE * len(planted) - 1e-9)}), so THE LOOK "
             f"{'COUNTS' if result['counts'] else 'DOES NOT COUNT: no theme passes by it'}."]
    for title, column, label in (("judge", 1, "judge {}"), ("kind", 2, "{}")):
        for value in sorted({row[column] for row in planted}):
            mine = [row for row in planted if row[column] == value]
            count = sum(row[3] for row in mine)
            lines.append(f"  by {title}: {label.format(value)}: {count} found, "
                         f"{len(mine) - count} missed")
    lines += [f"  missed: {name} (judge {judge}, {kind})"
              for name, judge, kind, hit in planted if not hit]
    return "\n".join(lines)


def _to_check(pictures: Dict[str, dict], judged: Dict[str, dict]) -> str:
    """Every fault a judge saw at once in our own sets, for the checker."""
    lines = [f"  {name} (judge {line['judge']}, {line['zone']}) at {fault['x']},{fault['y']}: "
             f"{fault['kind']}: {fault['what']}"
             for name, line in sorted(pictures.items()) if line["what"] == "ours"
             for fault in judged[name]["faults"] if fault["noticed"] == "at once"]
    return "\n".join([f"Faults seen at once in our own sets, to check: {len(lines)}", *lines])


def score(args: argparse.Namespace) -> int:
    path = OUTPUT / args.name / "key.json"
    if not path.is_file():
        print(f"no {path}: run draw first")
        return 1
    pictures = json.loads(path.read_text(encoding="utf-8"))["pictures"]
    try:
        answers = [(source.name, json.loads(source.read_text(encoding="utf-8-sig")))
                   for source in args.answers]
        judged, away = read_answers(pictures, answers)
    except (OSError, ValueError, KeyError) as error:
        print(f"error: {error}")
        return 1
    print(report(pictures, judged, away))
    return 0


# Counting
# ---------------------------------------------------------------------------

def count_table(rows: Dict[str, List[look_faults.Count]]) -> str:
    """One row a zone and a total, then what each column counts."""
    totals = [sum(column[1:], column[0]) for column in zip(*rows.values())]
    headings = [heading for heading, _, _ in look_faults.COUNTS]
    lines = [f"| Theme | {' | '.join(headings)} |", "|---" * (len(headings) + 1) + "|"]
    lines += [f"| {zone} | {' | '.join(map(str, counts))} |"
              for zone, counts in [*sorted(rows.items()), ("Total", totals)]]
    lines.append("")
    lines += [f"{heading}: {meaning}." for heading, meaning, _ in look_faults.COUNTS]
    return "\n".join(lines)


def count(args: argparse.Namespace) -> int:
    start = time.time()
    eqgs = built_zones(args.name)
    if not eqgs:
        print(f"no zones in {OUTPUT / args.name}: run build first")
        return 1
    with ProcessPoolExecutor(args.jobs) as pool:
        rows = dict(zip(eqgs, pool.map(look_faults.count_zone, eqgs.values())))
    print(count_table(rows))
    print(f"counted {len(rows)} zones in {time.time() - start:.0f} s")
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
                                      ("draw", draw, "draw and deal the judges' pictures"),
                                      ("score", score, "turn the answers into the table"),
                                      ("count", count, "count the known faults in the zones")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--name", type=_run_name, required=True, help="the run's name")
        command.set_defaults(function=function)
        if name == "score":
            command.add_argument("answers", nargs="+", type=Path,
                                 help="the answers, a JSON file a judge")
            continue
        command.add_argument("--jobs", type=int, default=JOBS, help=f"at once (default {JOBS})")
        if name == "draw":
            command.add_argument("--without-faults", action="store_true",
                                 help="draw a look with no planted fault, for a trial: it "
                                      "does not count")
        if name == "build":
            command.add_argument("--themes", nargs="+", choices=VALID_DUNGEON_THEMES,
                                 default=list(VALID_DUNGEON_THEMES), metavar="THEME")
            command.add_argument("--pack", default="",
                                 help="an art pack to ask for (default none: what a person "
                                      "gets)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(errors="replace")            # a judge may write any letter
    return args.function(args)


if __name__ == "__main__":
    sys.exit(main())
