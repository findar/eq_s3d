"""Site-sockets task 3 (Req 2.2-2.5; design P2, P3): the World's point Site Sockets.

On the World corpus's landscapes (recorded wilderness and outdoor-dungeon Worlds) and a few
made fresh, ``site_points`` offers points on Site-eligible ground whose Free radii are true by
placement's own ``disc_on_eligible``, in Groups inside the biome's ``gap`` and ``within``,
Groups ``spacing`` apart (spares over the hill excepted among themselves), as many as the
Dense control could ask for twice over, the same for the same inputs, and reading no Sites
control.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from generators.sites import points as pts
from generators.sites.placement import CLEAR_WIDTH, _terrain
from generators.sites.rules import SiteRules, load_sites
from generators.vegetation.placement import Ground
from generators.world import load, world_for

ROOT = Path(__file__).resolve().parent.parent
WORLDS = ROOT / "tests" / "fixtures" / "worlds"
LANDSCAPES = ("wilderness_plains", "wilderness_river", "outdoor_n", "outdoor_s", "outdoor_e",
              "outdoor_w", "outdoor_river", "outdoor_hill")
RULES = load_sites()


def _hill(world):
    hills = [s for s in world.sockets if s.kind == "hillside"]
    return hills[0].ground["footprint"] if hills else None


def _points(world, rules=RULES):
    return pts.site_points(world.terrain, world.spawn, world.recipe["seed"],
                           world.recipe["biome"], rules, hill=_hill(world))


def _text(points) -> str:
    return json.dumps([{"id": p.id, "x": p.x, "y": p.y, "z": p.z, **p.ground()} for p in points])


@pytest.fixture(scope="module", params=LANDSCAPES)
def case(request):
    world = load(WORLDS / f"{request.param}.json")
    return world, _points(world)


@pytest.fixture(scope="module", params=[1000, 1004])
def fresh(request):
    world = world_for("wilderness", request.param)
    return world, _points(world)


def _needs():
    return sorted({(r.ground.slope_deg, r.ground.radius + r.ground.margin) for r in RULES.kinds.values()})


def _outer(p) -> float:
    return min(o for s, o in _needs() if p.free[pts.slope_key(s)] >= o)


def _check_p2(world, points):
    t = _terrain(world.terrain, world.spawn[:2], ())
    g = t.ground
    for p in points:
        q = t.quad_at(p.x, p.y)
        assert q is not None and t.base[q], f"{p.id} off Site-eligible ground"
        assert p.z == g.surface_z(p.x, p.y)
        for s, _ in _needs():
            on = Ground(heights=g.heights, origin=g.origin, res=g.res, eligible=t.base & (t.slope <= s))
            r = p.free[pts.slope_key(s)]
            assert on.disc_on_eligible(p.x, p.y, r), f"{p.id}: free {r} at {s} deg is not free"
            if r < pts.FREE_CAP - pts.FREE_STEP:
                # the largest such disc, to within the rounding step
                assert not on.disc_on_eligible(p.x, p.y, r + 2 * pts.FREE_STEP), f"{p.id}: free {r} at {s}"
        assert any(p.free[pts.slope_key(s)] >= o for s, o in _needs()), f"{p.id}: no recipe fits"


def _check_p3(world, points):
    groups = RULES.biomes[world.recipe["biome"]].groups
    lo, hi = groups.within
    assert [p.rank for p in points] == list(range(len(points)))
    assert [p.id for p in points] == [f"site{k}" for k in range(len(points))]
    assert [p.hill for p in points] == sorted(p.hill for p in points), "spares over the hill come last"
    assert [p.group for p in points] == sorted(p.group for p in points)
    by = {}
    for p in points:
        by.setdefault(p.group, []).append(p)
    for g, members in by.items():
        assert len(members) <= max(groups.sizes)
        assert len({m.hill for m in members}) == 1
        for m in members:
            d = [math.hypot(m.x - o.x, m.y - o.y) for o in members if o is not m]
            if d:
                assert lo - 1e-6 <= min(d) <= hi + 0.01, f"{m.id}: nearest Group-mate {min(d):.1f}"
                assert min(d) <= groups.gap
    for a in points:
        for b in points:
            if a.rank >= b.rank:
                continue
            d = math.hypot(a.x - b.x, a.y - b.y)
            assert d >= _outer(a) + _outer(b) + CLEAR_WIDTH - 1e-6, f"{a.id}, {b.id} too close"
            if a.group != b.group and not (a.hill and b.hill):
                assert d >= groups.spacing - 1e-6, f"{a.id}, {b.id}: Groups {d:.0f} u apart"


def _check_count(world, points):
    t = _terrain(world.terrain, world.spawn[:2], ())
    want = pts.offer_count(RULES, world.recipe["biome"], float(t.reached.sum()) * t.ground.res ** 2)
    assert len(points) == want


def test_p2_points_stand_on_eligible_ground_with_true_free_radii(case):
    _check_p2(*case)


def test_p3_points_come_in_groups_within_gap_and_spacing(case):
    _check_p3(*case)


def test_enough_points_for_dense_twice_over(case):
    _check_count(*case)


def test_groups_start_on_any_gap_left():
    """Step 35 task 11: a Group's first point is drawn from the ground still clear of every
    Group, so a nearly packed zone still gets its count (192 random starts left seeds 1 and 3
    one or two short)."""
    short = []
    for seed in range(1000, 1100):
        world = world_for("wilderness", seed)
        t = _terrain(world.terrain, world.spawn[:2], ())
        want = pts.offer_count(RULES, world.recipe["biome"], float(t.reached.sum()) * t.ground.res ** 2)
        got = sum(1 for s in world.sockets if s.kind == "site")
        if got != want:
            short.append((seed, got, want))
    assert not short, short


def test_fresh_landscapes_hold_p2_p3_and_the_count(fresh):
    _check_p2(*fresh)
    _check_p3(*fresh)
    _check_count(*fresh)


def test_the_corpus_has_groups_and_spares_over_the_hill():
    # A spare over the hill is the corpus's to hold, not each outdoor World's: at the 1800 u
    # host zone (step 42) 18 of 200 seeds reach the hill. Since step 72 task 2 (an extra
    # farmstead start off the approach; 22 -> 23 of 200 seeds) outdoor_hill's points (seed
    # 29) fill up off the hill, and outdoor_river's spare is the corpus's (its recipe
    # ``covers`` it: record_worlds takes the first seed that has one). test_world's
    # 1200 u case keeps one per build at the old zone.
    sized, over = {}, []
    for name in LANDSCAPES:
        world = load(WORLDS / f"{name}.json")
        points = _points(world)
        if name.startswith("outdoor"):
            over += [name for p in points if p.hill]
            poly = _hill(world)
            assert all(p.hill == pts._inside(poly, p.x, p.y) for p in points)
        else:
            assert not any(p.hill for p in points)
        for p in points:
            sized[p.group, name] = sized.get((p.group, name), 0) + 1
    assert "outdoor_river" in over
    assert max(sized.values()) >= 2


def test_same_inputs_same_text_and_the_seed_moves_them(case):
    world, points = case
    assert _text(_points(world)) == _text(points)
    other = pts.site_points(world.terrain, world.spawn, world.recipe["seed"] + 1, world.recipe["biome"],
                            RULES, hill=_hill(world))
    assert _text(other) != _text(points)


def test_no_sites_control_or_inhabitant_is_read(monkeypatch):
    world = load(WORLDS / "wilderness_plains.json")
    want = _text(_points(world))

    def boom(*a, **k):
        raise AssertionError("site_points read a Sites control or Inhabitant")
    for name in ("density", "draw_inhabitant", "draw_kind", "kind_chances", "kind_weights",
                 "inhabitant_chances", "recipe_for"):
        monkeypatch.setattr(SiteRules, name, boom)
    assert _text(_points(world)) == want


def test_a_biome_without_groups_is_refused():
    from dataclasses import replace
    rules = replace(RULES, biomes={"plains": replace(RULES.biomes["plains"], groups=None)})
    world = load(WORLDS / "wilderness_plains.json")
    with pytest.raises(ValueError, match="groups"):
        _points(world, rules)


def _farm_fit_seeds(zone_type, seeds, size=None):
    """How many of ``seeds`` offer a usable point a farmstead fits (an outdoor dungeon's after
    its rooms attach, the Kept_Clear applied), the farmsteads Normal builds there, and how many
    Worlds' first point (rank 0) fits one."""
    from generators import stages
    from generators.sites import placement as sp
    from tests.test_attach_hillside import attach

    farm = RULES.kinds["farmstead"].ground
    key, outer = pts.slope_key(farm.slope_deg), farm.radius + farm.margin
    fit = built = first = 0
    for seed in seeds:
        world = world_for(zone_type, seed, zone_size=size)
        p0 = next(s for s in world.sockets if s.kind == "site" and s.ground["rank"] == 0)
        first += p0.ground["free"].get(key, 0.0) >= outer
        if zone_type == "outdoor_dungeon":
            world = stages.apply_edits(world, [attach(world)])
        points = [s for s in world.sockets if s.kind == "site"]
        ground = world.socket("ground")
        keep = [tuple(s) for s in ground.ground.get("keep_clear", ())]
        fit += any(p.ground["free"].get(key, 0.0) >= outer
                   and all(sp.gap((p.x, p.y, p.x, p.y, outer), k) >= 0 for k in keep)
                   for p in sp.usable_points(points, RULES, keep))
        out = sp.place_sites(world.terrain, ground, seed, control="normal", rules=RULES, points=points)
        built += sum(s.kind == "farmstead" for s in out.sites)
    return fit, built, first


@pytest.mark.slow
def test_outdoor_dungeons_fit_farmsteads_as_often_as_a_wilderness_their_size():
    """S-60-Req-2 over seeds 1-39: an outdoor dungeon offers a point a farmstead fits on as
    many seeds as a wilderness of its size does, within the two-share band
    (``site_survey.share_band``, one comparison: z 1.96). Step 13 found 1 of 39, master before
    step 60 28 against 34; the first starts now offer each recipe's
    ground, the biggest first, so every World's first point fits a farmstead (each seed here
    has the room). That pins the cause: the band alone holds master's 28 against its own
    wilderness's 34. Since step 72 (S-72-Req-2) every seed keeps one past the rooms'
    Kept_Clear: a farmstead start on the approach is followed by one off it (seed 29 lost its
    only one there). The farmsteads built are counted alongside (the step 60 task 2 commit), not
    asserted: one or two Sites a zone at Normal."""
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from site_survey import share_band

    n = 39
    size = float(world_for("outdoor_dungeon", 1).recipe["zone_size"])
    od = _farm_fit_seeds("outdoor_dungeon", range(1, n + 1))
    wild = _farm_fit_seeds("wilderness", range(1, n + 1), size)
    lo, hi = share_band({"fit": wild[0], "miss": n - wild[0]}, "fit", n, 1.96)
    assert lo <= od[0] / n <= hi, (od, wild, lo, hi)
    assert od[2] == wild[2] == n, (od, wild)
    assert od[0] == n, od


def test_seed_29_keeps_a_farmstead_point_off_the_approach():
    """Step 72 task 2 (S-72-Req-2, P-7-54): outdoor-dungeon seed 29's one farmstead point
    stood on the approach, under the Apron's Kept_Clear once the rooms attach. A farmstead
    start where an Apron can lie (``approach_band``, since step 94) is now followed by one
    more off it, so a usable point still fits a
    farmstead after the Kept_Clear. Its first point stays where it was (the corpus's point
    under a Kept_Clear, ``test_site_placement.POINT_WORLDS``)."""
    assert _farm_fit_seeds("outdoor_dungeon", [29])[0] == 1


def _apron_in_band(race, rooms, seed):
    """The outdoor dungeon's Apron Kept_Clear capsule and the points' ``approach_band`` for
    its World."""
    import generators.outdoor_dungeon as od
    from generators import stages

    spec = od.outdoor_dungeon_spec("clear", seed, room_count=rooms, dungeon_race=race)
    world = getattr(spec, od.AREA_ATTR)
    hill = next(s for s in world.sockets if s.kind == "hillside")
    e = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
    apron = stages.entrance_keep_clear(world, hill, e, spec)[1]
    band = pts.approach_band(hill.ground["footprint"], world.spawn[:2], world.terrain.res)
    return apron, band


@pytest.mark.parametrize("race,rooms,seed", [
    ("", 5, 3), ("", 5, 11), ("", 5, 18), ("", 30, 8), ("froglok", 30, 8), ("sarnak", 30, 8),
    ("troll", 5, 3), ("giant", 5, 16), pytest.param("giant", 30, 33, marks=pytest.mark.slow),
    ("dragon", 30, 28)])
def test_every_races_apron_stays_inside_the_cleared_approach(race, rooms, seed):
    """Step 86 task 1 (S-86-Req-1, P-7-60), and step 94 task 2 (S-94-Req-2, P-7-63, P-7-64):
    the Apron's Kept_Clear lies inside the approach band, which is read off the Apron's own
    measure (``approach_band``: its line on the footprint, its Tunnel within the planner's
    bar, ``APRON_REACH + 1`` rows past the portal, the widest Mouth the host's races draw),
    not off seeds: step 86's 228 u was the widest of seeds 1-39. Both ends of the capsule are
    inside the band's region and its radius is within the band's. These are each race's
    widest Aprons across the approach over seeds 1-39 at 5, 8, 12 and 30 rooms (human 30 seed
    8: 378 u; giant 30 seed 33: 1068 u), the default host's (seeds 3 and 11, 228 u) and the
    Apron that ends nearest the band's end (seed 18: its portal 140 u past the hill's foot)."""
    (x0, y0, x1, y1, r), band = _apron_in_band(race, rooms, seed)
    assert band.distance(x0, y0) == 0.0 and band.distance(x1, y1) == 0.0, (band, x0, y0, x1, y1)
    assert r <= band.radius, (r, band.radius)


def test_a_start_past_where_an_apron_can_end_stays_on_the_approach():
    """Step 94 task 2 (S-94-Req-2, P-7-63): the band ended at the Spawn, past where any Apron
    can end, so a start out on the approach beyond the Apron's reach was followed by another
    off it. The band now ends where an Apron can: on the approach's line, a disc whose edge
    stands past the band's end keeps clear of every Apron, and one reaching back over it
    doesn't."""
    hill = [(400.0 * math.cos(2 * math.pi * k / 64), 400.0 * math.sin(2 * math.pi * k / 64))
            for k in range(64)]
    spawn, res, outer = (0.0, 1250.0), 40.0, 100.0
    band = pts.approach_band(hill, spawn, res)
    end = band.end(0.0)
    lane = pts._off_approach(hill, spawn, outer, res)
    past = end + band.radius + outer
    assert past < spawn[1] + 228.0 + outer      # inside step 86's band, round the Spawn
    assert lane(0.0, past + 1.0)
    assert not lane(0.0, past - 1.0)
    # Across the line the band's edge is where a Tunnel can leave a room.
    assert lane(band.c_hi + band.radius + outer + 1.0, 0.0)
    assert not lane(band.c_hi + band.radius + outer - 1.0, 0.0)


def test_giant_8_seed_3s_first_start_past_the_aprons_end_stays():
    """Step 94 task 2 (P-7-63) on a World: giant 8 seed 3's first start (site0, a farmstead
    start) stands out on the approach 98 u short of the Spawn, inside step 86's band, which
    ran to the Spawn, but 700 u past where any Apron can end at its offset. It no longer
    calls for another start off the approach."""
    import generators.outdoor_dungeon as od

    request, zone = od.host_for(8, "giant")
    world = world_for("outdoor_dungeon", 3, landform=request, zone_size=zone)
    hill = _hill(world)
    band = pts.approach_band(hill, world.spawn[:2], world.terrain.res)
    site0 = world.socket("site0")
    a, c = band.frame(site0.x, site0.y)
    assert band.c_lo <= c <= band.c_hi and a > band.end(c)
    farm = RULES.kinds["farmstead"].ground
    assert pts._off_approach(hill, world.spawn[:2], farm.radius + farm.margin,
                             world.terrain.res)(site0.x, site0.y)
