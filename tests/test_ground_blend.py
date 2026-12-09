"""Ground blend (step 268, S-268-Req-1): where two wilderness ground layers meet, the
quad between fades from one texture to the other per vertex, as stock's ``MPLBlend``
materials do (S-247's survey: beastdomain's ``beaststone2dirt``).

The TER's own checks run on ``build_wilderness_ter`` (no archive); the reference read of
a stock blend zone needs ``EQ_PATH``.
"""

from __future__ import annotations

import numpy as np
import pytest

from core.ter import (
    PROP_DIFFUSE,
    PROP_DIFFUSE1,
    PROP_TYPE_STRING,
    SHADER_BLEND,
    TerFile,
)
from generators.textures.library import kind
from generators.wilderness.biome import load_biome_kit
from generators.wilderness.build import (
    BLEND_ORDER,
    FOOT_LAYERS,
    FOOT_REACH,
    NEUTRAL_COLOR,
    UV_REPEAT,
    PATH_REGIONS,
    ROCK_REGIONS,
    _grid_faces,
    _quad_materials,
    _shown_materials,
    WALL_DEGREES,
    blend_order,
    ground_blend,
    settle_blend,
    synthesize_landscape,
    build_wilderness_ter,
    grid_heights,
    landscape_for,
    wall_quads,
    welded,
    wilderness_spec,
)

SEEDS = (224, 31337)


@pytest.fixture(scope="module", params=SEEDS)
def blend_build(request):
    spec = wilderness_spec("blend", request.param)
    land = landscape_for(spec)
    kit = load_biome_kit("plains")
    ter = build_wilderness_ter(spec, "ter_blend", 2)
    return spec, land, kit, ter


def _textures(mat):
    return {p.name: p.value_s for p in mat.properties if p.type == PROP_TYPE_STRING}


def _shown(ter, poly, vertex):
    """The texture a polygon shows at one of its vertices."""
    mat = ter.materials[poly.material]
    tex = _textures(mat)
    if mat.shader != SHADER_BLEND:
        return tex[PROP_DIFFUSE]
    return tex[PROP_DIFFUSE] if ter.vertices[vertex].su == 1.0 else tex[PROP_DIFFUSE1]


def test_every_ground_meeting_fades(blend_build):
    """Where two ground layers meet, each quad keeps its own layer as its first texture
    (plain only where every corner shows it, else a blend), and the two quads show the
    same texture at both ends of the edge they share (no hard line), but at a vertex
    where three layers meet (held or shown round it), or on a quad whose corners show
    three layers (step 358: it fades between two and shows the third as one of its own
    family, test_dirt_fades_into_dry_grass). A
    wall quad (over 75 degrees) takes no part: it cuts hard (step 272). The rock of a
    cliff or the mountain rim is a layer too (S-334-Req-1: the user's "still see a clear
    delineation" was dirt cut hard against a 20 to 30 degree cliff, seed 31337)."""
    spec, land, kit, ter = blend_build
    nx, ny = land.synth.heights.shape
    qm = _shown_materials(land, kit, spec.seed).copy()
    wall = wall_quads(grid_heights(land, kit), float(land.synth.resolution))
    vshown = ground_blend(_quad_materials(land, kit, spec.seed), kit, wall).shown
    qm[wall] = "wall"
    order = blend_order(kit)
    rank = {m: len(order) - i for i, m in enumerate(order)}
    tex = {m: spec.materials[m].texture for m in order if m in spec.materials}
    faces = _grid_faces(ter, nx, ny)
    corners = lambda i, j: (i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1)

    def poly(i, j):
        return ter.polygons[faces[2 * (i * (ny - 1) + j)]]

    def shown_at(i, j):
        """The textures quad (i, j) shows at its corners (its own included)."""
        out = {tex[qm[i, j]]}
        for t in (2 * (i * (ny - 1) + j), 2 * (i * (ny - 1) + j) + 1):
            p = ter.polygons[faces[t]]
            out |= {_shown(ter, p, k) for k in (p.v1, p.v2, p.v3)}
        return out

    def layers_at(g):
        """The ground layers round grid vertex ``g``: the layer each gentle ground quad
        round it holds and the texture each shows there (a wall quad takes no part)."""
        gi, gj = divmod(g, ny)
        out = set()
        for qi in (gi - 1, gi):
            for qj in (gj - 1, gj):
                if not (0 <= qi < nx - 1 and 0 <= qj < ny - 1) or qm[qi, qj] not in rank:
                    continue
                out.add(tex[qm[qi, qj]])
                for t in (2 * (qi * (ny - 1) + qj), 2 * (qi * (ny - 1) + qj) + 1):
                    p = ter.polygons[faces[t]]
                    out |= {_shown(ter, p, k) for k, v in zip((p.v1, p.v2, p.v3),
                                                              _tri_grid(t, ny)) if v == g}
        return out

    rock_regions = {kit.regions[k].material for k in ROCK_REGIONS}
    meetings = three = rocky = faded = 0
    for (di, dj) in ((1, 0), (0, 1)):
        for i in range(nx - 1 - di):
            for j in range(ny - 1 - dj):
                a, b = qm[i, j], qm[i + di, j + dj]
                if a == b or a not in rank or b not in rank:
                    continue
                meetings += 1
                rocky += bool({a, b} & rock_regions)
                # Each quad's material: plain when every corner shows its own layer, else
                # its own layer fading into the one its other corners show (since step
                # 345 a vertex shows a soft layer only where two of its quads hold it,
                # so a lone quad may give way to the ground round it entirely).
                for q in ((i, j), (i + di, j + dj)):
                    mat = ter.materials[poly(*q).material]
                    assert _textures(mat)[PROP_DIFFUSE] == tex[qm[q]], q
                    faded += mat.shader == SHADER_BLEND
                    if mat.shader != SHADER_BLEND:
                        assert shown_at(*q) == {tex[qm[q]]}, q
                li, lj = i, j
                hi, hj = i + di, j + dj
                # The shared edge's two grid vertices show one texture on both sides.
                shared = set(corners(li, lj)) & set(corners(hi, hj))
                gid = {}
                for q in ((li, lj), (hi, hj)):
                    for t in (2 * (q[0] * (ny - 1) + q[1]), 2 * (q[0] * (ny - 1) + q[1]) + 1):
                        p = ter.polygons[faces[t]]
                        for k, g in zip((p.v1, p.v2, p.v3), _tri_grid(t, ny)):
                            if g in shared:
                                gid.setdefault(g, set()).add(_shown(ter, p, k))
                # Only where three layers meet round a corner can one of them not reach
                # both quads (each fades between two textures at most): with two layers
                # alone there, both quads show the vertex's one layer.
                for g, s in gid.items():
                    if len(s) > 1:
                        three += 1
                        assert (len(layers_at(g)) > 2
                                or len(set(vshown[li, lj])) > 2
                                or len(set(vshown[hi, hj])) > 2), ((li, lj), (hi, hj), g, gid)
    assert meetings > 100
    assert three < meetings / 10
    assert faded > meetings      # most meetings fade on both sides
    assert rocky > 20


def test_a_wall_cuts_hard(blend_build):
    """Step 272 (S-247's design: "cut hard only where the face is a wall (over 75°)"): no
    blend quad is steeper than 75 degrees, and a quad fades only towards a layer a gentle
    quad round that corner shows, never one only a wall shows; the quads at a wall's foot
    then keep a hard line."""
    spec, land, kit, ter = blend_build
    nx, ny = land.synth.heights.shape
    h = grid_heights(land, kit)
    res = float(land.synth.resolution)
    wall = wall_quads(h, res)
    assert wall.any()
    ha, hb, hc, hd = h[:-1, :-1], h[1:, :-1], h[1:, 1:], h[:-1, 1:]
    deg = np.degrees(np.arctan(np.maximum(np.hypot(hb - ha, hc - hb),
                                          np.hypot(hc - hd, hd - ha)) / res))
    assert np.array_equal(wall, deg > WALL_DEGREES)
    qm = _quad_materials(land, kit, spec.seed)
    order = blend_order(kit)
    rank = {m: len(order) - i for i, m in enumerate(order)}
    faces = _grid_faces(ter, nx, ny)
    blend = {m.index for m in ter.materials if m.shader == SHADER_BLEND}
    on_blend = np.zeros(wall.shape, bool)
    foot = 0
    for i in range(nx - 1):
        for j in range(ny - 1):
            p = ter.polygons[faces[2 * (i * (ny - 1) + j)]]
            on_blend[i, j] = p.material in blend
            if qm[i, j] not in rank or wall[i, j]:
                continue
            for ci, cj in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                round_ = [(a, b) for a in (ci - 1, ci) for b in (cj - 1, cj)
                          if 0 <= a < nx - 1 and 0 <= b < ny - 1 and qm[a, b] in rank]
                gentle = max(rank[qm[q]] for q in round_ if not wall[q])
                if max(rank[qm[q]] for q in round_) > gentle == rank[qm[i, j]]:
                    foot += 1                   # a corner only a wall lends a layer to
    assert not (on_blend & wall).any()
    assert foot > 0
    # Each blend quad fades only where a gentle quad round the corner shows another layer.
    for i, j in zip(*np.nonzero(on_blend)):
        t = 2 * (i * (ny - 1) + j)
        for k in (t, t + 1):
            p = ter.polygons[faces[k]]
            for v, (gi, gj) in zip((p.v1, p.v2, p.v3), (divmod(g, ny) for g in _tri_grid(k, ny))):
                if ter.vertices[v].su == 0.0:
                    round_ = [(a, b) for a in (gi - 1, gi) for b in (gj - 1, gj)
                              if 0 <= a < nx - 1 and 0 <= b < ny - 1]
                    # Another layer (higher, or since step 345 a lower one where the
                    # quad's own layer is too thin at that corner to show).
                    assert any(qm[q] in rank and not wall[q] and qm[q] != qm[i, j]
                               for q in round_), (i, j, gi, gj)


def test_a_wall_stands_on_dirt(blend_build):
    """S-321-Req-1: grass never runs flat into a wall, as stock's never does (South
    Karana's walls stand on dirt, the line on the crease): every grass or dry grass quad
    is more than ``FOOT_REACH[0]`` quads from a wall, the dirt between cuts hard at the
    wall (step 272) and the grass beyond it fades into the dirt (step 268)."""
    spec, land, kit, ter = blend_build
    nx, ny = land.synth.heights.shape
    wall = wall_quads(grid_heights(land, kit), float(land.synth.resolution))
    qm = _quad_materials(land, kit, spec.seed)
    soft = np.isin(qm, [kit.ground[k].material for k in FOOT_LAYERS])
    dirt = kit.ground["dirt"].material
    lo, hi = FOOT_REACH
    near = np.zeros_like(wall)
    for _ in range(lo):
        pad = np.pad(near | wall, 1)
        near = np.logical_or.reduce([pad[a:a + wall.shape[0], b:b + wall.shape[1]]
                                     for a in range(3) for b in range(3)])
    assert not (soft & near & ~wall).any()
    assert ((qm == dirt) & near & ~wall).sum() > 20
    faces = _grid_faces(ter, nx, ny)
    names = [ter.materials[ter.polygons[faces[2 * q]].material].name
             for q in range((nx - 1) * (ny - 1))]
    faded = {n for n in names if n.endswith("2" + dirt)}
    assert faded, "no grass fades into a wall's dirt"


def test_a_wall_keeps_its_texture_shape(blend_build):
    """S-321-Req-1: a wall's texture is laid in its own plane at the ground's repeat
    (a box projection per triangle, as stock's cliffs read), so no wall triangle
    stretches it more than sqrt(2) / sin(75 degrees) (1.46); laid flat on the map, as
    before step 321, a 75-degree wall stretched it 3.9 times and the rim's 84-degree
    walls 10 times. The ground keeps its planar UVs."""
    _, land, kit, ter = blend_build
    nx, ny = land.synth.heights.shape
    wall = wall_quads(grid_heights(land, kit), float(land.synth.resolution))
    faces = _grid_faces(ter, nx, ny)
    pos = np.column_stack([ter.column(k) for k in "xyz"])
    uv = np.column_stack([ter.column("u"), ter.column("v")])
    stretch = []
    for q in np.nonzero(wall.ravel())[0]:
        for t in (2 * q, 2 * q + 1):
            p = ter.polygons[faces[t]]
            a, b, c = pos[[p.v1, p.v2, p.v3]]
            e1, e2 = b - a, c - a
            n = np.cross(e1, e2)
            x = e1 / np.linalg.norm(e1)
            y = np.cross(n / np.linalg.norm(n), x)
            frame = np.array([[e1 @ x, e1 @ y], [e2 @ x, e2 @ y]])
            d = uv[[p.v2, p.v3]] - uv[p.v1]
            s = np.linalg.svd(np.linalg.solve(frame, d), compute_uv=False)
            stretch.append(s[0] / s[1])
            assert s[0] * UV_REPEAT == pytest.approx(1.0)        # the ground's repeat
    assert len(stretch) > 50
    assert max(stretch) <= np.sqrt(2) / np.sin(np.radians(WALL_DEGREES)) + 1e-6
    plain = np.ones(len(ter.polygons), bool)
    plain[faces[np.repeat(np.nonzero(wall.ravel())[0] * 2, 2) + np.tile([0, 1], int(wall.sum()))]] = False
    vi = np.unique(np.stack([ter.column(k) for k in ("v1", "v2", "v3")], 1)[plain])
    assert np.allclose(uv[vi], pos[vi, :2] / UV_REPEAT)


@pytest.mark.parametrize("seed", SEEDS)
def test_a_path_fades_into_the_ground(seed):
    """Step 274 (S-247's design table: a path over ground takes "the same blend, the path
    as the second texture"): the zone line's road keeps its quads, and every gentle ground
    quad beside it, as laid (``_shown_materials``: since step 358 a quad whose own layer
    shows at none of its corners is laid as the layer it fades from), fades from its own
    texture into the road's."""
    spec = wilderness_spec("blend", seed, {"N": "zoneline"})
    land = landscape_for(spec)
    kit = load_biome_kit("plains")
    ter = build_wilderness_ter(spec, "ter_blend", 2)
    nx, ny = land.synth.heights.shape
    laid = _quad_materials(land, kit, spec.seed)
    qm = _shown_materials(land, kit, spec.seed)
    wall = wall_quads(grid_heights(land, kit), float(land.synth.resolution))
    road = kit.regions[PATH_REGIONS[0]].material
    ground = {kit.ground[k].material for k in BLEND_ORDER}
    faces = _grid_faces(ter, nx, ny)
    mat_at = lambda i, j: ter.materials[ter.polygons[faces[2 * (i * (ny - 1) + j)]].material]
    beside = set()
    for di, dj in ((1, 0), (0, 1)):
        for i in range(nx - 1 - di):
            for j in range(ny - 1 - dj):
                p, q = (i, j), (i + di, j + dj)
                for r, g in ((p, q), (q, p)):
                    if qm[r] == road and qm[g] in ground and not wall[r] and not wall[g]:
                        beside.add(g)
    assert len(beside) > 20
    for i, j in beside:
        mat = mat_at(i, j)
        assert mat.shader == SHADER_BLEND, (i, j)
        assert _textures(mat)[PROP_DIFFUSE] == spec.materials[qm[i, j]].texture
    assert any(_textures(mat_at(i, j))[PROP_DIFFUSE1] == spec.materials[road].texture
               for i, j in beside)
    for i, j in zip(*np.nonzero(laid == road)):
        assert mat_at(i, j).name == road                # the road keeps its quads


def _tri_grid(t: int, ny: int):
    """Grid vertices of grid triangle ``t`` in the TER's winding (``_is_grid_tri``)."""
    qi, qj = divmod(t // 2, ny - 1)
    a, b = qi * ny + qj, (qi + 1) * ny + qj
    return (a, b, b + 1) if t % 2 == 0 else (a, b + 1, a + 1)


def test_blend_materials_are_stock_shaped(blend_build):
    """Each blend material: stock's NoBump blend shader, its two textures, a fallback,
    stock's shine; a version 3 TER with every vertex coloured stock's neutral grey."""
    spec, _, _, ter = blend_build
    assert ter.version == 3
    blends = [m for m in ter.materials if m.shader == SHADER_BLEND]
    assert blends
    for m in blends:
        props = {p.name: p for p in m.properties}
        assert set(props) == {"e_TextureDiffuse0", "e_TextureDiffuse1", "e_TextureFallback0",
                              "e_fShininess0"}
        assert props["e_TextureFallback0"].value_s == props["e_TextureDiffuse0"].value_s
        assert props["e_fShininess0"].type == 0 and props["e_fShininess0"].value_f == 12.0
    assert set(ter.column("color").tolist()) == {NEUTRAL_COLOR}


def test_weights_are_binary_and_only_on_blend_quads(blend_build):
    """A blend vertex's weight is 0 or 1 in su with sv = 1 - su, as stock's; every
    other vertex carries no second UV; the copies sit on the grid's own points."""
    _, land, _, ter = blend_build
    nx, ny = land.synth.heights.shape
    blend = {m.index for m in ter.materials if m.shader == SHADER_BLEND}
    on_blend = np.zeros(len(ter.vertices), bool)
    for p in ter.polygons:
        if p.material in blend:
            on_blend[[p.v1, p.v2, p.v3]] = True
    su, sv = ter.column("su"), ter.column("sv")
    assert set(su[on_blend].tolist()) == {0.0, 1.0}
    assert np.array_equal(sv[on_blend], 1.0 - su[on_blend])
    assert not su[~on_blend].any() and not sv[~on_blend].any()
    # A grid vertex carries a weight only when no plain quad uses it (step 283's fold).
    blend_only = on_blend.copy()
    for p in ter.polygons:
        if p.material not in blend:
            blend_only[[p.v1, p.v2, p.v3]] = False
    assert np.array_equal(on_blend[:nx * ny], blend_only[:nx * ny])
    # The gate's welded view puts every copy back on its grid vertex.
    w = welded(ter, nx, ny)
    assert max(max(p.v1, p.v2, p.v3) for p in w.polygons[:2 * (nx - 1) * (ny - 1)]) < nx * ny
    pos = np.column_stack([ter.column(k) for k in "xyz"])
    for p, q in zip(ter.polygons, w.polygons):
        for a, b in ((p.v1, q.v1), (p.v2, q.v2), (p.v3, q.v3)):
            assert np.array_equal(pos[a], pos[b])


@pytest.mark.parametrize("edges", [None, {"N": "zoneline"}])
@pytest.mark.parametrize("seed", SEEDS)
def test_no_unused_vertex(seed, edges):
    """S-283-Req-1: every vertex of a wilderness TER is on a triangle, as stock's are,
    with and without a zone line; the grid keeps its (i, j) indexing."""
    spec = wilderness_spec("blend", seed, edges=edges)
    ter = build_wilderness_ter(spec, "ter_blend", 2)
    nx, ny = landscape_for(spec).synth.heights.shape
    used = np.zeros(len(ter.vertices), bool)
    used[np.concatenate([ter.column(k) for k in ("v1", "v2", "v3")])] = True
    assert used.all(), int((~used).sum())
    assert (_grid_faces(ter, nx, ny) >= 0).all()


def test_ter_round_trips(blend_build):
    _, _, _, ter = blend_build
    again = TerFile.from_bytes(ter.to_bytes())
    assert again.version == 3
    for name in ("x", "y", "z", "u", "v", "su", "sv", "color", "v1", "v2", "v3", "material"):
        assert np.array_equal(again.column(name), ter.column(name)), name
    assert [(m.name, m.shader, [(p.name, p.type, p.value_s, p.value_f) for p in m.properties])
            for m in again.materials] == \
           [(m.name, m.shader, [(p.name, p.type, p.value_s, p.value_f) for p in m.properties])
            for m in ter.materials]


def test_outdoor_dungeon_hosts_blend():
    """An outdoor dungeon's host terrain fades as a wilderness does (step 271:
    ``outdoor_dungeon.build_outdoor_ter`` carries the blend through the Apron, checked in
    ``test_entrance.py``)."""
    spec = wilderness_spec("blend", SEEDS[0])
    plain = build_wilderness_ter(spec, "ter_blend", 2)
    spec.wilderness["dungeon"] = {}
    ter = build_wilderness_ter(spec, "ter_blend", 2)
    assert ter.version == 3
    assert any(m.shader == SHADER_BLEND for m in ter.materials)
    assert ter.to_bytes() == plain.to_bytes()


def test_reads_back_as_stock_blend_reads():
    """Our reader on stock's beastdomain (``.ter`` version 3) reads a blend material as we
    write one: the same property names and types, the weight binary in su with sv = 1 - su,
    and the texture UV (u, v) the tiling."""
    from core.pfs import PfsArchive
    from generators.decor.stock import eq_path_from_env

    eq = eq_path_from_env()
    if eq is None:
        pytest.skip("EQ_PATH is not set (no EQ install to read)")
    arc = PfsArchive.from_file(eq / "beastdomain.eqg")
    stock = TerFile.from_bytes(arc.get("ter_beastdomain.ter"))
    assert stock.version == 3
    ref = next(m for m in stock.materials if m.name == "beaststone2dirt")
    assert ref.shader == SHADER_BLEND
    mat = stock.column("material")
    tri = np.stack([stock.column(k) for k in ("v1", "v2", "v3")], 1)[mat == ref.index]
    vi = np.unique(tri)
    su, sv = stock.column("su")[vi], stock.column("sv")[vi]
    assert set(np.round(su, 3).tolist()) <= {0.0, 1.0}
    assert np.allclose(su + sv, 1.0)
    assert np.abs(stock.column("u")[vi]).max() > 1.0          # the tiling: in u, v

    ours = build_wilderness_ter(wilderness_spec("blend", SEEDS[0]), "ter_blend", 2)
    mine = next(m for m in ours.materials if m.shader == SHADER_BLEND)
    ref_types = {p.name: p.type for p in ref.properties}
    for p in mine.properties:
        assert ref_types[p.name] == p.type, p.name


@pytest.mark.parametrize("seed, edges, outdoor",
                         [(s, {"N": "zoneline"}, False) for s in SEEDS]
                         + [(s, e, True) for s in range(1, 11) for e in (None, {"N": "zoneline"})])
def test_every_blend_pair_is_natural(seed, edges, outdoor):
    """S-278-Req-1: every pair that fades, on wilderness seeds 224 and 31337 and on the
    outdoor dungeon's host for seeds 1-10 (as the pipeline plans it), joins two natural
    materials (``docs/LESSONS.md``, "A texture blend respects what the two materials
    are"). The zone line's road is on, so the path's pairs are in it."""
    from generators import outdoor_dungeon as od

    spec = (od.outdoor_dungeon_spec("kinds", seed, edges) if outdoor
            else wilderness_spec("kinds", seed, edges))
    land = landscape_for(spec)
    kit = load_biome_kit(spec.wilderness.get("biome", "plains"))
    blend = ground_blend(_quad_materials(land, kit, spec.seed), kit,
                         wall_quads(grid_heights(land, kit), float(land.synth.resolution)))
    names = blend.names()
    assert names
    for low, high in names:
        assert kind(low, "ground") == "natural" and kind(high, "ground") == "natural", (low, high)
    if edges:
        road = kit.regions[PATH_REGIONS[0]].material
        assert any(road in p for p in names)


def test_a_built_material_never_blends():
    """S-278-Req-1: a built material handed to ``ground_blend`` (a flagstone ground
    layer, or a District floor laid as a path) raises rather than fade into the ground."""
    from dataclasses import replace

    kit = load_biome_kit("plains")
    spec = wilderness_spec("kinds", SEEDS[0])
    land = landscape_for(spec)
    qm = _quad_materials(land, kit, spec.seed)
    ground_blend(qm, kit)                                  # all natural: fine
    for field, key in (("ground", "dirt"), ("ground", "grass"), ("regions", PATH_REGIONS[0])):
        table = dict(getattr(kit, field))
        table[key] = replace(table[key], material="city_temple_floor")
        with pytest.raises(ValueError, match="city_temple_floor"):
            ground_blend(qm, replace(kit, **{field: table}))


def _full_quads(blend, qm, kit):
    """Per quad, the material it shows at all four corners (None where it fades)."""
    out = np.array(qm, dtype=object)
    for i, j in zip(*np.nonzero(blend.blended())):
        low, high = blend.pair[i, j]
        w = blend.weight[i, j]
        out[i, j] = low if w.min() == 1.0 else (high if w.max() == 0.0 else None)
    return out


@pytest.mark.parametrize("shape", ["lone", "plus", "pair", "pocket"])
def test_no_lone_square(shape):
    """S-345-Req-1 (the user, 2026-12-07: a square patch of dirt at a tree's foot, one
    quad, its straight edges against the grass): no soft layer shows in full at one quad
    alone, its fade starting on all four of its edges. A lone quad gives way to the
    ground round it, a pair fades across their shared edge, a plus keeps at most three
    corners of its middle quad, and a pocket of grass two quads by three in dry grass
    shows as a soft blot."""
    kit = load_biome_kit("plains")
    grass, dry, dirt = (kit.ground[k].material for k in ("grass", "dry", "dirt"))
    qm = np.full((9, 9), grass, dtype=object)
    if shape == "lone":
        qm[4, 4] = dirt
    elif shape == "plus":
        for i, j in ((4, 4), (3, 4), (5, 4), (4, 3), (4, 5)):
            qm[i, j] = dry
    elif shape == "pair":
        qm[4, 4] = qm[5, 4] = dirt
    else:
        qm[:] = dry
        qm[3:5, 3:6] = grass
    blend = ground_blend(qm, kit)
    full = _full_quads(blend, qm, kit)
    for i in range(1, 8):
        for j in range(1, 8):
            m = full[i, j]
            if m is None:
                continue
            beside = [full[i - 1, j], full[i + 1, j], full[i, j - 1], full[i, j + 1]]
            assert m in beside or all(b == m for b in beside), (shape, i, j, m)
    # The patch still shows somewhere unless it was a single quad.
    shown = {p for p in blend.pair.ravel() if p is not None}
    assert shape == "lone" or shown

def _hard_pairs(qm, blend, ok):
    """Per set of textures, how many edges between two ``ok`` quads show different ones
    at a shared corner (a hard line), from the blend as laid. A line is keyed by every
    texture the two quads show (step 367), not only the two at the corner that differs:
    a seam between grass and dry grass whose quads fade into dirt reads as the dirt
    against the grass (the user, 2026-12-08: "one additional case where it connects to
    green grass"), and keyed by its corner alone it passed as grass against dry grass."""
    nx, ny = qm.shape
    shown = np.empty((nx, ny, 4), dtype=object)
    for i in range(nx):
        for j in range(ny):
            p = blend.pair[i, j]
            for k in range(4):
                shown[i, j, k] = qm[i, j] if p is None else p[0 if blend.weight[i, j, k] else 1]
    out = {}
    # Corners a (i, j), b (i+1, j), c (i+1, j+1), d (i, j+1).
    for (di, dj), ks in (((1, 0), ((1, 0), (2, 3))), ((0, 1), ((3, 0), (2, 1)))):
        for i in range(nx - di):
            for j in range(ny - dj):
                if not (ok[i, j] and ok[i + di, j + dj]):
                    continue
                for k1, k2 in ks:
                    a, b = shown[i, j, k1], shown[i + di, j + dj, k2]
                    if a != b:
                        key = tuple(sorted(set(shown[i, j]) | set(shown[i + di, j + dj])))
                        out[key] = out.get(key, 0) + 1
                        break
    return out


@pytest.mark.parametrize("edges", [None, "N=zoneline,E=river"])
@pytest.mark.parametrize("zone", ["small", "default"])
@pytest.mark.parametrize("seed", SEEDS)
def test_dirt_fades_into_dry_grass(seed, zone, edges):
    """S-358-Req-1 (the user, 2026-12-08, seed 31337 small: "i do notice these when dirt
    touches dry ground"): no hard line between natural grounds of two families (dirt or
    mud against grass or dry grass, or either against rock). S-367-Req-1 (the user,
    2026-12-08: "one additional case where it connects to green grass"; seed 224 small
    with a river, "i see some texture sharpness in these spots"): nor where two layers of
    one family both meet a third (grass and dry grass the dirt; dirt and mud, or dirt and
    the road, the grass). Each line is keyed by every texture its two quads show, so a
    grass / dry grass seam whose quads fade into dirt counts as dirt. Since step 367 a
    patch meets one layer of a family all round (``ground_fringe``): no seam is left, but
    where the road, the dirt and the mud all meet (three earths, at a river's mouth under
    the zone line), none of them a grass."""
    from generators.wilderness.build import parse_edges
    from generators.wilderness.matrix import draw_zone_extent

    land = synthesize_landscape(seed, parse_edges(edges) if edges else None,
                                "plains", None,
                                draw_zone_extent("small", seed) if zone == "small" else None)
    kit = load_biome_kit("plains")
    wall = wall_quads(grid_heights(land, kit), float(land.synth.resolution))
    qm, blend = settle_blend(*(lambda q: (q, ground_blend(q, kit, wall)))(
        _quad_materials(land, kit, seed)))
    ok = np.isin(qm, blend_order(kit)) & ~wall
    hard = _hard_pairs(qm, blend, ok)
    earths = {kit.ground[k].material for k in ("dirt", "mud")} | {
        kit.regions[k].material for k in PATH_REGIONS}
    assert all(set(k) <= earths for k in hard), hard
    if edges is None:
        assert not hard, hard
