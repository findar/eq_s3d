"""Room shapes as data (roadmap step 398, S-398-Req-1 and S-398-Req-2): ``rules/shapes/``.

Today's five templates order a room's Cells exactly as the per-shape code they replaced
(``_score``, restated below), so every room draws as it did; a sixth template added in a rule
file alone draws through ``WallStyle.draw`` and holds step 396's contract. Step 400: a hewn
room is cut from the sixth's parts, so a T drawn hewn is a T and holds the contract in a
property run (S-400-Req-1), and the topology rules take their shapes from the rule files
(S-400-Req-2).
"""

from __future__ import annotations

import math
import os
import random
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from hypothesis import given, settings

from generators import outline_contract as C
from generators import shape_templates as T
from generators.outline import COMPLEXES, SHAPES
from generators.semantics import CORRIDOR_WIDTH_H
from generators.topology.graph import SHAPES as RULE_SHAPES
from generators.topology.ruleset import RuleSetError
from generators.wall_styles import STYLE_SHAPES
from tests.pbt_helpers import scaled
from tests.test_outline_contract import CASE, KNOWN, STYLES, draw_case


#: Today's five (step 398), which draw as the code before them did.
TODAY = ("blob", "long", "cut", "ell", "cross")


def _old_score(shape: str, u: float, v: float, wide: bool, su: int, sv: int) -> float:
    """``outline._score`` before step 398, the per-shape code the templates replace."""
    au, av = abs(u), abs(v)
    if shape == "cut":
        return au + av
    if shape == "cross":
        return min(au, av)
    if shape == "long":
        return av + 0.2 * au if wide else au + 0.2 * av
    if shape == "ell":
        arm_u = av if su * u >= 0 else math.hypot(u, v)
        arm_v = au if sv * v >= 0 else math.hypot(u, v)
        return min(arm_u, arm_v)
    return math.hypot(u, v)


def test_shapes_are_the_rules_templates():
    assert SHAPES == TODAY + ("bone", "tee", "clover") == tuple(T.load_templates()) == T.names()
    assert STYLE_SHAPES == ("rect",) + SHAPES
    assert RULE_SHAPES == ("auto", "rect") + SHAPES
    # Today's five keep step 398's hewn rooms: the Box's corners cut by their shares; step
    # 402's are cut from their parts.
    assert {T.template(n).facet_outline for n in TODAY} == {"box"}
    assert {T.template(n).facet_outline for n in SHAPES[len(TODAY):]} == {"parts"}
    assert T.MIN_WIDTH_H == CORRIDOR_WIDTH_H + C.CLEAR_H


def test_todays_templates_order_cells_as_the_code_did():
    """S-398-Req-2: each of today's templates' fields is the old formula, to the last bit, at
    every Box point, either way round and flipped either way."""
    rng = random.Random(398)
    pts = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(4000)]
    pts += [(0.0, 0.0), (1.0, 0.0), (0.0, -1.0), (-1.0, 1.0), (0.5, -0.5), (-0.0, 0.25)]
    u, v = np.array(pts).T
    for name in TODAY:
        tpl = T.template(name)
        for wide in (True, False):
            for su in (-1, 1):
                for sv in (-1, 1):
                    got = tpl.field(u, v, T.Placement.today(tpl, wide, su, sv))
                    want = np.array([_old_score(name, a, b, wide, su, sv) for a, b in pts])
                    assert np.array_equal(got, want), (name, wide, su, sv)


def test_round_field_is_math_hypot():
    rng = np.random.default_rng(1)
    x = rng.uniform(-1.2, 1.2, 20000) * 10.0 ** rng.integers(-6, 3, 20000)
    y = rng.uniform(-1.2, 1.2, 20000)
    x[:3], y[:3] = 0.0, (0.0, 2.0, -1.0)
    assert np.array_equal(T.hypot(x, y), [math.hypot(a, b) for a, b in zip(x, y)])


TEE = """
[sixth]
description = "A T: a bar along one long side and a stem from its middle to the other."
turn = "long_side"
mirror = true
parts = [
  { kind = "capsule", from = [-1, 0.5], to = [1, 0.5], radius = 0.5, min_width_h = 4 },
  { kind = "capsule", from = [0, -1], to = [0, 0.5], radius = 0.5, min_width_h = 4 },
]
facet = { cut = [0.20, 0.32] }
"""


def _corners(outline, box):
    """The floor's share of each corner square past half way to the Box's sides."""
    x0, y0, x1, y1 = box
    xs, ys = np.linspace(x0, x1, 81)[1:-1], np.linspace(y0, y1, 81)[1:-1]
    floor = outline.contains_grid(xs, ys)
    u, v = (xs - (x0 + x1) / 2) / ((x1 - x0) / 2), (ys - (y0 + y1) / 2) / ((y1 - y0) / 2)
    return {(su, sv): float(floor[(su * u > 0.5)[:, None] & (sv * v > 0.5)[None, :]].mean())
            for su in (-1, 1) for sv in (-1, 1)}


def test_a_sixth_template_from_data_alone(tmp_path: Path):
    """Stage D needs no code: a T in a rule file of its own loads beside today's five, draws
    through ``WallStyle.draw`` in every complex holding the contract, and reads as a T."""
    shutil.copy(T.SHAPES_DIR / "templates.toml", tmp_path)
    (tmp_path / "sixth.toml").write_text(TEE, encoding="utf-8")
    tee = T.load_templates(tmp_path)["sixth"]
    assert list(T.load_templates(tmp_path)) == ["sixth"] + list(SHAPES)
    for complex_ in COMPLEXES:
        for seed in range(6):
            r = random.Random(seed)
            case = dict(shape=tee, complex=complex_, h=6.0, w_h=r.uniform(12, 24), aspect=r.uniform(1, 2),
                        across=r.random() < 0.5, height_h=4.0, finish_t=0.5,
                        doors=[(r.choice("NSEW"), r.random()) for _ in range(r.randint(1, 3))], slots=[],
                        seed=seed)
            outline, box, doors, slots, h, height = draw_case(**case)
            new = [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                   if b.rule not in KNOWN]
            assert not new, (complex_, seed, new)
    # With no doors to pull it, a grid room at its least fill is a T, and so is a hewn room cut
    # from the parts (S-400-Req-1): the two emptiest corners are the stem's, beside each other,
    # and far emptier than the bar's.
    for complex_ in ("grid", "facet"):
        style = STYLES[complex_].at_finish(STYLES[complex_].finish[0])
        for seed in range(6):
            box = (-60.0, -40.0, 60.0, 40.0) if seed % 2 else (-40.0, -60.0, 40.0, 60.0)
            share = _corners(style.draw(box, [], [], tee, 6.0, random.Random(seed)), box)
            low, _, _, _ = order = sorted(share, key=share.get)
            assert low[0] == order[1][0] or low[1] == order[1][1], (complex_, share)
            assert (share[order[2]] + share[order[3]]) - (share[order[0]] + share[order[1]]) >= 1.0, (complex_, share)


def _tee(tmp_path: Path) -> T.ShapeTemplate:
    (tmp_path / "sixth.toml").write_text(TEE, encoding="utf-8")
    return T.load_file(tmp_path / "sixth.toml")["sixth"]


def test_a_hewn_tee_is_cut_from_its_parts(tmp_path: Path):
    """S-400-Req-1: with no doors, a hewn T is the parts' outline with its square corners cut:
    its floor is the T (the bar's half of the Box and the middle half of the rest), less the
    cuts, and holds nothing of the stem's two empty corners."""
    tee = _tee(tmp_path)
    style = STYLES["facet"].at_finish(STYLES["facet"].finish[0])
    for seed in range(8):
        box = (-60.0, -40.0, 60.0, 40.0) if seed % 2 else (-40.0, -60.0, 40.0, 60.0)
        outline = style.draw(box, [], [], tee, 6.0, random.Random(seed))
        assert 0.65 <= outline.fill(box) < 0.75, (seed, outline.fill(box))
        share = _corners(outline, box)
        assert sorted(share.values())[:2] == [0.0, 0.0], (seed, share)


def test_a_hewn_tee_holds_the_contract(tmp_path: Path):
    """S-400-Req-1: a T drawn hewn holds step 396's contract outside its known families, over
    the contract's own cases (every Box, race height, door set and slot)."""
    tee = _tee(tmp_path)
    case = {k: v for k, v in CASE.items() if k not in ("shape", "complex")}

    @settings(max_examples=scaled(100), deadline=None)
    @given(**case)
    def run(**c):
        outline, box, doors, slots, h, height = draw_case(shape=tee, complex="facet", **c)
        new = [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height) if b.rule not in KNOWN]
        assert not new, (c, new)

    run()


_RULES_SCRIPT = """
import sys
from pathlib import Path
from generators import shape_templates as T
folder = Path(sys.argv[1])
T.SHAPES_DIR = folder
from generators.topology.graph import SHAPES
from generators.topology.ruleset import RuleSetError, load_rule_set
from tests.test_topology_ruleset import MINI
assert SHAPES == ("auto", "rect", "sixth", "blob", "long", "cut", "ell", "cross", "bone", "tee", "clover"), SHAPES
room = 'kind = "lair", size = "small"}'
rules = folder / "mini.toml"
rules.write_text(MINI.replace(room, room[:-1] + ', shape = "sixth"}'), encoding="utf-8")
node = [n for n in load_rule_set(rules).rules["grow"].replace if n.id == "l"][0]
assert node.shape == "sixth", node
rules.write_text(MINI.replace(room, room[:-1] + ', shape = "star"}'), encoding="utf-8")
try:
    load_rule_set(rules)
except RuleSetError as exc:
    assert "sixth" in str(exc), exc
else:
    raise AssertionError("an unknown shape loaded")
print("ok")
"""


def test_the_topology_rules_take_a_template_from_its_file(tmp_path: Path):
    """S-400-Req-2: a template added only in a rule file is a shape a topology rule can fix a
    room to, with no code change (a fresh process, its shapes read from a temporary folder)."""
    shutil.copy(T.SHAPES_DIR / "templates.toml", tmp_path)
    (tmp_path / "sixth.toml").write_text(TEE, encoding="utf-8")
    root = Path(__file__).resolve().parent.parent
    env = dict(os.environ, PYTHONPATH=str(root))
    done = subprocess.run([sys.executable, "-c", _RULES_SCRIPT, str(tmp_path)], cwd=root, env=env,
                          capture_output=True, text=True, timeout=300)
    assert done.returncode == 0 and done.stdout.strip().endswith("ok"), (done.stdout[-500:], done.stderr[-2000:])


def test_a_bad_template_names_its_fields(tmp_path: Path):
    bad = tmp_path / "bad.toml"
    bad.write_text("""
[rect]
description = "taken"
parts = [ { kind = "ellipse", at = [0, 0], radii = [1, 1], min_width_h = 4 } ]
facet = { cut = [0.2, 0.3] }

[slant]
description = "a capsule off the axes, a part too thin, an unknown kind"
parts = [
  { kind = "capsule", from = [-1, -1], to = [1, 1], radius = 1, min_width_h = 4 },
  { kind = "ellipse", at = [0, 0], radii = [1, 1], min_width_h = 3 },
  { kind = "blob", at = [0, 0] },
]
facet = { bite = [0.4, 0.5], outline = "hull" }
""", encoding="utf-8")
    with pytest.raises(RuleSetError) as exc:
        T.load_templates(tmp_path)
    text = str(exc.value)
    for want in ("top level › rect", "slant.parts[0] › to", "slant.parts[1] › min_width_h",
                 "slant.parts[2] › kind", "slant.facet › cut", "slant.facet › outline"):
        assert want in text, text


def test_an_unknown_shape_is_refused():
    with pytest.raises(ValueError, match="shape 'star'"):
        T.template("star")


# ---------------------------------------------------------------------------
# Part numbers as bands (step 402, S-402-Req-3)
# ---------------------------------------------------------------------------

BONE = """
[bone]
description = "A dog bone: two ends drawn apart, joined by a neck."
turn = "long_side"
parts = [
  { kind = "ellipse", at = [[-0.5, -0.4], 0], radii = [[0.5, 0.7], [0.6, 0.95]], min_width_h = 4 },
  { kind = "ellipse", at = [[0.4, 0.5], 0], radii = [[0.5, 0.7], [0.6, 0.95]], min_width_h = 4 },
  { kind = "capsule", from = [-0.5, 0], to = [0.5, 0], radius = [0.5, 0.6], min_width_h = 4 },
]
facet = { cut = [0.20, 0.32] }
"""


def _bone(tmp_path: Path, text: str = BONE) -> T.ShapeTemplate:
    (tmp_path / "bone.toml").write_text(text, encoding="utf-8")
    return T.load_file(tmp_path / "bone.toml")["bone"]


def _inside(part: T.Part, written: T.Part) -> bool:
    """Is each of a drawn part's numbers within the band (or on the number) it was written as?"""
    (u0, v0, u1, v1), (ru, rv) = part.core, part.reach
    nums = {"ellipse": (u0, v0, ru, rv), "capsule": (u0, v0, u1, v1, ru)}[part.kind]
    def ok(x, w):
        return w[0] <= x <= w[1] if isinstance(w, tuple) else x == w
    return all(ok(x, w) for x, w in zip(nums, written.bands))


def test_the_smallest_box_is_the_layouts():
    from generators.semantics import ROOM_SIDE_LIMIT
    assert T.SIDE_MIN_H == ROOM_SIDE_LIMIT[0]
    assert not any(T.template(n).banded for n in TODAY)
    assert all(list(T.template(n).corners()) == [T.template(n)] for n in TODAY)


def test_bands_draw_per_room_inside_their_bands(tmp_path: Path):
    """S-402-Req-3: each band is drawn on its own, inside it, the same for the same seed, and
    differently room to room (a dog bone's two ends come out different sizes)."""
    bone = _bone(tmp_path)
    assert bone.banded and bone.parts[2].core == (-0.5, 0.0, 0.5, 0.0)
    draws = [bone.drawn(random.Random(s)) for s in range(200)]
    assert bone.drawn(random.Random(7)) == draws[7]
    assert len(set(draws)) == 200
    for d in draws:
        assert not d.banded
        assert all(_inside(p, w) for p, w in zip(d.parts, bone.parts))
    # The two ends are drawn apart: their sizes differ by up to most of the band.
    gaps = [abs(d.parts[0].reach[1] - d.parts[1].reach[1]) for d in draws]
    assert max(gaps) > 0.25 and sum(g > 0.1 for g in gaps) > 60
    # Its corners: every band at each of its ends (3 bands an end, the neck's 1).
    corners = list(bone.corners())
    assert len(corners) == 2 ** 3 * 2 ** 3 * 2 and len(set(corners)) == len(corners)
    for c in corners:
        for p, w in zip(c.parts, bone.parts):
            assert _inside(p, w)
        assert c.parts[0].reach[0] in (0.5, 0.7) and c.parts[2].reach[0] in (0.5, 0.6)


def _ends(outline, box) -> float:
    """The floor's share of the Box's left quarter over its right quarter's."""
    x0, y0, x1, y1 = box
    xs, ys = np.linspace(x0, x1, 121)[1:-1], np.linspace(y0, y1, 81)[1:-1]
    floor = outline.contains_grid(xs, ys)
    u = (xs - (x0 + x1) / 2) / ((x1 - x0) / 2)
    return float(floor[u < -0.5].mean()) / max(float(floor[u > 0.5].mean()), 1e-9)


def test_a_banded_template_draws_rooms_apart(tmp_path: Path):
    """Through ``WallStyle.draw``: the same seed draws the same room, and rooms differ in their
    proportions, one end the larger in some and the other in others."""
    bone = _bone(tmp_path)
    style = STYLES["grid"].at_finish(STYLES["grid"].finish[0])
    box = (-90.0, -40.0, 90.0, 40.0)
    ratios = []
    for seed in range(16):
        a = style.draw(box, [], [], bone, 6.0, random.Random(seed))
        b = style.draw(box, [], [], bone, 6.0, random.Random(seed))
        assert a == b, seed
        ratios.append(_ends(a, box))
    assert min(ratios) < 0.9 and max(ratios) > 1.1, ratios
    # And a template without bands draws exactly the room it draws at its own numbers.
    plain = T.template("blob")
    assert style.draw(box, [], [], plain, 6.0, random.Random(3)) == style.draw(box, [], [], "blob", 6.0, random.Random(3))


def test_a_bad_band_names_its_template_and_field(tmp_path: Path):
    flipped = BONE.replace("radii = [[0.5, 0.7], [0.6, 0.95]]", "radii = [[0.7, 0.5], [0.6, 0.95]]", 1)
    with pytest.raises(RuleSetError) as exc:
        _bone(tmp_path, flipped)
    assert "bone.parts[0] › radii" in str(exc.value) and "low <= high" in str(exc.value), str(exc.value)
    # 0.3 of a Box unit at the low end is 2.4 H across on an 8 H Box: under its 4 H.
    thin = BONE.replace("radius = [0.5, 0.6]", "radius = [0.3, 0.6]")
    with pytest.raises(RuleSetError) as exc:
        _bone(tmp_path, thin)
    assert "bone.parts[2] › min_width_h" in str(exc.value) and "2.4 H" in str(exc.value), str(exc.value)
    # An end drawn at the Box's side is cut to it: -0.7 with a 0.5 reach is 0.8 units, 3.2 H.
    near = BONE.replace("at = [[-0.5, -0.4], 0]", "at = [[-0.7, -0.4], 0]")
    with pytest.raises(RuleSetError) as exc:
        _bone(tmp_path, near)
    assert "bone.parts[0] › min_width_h" in str(exc.value), str(exc.value)
    # A capsule's ends drawn apart on both axes would leave its axis.
    slant = BONE.replace("from = [-0.5, 0], to = [0.5, 0]", "from = [-0.5, [0, 0.1]], to = [0.5, [0, 0.2]]")
    with pytest.raises(RuleSetError) as exc:
        _bone(tmp_path, slant)
    assert "bone.parts[2] › to" in str(exc.value), str(exc.value)
