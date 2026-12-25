#!/usr/bin/env python3
"""
scripts/godot_walk.py
---------------------
A dungeon of every theme, opened and walked in Godot with no window (roadmap step 499).

    python scripts/heavy.py run -- python scripts/godot_walk.py --name <run> [--themes ...]

It builds one dungeon a theme (with ``--gltf``), copies the ``godot/`` project to
``output/godot/<run>/``, has Godot import each export and runs ``godot/check.gd`` on it, which
measures. Everything is judged here: a theme fails when Godot prints an error or a warning, a
surface has no picture, there is no light, the body finds no floor at the start, a room is not
reached that should be, or the body can't walk to the farthest one. Exit 1 if any theme fails.
One warning does not fail a theme whose every room is reached and whose long walk arrives:
"edge error(s)" of the walking map, which is then a flaw of the check's own map and not of the
zone. It is still counted in the row and printed.

A build can refuse its seed (the zone's own walk check). As a normal build draws another seed,
a theme gets up to :data:`SEEDS`, and fails only when all are refused.

Godot 4.8 is ``--godot <path>`` or the variable ``EQ_S3D_GODOT``.

Not judged: how the zone looks (nothing is drawn), ladders, water that has to be swum, and every
room past the first one's way (the body walks only to the farthest; the rest are the walking
map's word).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from ai.schema import VALID_DUNGEON_THEMES  # noqa: E402
from analyzer import still  # noqa: E402
from blind_look import seed_of  # noqa: E402
from generators.routing import DOOR_INSET, corridor_route, door_ends  # noqa: E402
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec  # noqa: E402
from scene import METRES_PER_UNIT  # noqa: E402

OUTPUT = ROOT / "output" / "godot"
PACK = "painted_all"
ROOMS = 16
JOBS = 4
#: The most seeds a theme is built from, should the build refuse one.
SEEDS = 3
WHERE_TO_GET_GODOT = ("Godot 4.8 is needed: get the Standard zip from "
                      "https://godotengine.org/download, unzip it, and pass its _console "
                      "program as --godot <path> or in the variable EQ_S3D_GODOT.")
#: Seconds one run of Godot, and one build, may take before it is stopped.
GODOT_SECONDS, BUILD_SECONDS = 600, 900
#: The most turns of its main loop one run of Godot gets, should a script fail to quit.
GODOT_TURNS = 130_000
#: Godot's own errors and warnings, its scripts' among them.
_COMPLAINT = re.compile(r"(ERROR|WARNING):")
_COLOUR_CODE = re.compile(r"\x1b\[[0-9;]*m")
#: Warnings Godot prints of itself, left out by their exact words. An empty project with a floor
#: and one walking body prints this one too, in about two runs of three of 20000 physics frames.
GODOT_OWN = (
    "WARNING: Jolt Physics job system exceeded the maximum number of jobs. This should not "
    "happen. Please report this. Waiting for jobs to become available...",
)
#: The walking map's own warning, which fails no theme that is walked whole.
_EDGE_WARNING = re.compile(r"WARNING: Navigation region synchronization had \d+ edge error\(s\)\.")

#: Where in a room a player is looked for: its middle, then rings at these shares of the way to
#: its walls, this many points to a ring.
_RINGS, _ROUND = (0.25, 0.45, 0.65, 0.8), 8
#: A floor this near the room's own height (u) is its main floor, not a dais, plinth or pit.
_LEVEL = 1.5
#: How far from a drop's wall, in metres, the lip and the landing are taken.
_LIP_BACK, _LANDING_IN = 1.0, 1.6

Point = Tuple[float, float, float]


# Which rooms a player should reach, and where in them
# ---------------------------------------------------------------------------

def start_room(spec: ZoneSpec) -> str:
    """The room the player starts from: the entryway's, else the entrance."""
    for corridor in spec.corridors:
        if corridor.entryway:
            return corridor.from_room
    return next((room.id for room in spec.rooms if room.role == "entrance"), spec.rooms[0].id)


def drop_ends(corridor: CorridorSpec, rooms: Dict[str, RoomSpec]) -> Tuple[str, str]:
    """A drop's (upper, lower) rooms: the higher floor is the upper, and with equal floors
    ``from_room`` is."""
    first, second = rooms[corridor.from_room], rooms[corridor.to_room]
    if second.floor_z > first.floor_z:
        return second.id, first.id
    return first.id, second.id


def walking_ways(spec: ZoneSpec) -> List[Tuple[str, str]]:
    """Each way (from room, to room) a player walks with no ladder and no swim: a drop goes
    down only. A hidden wall walked one way is left out, being a wall to the walking map."""
    rooms = {room.id: room for room in spec.rooms}
    ways = []
    for corridor in spec.corridors:
        first, second = corridor.from_room, corridor.to_room
        if not (first and second) or corridor.ladder or corridor.shaft:
            continue
        if corridor.drop > 0:
            ways.append(drop_ends(corridor, rooms))
        elif not (corridor.hidden and corridor.hidden.way == "one_way"):
            ways += [(first, second), (second, first)]
    return ways


def rooms_expected(spec: ZoneSpec) -> List[str]:
    """Every room the start is joined to by :func:`walking_ways`, in the spec's order."""
    ways = walking_ways(spec)
    reached = {start_room(spec)}
    found = True
    while found:
        found = {to for came, to in ways if came in reached and to not in reached}
        reached |= found
    return [room.id for room in spec.rooms if room.id in reached]


def places_in(room: RoomSpec) -> Iterator[Tuple[float, float]]:
    """Plan points of a room to look for a floor at, from the middle outward, those outside its
    outline left out."""
    offsets = [(0.0, 0.0)] + [
        (share * math.cos(turn), share * math.sin(turn))
        for share in _RINGS for turn in (2 * math.pi * k / _ROUND for k in range(_ROUND))]
    points = [(room.center_x + across * room.width / 2, room.center_y + along * room.depth / 2)
              for across, along in offsets]
    if room.outline is not None:
        inside = room.outline.contains(points)
        points = [point for point, is_in in zip(points, inside) if is_in]
    yield from points


def room_point(zone: still.Zone, room: RoomSpec) -> Optional[Point]:
    """A point on the room's floor where a player can stand (``analyzer.still.stand``): on its
    main floor where there is one, else the first found. None where there is nowhere."""
    other = None
    for x, y in places_in(room):
        eye = still.stand(zone, x, y, room.floor_z)
        if eye is None:
            continue
        point = (float(x), float(y), float(eye[2]) - still.EYE)
        if abs(point[2] - room.floor_z) <= _LEVEL:
            return point
        other = other or point
    return other


def drop_points(corridor: CorridorSpec, rooms: Dict[str, RoomSpec]) -> Tuple[Point, Point]:
    """A drop's lip, in the corridor just short of the lower room's wall, and its landing, just
    inside that room."""
    lower = rooms[drop_ends(corridor, rooms)[1]]
    route = corridor_route(corridor, rooms)
    if lower.id == corridor.to_room:
        door, before = door_ends(route)[1], route.waypoints[-2]
        last = route.waypoints[-1]
    else:
        door, before = door_ends(route)[0], route.waypoints[1]
        last = route.waypoints[0]
    length = math.dist(last, before)
    back = ((before[0] - last[0]) / length, (before[1] - last[1]) / length)

    def along(distance: float, z: float) -> Point:
        return (door[0] + back[0] * distance, door[1] + back[1] * distance, z)

    return (along(DOOR_INSET + _LIP_BACK / METRES_PER_UNIT, lower.floor_z + corridor.drop),
            along(-_LANDING_IN / METRES_PER_UNIT + DOOR_INSET, lower.floor_z))


def in_godot(point: Point) -> List[float]:
    """A spec's point where the glTF export puts it: metres, Y up."""
    x, y, z = point
    return [x * METRES_PER_UNIT, z * METRES_PER_UNIT, -y * METRES_PER_UNIT]


def walk_task(spec: ZoneSpec, zone: still.Zone, zone_file: str) -> Tuple[dict, List[str]]:
    """What ``check.gd`` is asked to do with one zone, and the expected rooms with nowhere to
    stand, which it can't be asked about."""
    rooms = {room.id: room for room in spec.rooms}
    expected = rooms_expected(spec)
    points = {room.id: room_point(zone, room) for room in spec.rooms}
    drops = []
    for corridor in spec.corridors:
        if corridor.drop > 0 and not (corridor.ladder or corridor.shaft):
            lip, landing = drop_points(corridor, rooms)
            drops.append({"corridor": corridor.id, "lip": in_godot(lip),
                          "landing": in_godot(landing)})
    task = {"zone": zone_file, "expected": expected, "drops": drops,
            "rooms": {name: in_godot(point) for name, point in points.items() if point}}
    return task, [name for name in expected if points[name] is None]


# Judging
# ---------------------------------------------------------------------------

def complaints(text: str) -> List[str]:
    """The lines of Godot's output that are errors or warnings, but :data:`GODOT_OWN`."""
    lines = (_COLOUR_CODE.sub("", line).strip() for line in text.splitlines())
    return [line for line in lines if _COMPLAINT.search(line) and line not in GODOT_OWN]


def result_of(text: str) -> Optional[dict]:
    """What ``check.gd`` printed as its result; None where it printed none."""
    for line in reversed(text.splitlines()):
        if line.startswith("RESULT "):
            return json.loads(line[len("RESULT "):])
    return None


def faults_of(found: Optional[dict], said: Sequence[str], expected: Sequence[str],
              nowhere: Sequence[str] = ()) -> List[str]:
    """Why a theme fails, one line each; none when it passes. ``said`` is what Godot complained
    of and ``nowhere`` the expected rooms with no place to stand."""
    walked_whole = (
        found is not None and "fault" not in found and not nowhere
        and all(found["rooms"].get(name, {}).get("reached") for name in expected)
        and bool(found.get("walk", {}).get("arrived")))
    faults = [f"Godot: {line}" for line in said
              if not (walked_whole and _EDGE_WARNING.fullmatch(line))]
    faults += [f"{room}: no place to stand was found" for room in nowhere]
    if found is None:
        return faults + ["check.gd printed no result"]
    if "fault" in found:
        return faults + [found["fault"]]
    faults += [f"no picture on {surface}" for surface in found["no_picture"]]
    if not found["lights"]:
        faults.append("the zone has no light")
    if not found["on_floor"]:
        faults.append(f"the body finds no floor at the start, {found['start']}")
    for name in expected:
        room = found["rooms"].get(name)
        if room is not None and not room["reached"]:
            faults.append(f"{name} not reached: the way ends {room['short_by']} m short of "
                          f"{room['point']}, at {room['way_ends']}")
    walk = found.get("walk")
    if walk is None:
        faults.append("no long walk: no expected room was reached")
    elif not walk["arrived"]:
        faults.append(f"the long walk to {walk['room']} did not arrive: {walk.get('why')} "
                      f"at {walk.get('ended_at')}")
    return faults


def row_of(theme: str, found: Optional[dict], said: Sequence[str], expected: Sequence[str],
           seconds: float, faults: Sequence[str]) -> List[str]:
    """A theme's line of the table, as :data:`HEADINGS` names its cells."""
    found = found or {}
    rooms = found.get("rooms", {})
    reached = sum(1 for name in expected if rooms.get(name, {}).get("reached"))
    walk = found.get("walk")
    if walk is None:
        walked = "-"
    elif walk["arrived"]:
        walked = f"arrived, {walk['length']:.0f} m"
    else:
        walked = "NO"
    pictureless = found.get("no_picture")
    return [theme, str(len(said)), "-" if pictureless is None else str(len(pictureless)),
            str(found.get("lights", "-")), {True: "yes", False: "NO"}.get(found.get("on_floor"), "-"),
            f"{reached}/{len(expected)}", walked, f"{seconds:.0f}", "FAIL" if faults else "ok"]


HEADINGS = ["theme", "complaints", "no picture", "lights", "on floor", "rooms", "long walk",
            "seconds", "result"]


def table(rows: Sequence[Sequence[str]]) -> str:
    """The rows under their headings, in columns."""
    everything = [HEADINGS, *rows]
    widths = [max(len(row[k]) for row in everything) for k in range(len(HEADINGS))]
    return "\n".join("  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip()
                     for row in everything)


# Building and running
# ---------------------------------------------------------------------------

def run_quietly(command: Sequence[str], seconds: int) -> Tuple[str, Optional[str]]:
    """Run a program below normal priority. Returns all it printed, and why it failed (a time
    limit or an exit code), None when it did not."""
    try:
        done = subprocess.run(
            command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            encoding="utf-8", errors="replace", timeout=seconds,
            creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
    except subprocess.TimeoutExpired as late:
        text = late.stdout or ""
        if isinstance(text, bytes):
            text = text.decode("utf-8", "replace")
        return text, f"stopped after {seconds} s"
    return done.stdout, f"exit {done.returncode}" if done.returncode else None


def seeds_of(run: str, theme: str) -> List[int]:
    """The seeds a theme of a run is built from, in the order they are tried."""
    return [seed_of(run, theme)] + [seed_of(f"{run} again {k}", theme) for k in range(1, SEEDS)]


def build_zone(run: str, theme: str) -> Tuple[Optional[Path], str, int]:
    """Build one theme's dungeon from the first of its seeds the build takes, printing each it
    refuses. Returns the build folder, or None and why, and the last seed tried."""
    for seed in seeds_of(run, theme):
        build, why = build_seed(run, theme, seed)
        if build:
            return build, "", seed
        print(f"{theme}: seed {seed} refused, {why}", flush=True)
    return None, f"none of {SEEDS} seeds built", seed


def build_seed(run: str, theme: str, seed: int) -> Tuple[Optional[Path], str]:
    """Build one seed's dungeon with its glTF. Returns its build folder, or None and why."""
    folder = OUTPUT / run / "builds" / theme / str(seed)
    command = [sys.executable, str(ROOT / "main.py"), "generate", "--zone-type", "dungeon",
               "--layout", "graph", "--rooms", str(ROOMS), "--size", "medium",
               "--dungeon-theme", theme, "--decor", "none", "--pack", PACK, "--gltf",
               "--seed", str(seed), "--output", str(folder), f"walk_{theme}"]
    text, failed = run_quietly(command, BUILD_SECONDS)
    built = sorted(folder.glob("*/v1"))
    if failed or not built:
        return None, f"did not build ({failed}): " + " | ".join(text.strip().splitlines()[-6:])
    return built[-1], ""


def make_project(run: str) -> Path:
    """A fresh copy of the ``godot/`` project for this run, with no zone in it."""
    project = OUTPUT / run
    shutil.rmtree(project, ignore_errors=True)
    shutil.copytree(ROOT / "godot", project,
                    ignore=shutil.ignore_patterns(".godot", "*.uid", "*.glb*", "*.png*"))
    builds = project / "builds"
    builds.mkdir()
    (builds / ".gdignore").write_text("")           # Godot imports nothing under it
    return project


def run_godot(godot: str, project: Path, *arguments: str) -> Tuple[str, List[str]]:
    """Run Godot on the project with no window. Returns what it printed and what of that, or of
    how it ended, is a complaint."""
    command = [godot, "--headless", "--path", str(project), "--quit-after", str(GODOT_TURNS),
               *arguments]
    text, failed = run_quietly(command, GODOT_SECONDS)
    return text, complaints(text) + ([f"Godot: {failed}"] if failed else [])


def import_zone(godot: str, project: Path, theme: str, build: Path) -> Tuple[List[str], float]:
    """Put the theme's export among the project's zones and import it. Returns the complaints
    and the seconds. One zone at a time, so a complaint is known to be its own."""
    shutil.copyfile(build / "gltf" / f"walk_{theme}.glb", project / "zones" / f"{theme}.glb")
    start = time.time()
    _, said = run_godot(godot, project, "--import")
    return said, time.time() - start


def check_zone(godot: str, project: Path, theme: str, build: Path,
               said: Sequence[str], imported: float) -> Tuple[List[str], List[str], List[str]]:
    """Walk one imported zone. Returns its row of the table, its faults, and the complaints
    that fail nothing."""
    start = time.time()
    spec = ZoneSpec.from_dict(json.loads((build / f"walk_{theme}.json").read_text("utf-8")))
    task, nowhere = walk_task(spec, still.load(build / f"walk_{theme}.eqg"),
                              f"res://zones/{theme}.glb")
    asked = build / "walk_task.json"
    asked.write_text(json.dumps(task), "utf-8")
    text, complained = run_godot(godot, project, "--fixed-fps", "60", "--script",
                                 "res://check.gd", "--", str(asked))
    found = result_of(text)
    (build / "walk_result.json").write_text(json.dumps(found, indent=1), "utf-8")
    said = [*said, *complained]
    faults = faults_of(found, said, task["expected"], nowhere)
    seconds = imported + time.time() - start
    passed_over = [line for line in said if f"Godot: {line}" not in faults]
    return row_of(theme, found, said, task["expected"], seconds, faults), faults, passed_over


def walk_themes(godot: str, run: str, themes: Sequence[str], jobs: int) -> int:
    """Build, import and walk the themes, print the table and the faults, and return the exit
    code."""
    project = make_project(run)
    with ThreadPoolExecutor(jobs) as pool:
        builds = dict(zip(themes, pool.map(lambda theme: build_zone(run, theme), themes)))
        imports = {theme: import_zone(godot, project, theme, build)
                   for theme, (build, _, _) in builds.items() if build}
        checks = {theme: pool.submit(check_zone, godot, project, theme, builds[theme][0], *said)
                  for theme, said in imports.items()}
        walked = {theme: check.result() for theme, check in checks.items()}
    rows, faults, passed_over = [], {}, {}
    for theme in themes:
        if theme in walked:
            row, faults[theme], passed_over[theme] = walked[theme]
        else:
            faults[theme] = [builds[theme][1]]
            row = row_of(theme, None, [], [], 0.0, faults[theme])
        rows.append(row)
    print(table(rows))
    for theme in themes:
        seed = builds[theme][2]
        for line in passed_over.get(theme, []):
            print(f"{theme} (seed {seed}), walked whole, so not a fault: {line}")
        for fault in faults[theme]:
            print(f"{theme} (seed {seed}): {fault}")
    failed = sum(1 for theme in themes if faults[theme])
    print(f"{len(themes) - failed} of {len(themes)} themes passed; the project is in {project}")
    return 1 if failed else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    # A build's or Godot's text can hold a character the console can't show.
    sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--name", required=True, help="The run's name; the seeds come from it")
    parser.add_argument("--themes", nargs="+", default=VALID_DUNGEON_THEMES,
                        choices=VALID_DUNGEON_THEMES, metavar="THEME")
    parser.add_argument("--jobs", type=int, default=JOBS, help="Processes at once")
    parser.add_argument("--godot", default=os.environ.get("EQ_S3D_GODOT", ""),
                        help="Godot 4.8's program (default: EQ_S3D_GODOT)")
    args = parser.parse_args(argv)
    if not args.godot or not Path(args.godot).is_file():
        print(WHERE_TO_GET_GODOT, file=sys.stderr)
        return 2
    return walk_themes(args.godot, args.name, args.themes, args.jobs)


if __name__ == "__main__":
    sys.exit(main())
