"""S-432 task 9: three walk-gate faults step 432's layouts reached on seeds 21-80.

Each is the gate's dungeon (12 rooms, moderate) at its seed, as ``scripts/heavy.py`` sweeps
it. The faults were in the room's Outline or its placed Features, so the plan alone shows
each one's cause; the room's gate verdict on the built mesh shows the fault itself is gone.

* goblin 67, room_1, "open seam": ``outline._close_holes`` collapsed a pinhole onto its first
  vertex, 0.16 u off a Throat's line, and turned the fan of the Cell beside it over; a slime
  pool cut through the folded fan left an open seam in the floor.
* gnoll 44, room_10, "wall across throat": two W doors' link Throats ended 0.0104 u apart,
  just over ``SNAP``, and the hairline Cells between their sides folded back on themselves.
* temple 34, room_9, "no walkable path from the core to throat": a dais took a Bridge slot's
  link Throat whole, and its top, fanned from its own middle, held no face in the Throat.
* froglok 17, room_3 (S-439), the same: a 1.39 u Throat sliver held no cell centre (the
  nearest 0.008 u off its side), so the placer's check saw no floor of its own to keep.
"""

import copy

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, shell_report
from core.ter import TerFile
from exporters.eq.read import ter_bytes_from_eqg
from generators.builder import ZoneBuilder
from generators.outline import _fans_sound
from generators.pipeline import _with_decor
from generators.room_layouts import CELL

CASES = [("goblin", "", 67, "room_1"), ("gnoll", "", 44, "room_10"), ("", "temple", 34, "room_9"),
         ("froglok", "", 17, "room_3")]


def _spec(race: str, theme: str, seed: int):
    plan = ZonePlan(name=f"g{race or theme}{seed}", zone_type="dungeon", dungeon_race=race,
                    dungeon_theme=theme, room_count=12, verticality="moderate").validate()
    return plan_to_spec(plan, seed=seed)


@pytest.fixture(scope="module", params=CASES, ids=lambda c: f"{c[0] or c[1]}{c[2]}")
def case(request):
    race, theme, seed, rid = request.param
    return request.param, _spec(race, theme, seed)


def test_every_cell_fans_sound(case):
    """goblin 67 and gnoll 44's causes: every Cell's fan keeps its winding."""
    (_r, _t, _s, rid), spec = case
    room = next(r for r in spec.rooms if r.id == rid)
    o = room.outline
    assert [c for c in o.cells if not _fans_sound(o.verts, c)] == []


def test_no_dais_takes_a_throat_whole(case):
    """temple 34's cause: a dais leaves floor of the room's own in every Throat."""
    (_r, _t, _s, rid), spec = case
    room = next(r for r in spec.rooms if r.id == rid)
    for f in room.features:
        if f.kind != "dais":
            continue
        xs, ys = [p[0] for p in f.plan], [p[1] for p in f.plan]
        for t in room.outline.throats:
            # A sample every half cell, the sliver narrower than a cell included (froglok 17).
            gx, gy = np.meshgrid(np.arange(t[0] + CELL / 4, t[2], CELL / 2),
                                 np.arange(t[1] + CELL / 4, t[3], CELL / 2))
            if not gx.size:
                continue
            under = (gx >= min(xs)) & (gx <= max(xs)) & (gy >= min(ys)) & (gy <= max(ys))
            assert not under.all(), (f.plan, t)


def test_the_room_passes_the_gate(case, tmp_path):
    """The fault itself: the named room's gate verdict on the built mesh."""
    (_r, _t, _s, rid), spec = case
    built = ZoneBuilder(_with_decor(copy.deepcopy(spec))).build(output_dir=tmp_path, write_glb=False)
    data, name = ter_bytes_from_eqg(built.eqg_path)
    shell = shell_report(TerFile.from_bytes(data, name=name), built.spec, AgentModel(), True,
                         zone_name=name)
    assert [(o.room_id, o.reason) for o in shell.outlines if not o.ok] == []
