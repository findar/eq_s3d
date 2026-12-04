"""
tests/test_traverse_batch.py
----------------------------
The gate's array helpers (test-speed task 6) against the scalar ones they
replaced in the hot loops. The batch forms must give the SAME floats, not near
ones: the seam limits are inclusive, and the contact point decides the heights
compared, so a 1-ulp change or a tie broken the other way can join two faces
the scalar test kept apart.

Triangles are drawn on a coarse lattice so vertices coincide, edges touch and
run parallel, and several edge pairs tie for nearest: the cases where a
reordering would show.
"""

import numpy as np

import analyzer.traverse as T

RNG_SEEDS = range(4)


def _tris(rng, n, lattice=4.0, spread=6):
    """``n`` triangles with lattice-point corners, heights 0..9 u."""
    xy = rng.integers(0, spread, size=(n, 3, 2)) * lattice
    xy = xy + rng.integers(0, 2, size=(n, 1, 2)) * rng.random((n, 1, 2)) * 0.5
    z = rng.integers(0, 4, size=(n, 3, 1)) * 3.0
    return np.concatenate([xy, z], axis=2).astype(np.float64)


def test_contact_batch_is_the_scalar_contact_bit_for_bit():
    for seed in RNG_SEEDS:
        rng = np.random.default_rng(seed)
        TI, TJ = _tris(rng, 600), _tris(rng, 600)
        dist, pt = T._tri_tri_xy_contact_batch(TI, TJ)
        for k in range(len(TI)):
            d, p = T._tri_tri_xy_contact(TI[k], TJ[k])
            assert dist[k] == d and tuple(pt[k]) == tuple(p), (seed, k)


def test_seam_joins_is_the_scalar_seam_test():
    agent = T.AgentModel()
    eps, step = agent.adjacency_eps, agent.max_step_up
    for seed in RNG_SEEDS:
        rng = np.random.default_rng(100 + seed)
        TI, TJ = _tris(rng, 600), _tris(rng, 600)
        got = T._seam_joins(TI, TJ, eps, step)
        for k in range(len(TI)):
            d, p = T._tri_tri_xy_contact(TI[k], TJ[k])
            want = (d <= eps + T.CONTACT_TOL and abs(T._plane_z_at(TI[k], p[0], p[1])
                                                     - T._plane_z_at(TJ[k], p[0], p[1]))
                    <= step + T.CONTACT_TOL)
            assert bool(got[k]) == want, (seed, k)


def test_seam_joins_bounds_reject_only_what_the_scalar_test_rejects():
    """Step 157: ``_seam_apart``'s height and XY bounds drop rows before the contact test;
    on slivers, sloped faces and faces just inside or past each limit the answer is still
    the scalar one."""
    agent = T.AgentModel()
    eps, step = agent.adjacency_eps, agent.max_step_up
    for seed in RNG_SEEDS:
        rng = np.random.default_rng(157 + seed)
        TI = np.r_[_tris(rng, 400), _slivers(rng, 200)]
        TJ = TI.copy()
        TJ[:, :, :2] += rng.choice([0.0, eps, eps + 1e-6, eps + 2e-3, 3.0], (len(TI), 1, 2))
        TJ[:, :, 2] += rng.choice([0.0, step, step + 1e-6, step + 2e-3, 6.0], (len(TI), 1))
        TJ[:, :, 2] += rng.random((len(TI), 3)) * rng.choice([0.0, 0.5, 4.0], (len(TI), 1))
        other = rng.random(len(TI)) < 0.3
        TJ[other] = _tris(rng, int(other.sum()))
        got = T._seam_joins(TI, TJ, eps, step)
        for k in range(len(TI)):
            d, p = T._tri_tri_xy_contact(TI[k], TJ[k])
            want = (d <= eps + T.CONTACT_TOL and abs(T._plane_z_at(TI[k], p[0], p[1])
                                                     - T._plane_z_at(TJ[k], p[0], p[1]))
                    <= step + T.CONTACT_TOL)
            assert bool(got[k]) == want, (seed, k)


def test_grid_pairs_holds_every_overlapping_pair_once_in_order():
    rng = np.random.default_rng(7)
    lo = rng.random((300, 2)) * 200
    hi = lo + rng.random((300, 2)) * 30
    ci, cj = T._grid_pairs(lo, hi, 16.0)
    got = list(zip(ci.tolist(), cj.tolist()))
    assert got == sorted(set(got)) and all(i < j for i, j in got)
    over = {(i, j) for i in range(300) for j in range(i + 1, 300)
            if (lo[j] <= hi[i]).all() and (hi[j] >= lo[i]).all()}
    assert over <= set(got)


def _slivers(rng, n):
    """``n`` thin triangles (|det| from 1e-14 to 1): a corner nudged off the line of
    the other two, the case a box can bound only by the rounding (step 127)."""
    a = rng.random((n, 2)) * 90
    d = rng.random((n, 2)) * 10 - 5
    off = np.stack([-d[:, 1], d[:, 0]], axis=1) * (10.0 ** rng.uniform(-15, -1, (n, 1)))
    xy = np.stack([a, a + d, a + d * rng.random((n, 1)) + off], axis=1)
    return np.concatenate([xy, rng.integers(0, 4, size=(n, 3, 1)) * 3.0], axis=2)


def test_tri_buckets_find_what_bary_z_finds():
    rng = np.random.default_rng(11)
    tris = np.r_[_tris(rng, 400, lattice=8.0, spread=12), _slivers(rng, 200)]
    P = np.r_[rng.random((500, 2)) * 96, tris[:50, 0, :2], tris[50:100, :2, :2].mean(axis=1),
              tris[400:, :2, :2].mean(axis=1), tris[400:, 2, :2]]
    ins, z = T._bary_z(P, tris)
    grid = T._TriBuckets(tris)
    k, t, gins, gz = grid.pairs(P)
    assert {(a, b) for a, b in zip(k[gins].tolist(), t[gins].tolist())} == set(map(tuple, np.argwhere(ins).tolist()))
    assert (gz[gins] == z[k[gins], t[gins]]).all()
    assert np.all(np.diff(k) >= 0) and all(np.all(np.diff(t[k == i]) > 0) for i in range(len(P)))


def test_grid_pairs_with_labels_is_the_unlabelled_pairs_of_different_labels():
    """Step 153: with ``comp`` the same-label pairs are never drawn; the rest are the
    unlabelled answer's, in its order."""
    rng = np.random.default_rng(153)
    for _ in range(40):
        n = int(rng.integers(2, 300))
        lo = rng.random((n, 2)) * 200
        hi = lo + rng.random((n, 2)) * 40
        comp = rng.integers(0, int(rng.integers(1, 20)), n)
        ci, cj = T._grid_pairs(lo, hi, 16.0)
        keep = comp[ci] != comp[cj]
        li, lj = T._grid_pairs(lo, hi, 16.0, comp)
        assert np.array_equal(ci[keep], li) and np.array_equal(cj[keep], lj)


def test_tri_buckets_height_window_keeps_every_floor_in_it():
    """Step 153: ``pairs`` given a height window leaves out only pairs whose height is
    out of it, at any point inside."""
    rng = np.random.default_rng(12)
    tris = np.r_[_tris(rng, 400, lattice=8.0, spread=12), _slivers(rng, 200)]
    P = np.r_[rng.random((500, 2)) * 96, tris[:50, 0, :2], tris[400:, 2, :2]]
    grid = T._TriBuckets(tris)
    k, t, ins, z = grid.pairs(P)
    zc = rng.integers(0, 4, len(P)) * 3.0 + rng.choice([0.0, 1e-9, -1e-9, 0.5], len(P))
    wk, wt, wins, wz = grid.pairs(P, zc - 3.0, zc + 3.0)
    want = ins & (np.abs(z - zc[k]) <= 3.0)
    got = wins & (np.abs(wz - zc[wk]) <= 3.0)
    assert set(zip(k[want].tolist(), t[want].tolist(), z[want].tolist())) == \
        set(zip(wk[got].tolist(), wt[got].tolist(), wz[got].tolist()))


def test_local_reach_is_the_local_flood():
    """Step 153: the faces ``_local_reach`` finds are the local adjacency's flood, over
    tiles at mixed heights (seams that join, steps too tall, gaps) and walls between."""
    from tests.test_traverse_seams import _Mesh
    rng = np.random.default_rng(5)
    agent = T.AgentModel()
    m = _Mesh()
    for i in range(12):
        for j in range(12):
            if rng.random() < 0.15:
                continue
            x, y = i * 10 + rng.choice([0.0, 0.5, 2.0]), j * 10.0
            z = float(rng.choice([0.0, 1.0, 2.5, 4.0, 9.0]))
            m._quad((x, y, z), (x + 10, y, z), (x + 10, y + 10, z), (x, y + 10, z))
            if rng.random() < 0.1:      # a wall on the tile's east edge
                m._quad((x + 10, y, z), (x + 10, y, z + 20), (x + 10, y + 10, z + 20),
                        (x + 10, y + 10, z))
    surf = T.build_walk_surface(m.ter(), agent)
    region = np.nonzero(surf.standable)[0]
    adj = T._local_adjacency(surf, agent, region)
    sizes = set()
    for _ in range(40):
        start = set(rng.choice(region, int(rng.integers(0, 6)), replace=False).tolist())
        got = T._local_reach(surf, agent, region, start)
        assert got == T._flood_subset(adj, start)
        sizes.add(len(got))
    assert len(sizes) > 5          # floods of many sizes: joins and breaks both met


def test_components_are_scipys():
    """Step 186: ``_components`` numbers the components as scipy's undirected
    ``connected_components`` does, on sparse and dense random graphs, loops and repeats."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    rng = np.random.default_rng(186)
    for _ in range(300):
        n = int(rng.integers(1, 300))
        m = int(rng.integers(0, 2 * n))
        a, b = rng.integers(0, n, m), rng.integers(0, n, m)
        want = connected_components(coo_matrix((np.ones(m, np.int8), (a, b)), shape=(n, n)),
                                    directed=False)[1]
        assert np.array_equal(T._components(n, a, b), want)


def test_seam_edges_are_the_unique_rows_used_once():
    """Step 186: ``_seam_edges`` finds the edges one face uses, in the order of
    ``np.unique``'s rows of their keys (the two rounded ends, the lesser first)."""
    rng = np.random.default_rng(1863)
    for _ in range(40):
        keys = np.round(_tris(rng, int(rng.integers(1, 60)), spread=4) - 8.0, 2) + 0.0
        n = len(keys)
        ka = np.concatenate([keys[:, i] for i in range(3)])
        kb = np.concatenate([keys[:, (i + 1) % 3] for i in range(3)])
        lt = [tuple(p) < tuple(q) for p, q in zip(ka.tolist(), kb.tolist())]
        key = np.where(np.asarray(lt)[:, None], np.hstack([ka, kb]), np.hstack([kb, ka]))
        _u, first, count = np.unique(key, axis=0, return_index=True, return_counts=True)
        assert np.array_equal(T._seam_edges(keys), first[count == 1]), n
