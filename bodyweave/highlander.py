"""Highlander men have a model of their own, larger at the shoulders: the converted garment is reshaped for them."""
import functools, re, struct
import numpy as np
from . import bodies, config, geo, known_bodies, mdl, sqpack


@functools.lru_cache(4)
def _reshaping(race):
    """{bone: 3x4 matrix} from the common man to this race, whose parent he is."""
    b = sqpack.read('chara/xls/boneDeformer/human.pbd'); n = struct.unpack_from('<i', b)[0]
    for size in (12, 8):       # an entry holds a scale in the current version of the game
        l = [struct.unpack_from('<HHi', b, 4 + size * i) for i in range(n)]
        if all(0 <= o < len(b) for *_, o in l) and sorted(i for _, i, _ in l) == list(range(n)): break
    else: raise ValueError('human.pbd')
    o = next(o for c, _, o in l if c == int(race)); k = struct.unpack_from('<i', b, o)[0]; names = [b[o + p:b.index(b'\0', o + p)].decode() for p in struct.unpack_from(f'<{k}H', b, o + 4)]; at = 4 + 2 * k; at += -at % 4
    return dict(zip(names, np.frombuffer(b, '<f4', 12 * k, o + at).reshape(k, 3, 4).astype(float)))


def reshaped(meshes, race):
    """Meshes made for the common man, with the shape they take on this race."""
    M = _reshaping(race); I = np.eye(3, 4); r = []
    for m in meshes:
        if not m.vc: r.append(m); continue
        m = m.copy(); A = np.einsum('nk,kij->nij', m.weights(), np.stack([M.get(b, I) for b in m.bones])); N = m.N; m.set(0, np.einsum('nij,nj->ni', A[:, :, :3], m.P) + A[:, :, 3])
        R = np.linalg.inv(A[:, :, :3]).transpose(0, 2, 1); turn = lambda v: (lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9))(np.einsum('nij,nj->ni', R, v))
        if m.el(3): m.set(3, turn(N))
        if len(m.base): m.delta = np.einsum('nij,nj->ni', A[m.base, :, :3], m.delta)
        r.append(m)
    return r


def garment(s, place, shape_name, b, turn):
    """The same garment for Highlander men, edits included: reshaped as the game does, then moved like the skin of the body, whose author made it for them too. turn: moves a mesh with its normals."""
    if not sqpack.ROOT: sqpack.ROOT = str(config.read_data().get('game_dir') or config.guess_folders()[1]).rstrip('/\\') + '/game/sqpack/ffxiv/'
    race = known_bodies.HIGH[s.race]; piece = s.T.piece('top', shape_name); own = s.T.cat.high_model(piece) if place == 'top' else None; ms, info = mdl.read(b); r = []; ms = [m for m in ms if m.vc]
    if own:
        a = bodies.join(reshaped(bodies.skin_meshes(mdl.read(s.T.cat.raw_model(piece))[0]), race)); A = a['P']; c = bodies.read_skin(own); a['layout'] = c['layout']; d, ok = bodies.shift(a, c, a['UV'], A); D = bodies.spread(a, d, ok)
    for m in reshaped(ms, race):
        P = m.P; V = np.zeros_like(P)
        for i in range(0, len(P) if own else 0, 2000): d = geo.d2(P[i:i + 2000], A); k = np.argpartition(d, 6, 1)[:, :6]; d = np.take_along_axis(d, k, 1); w = 1 / (d + 1e-7); V[i:i + 2000] = (w[..., None] * D[k]).sum(1) / w.sum(1, keepdims=True) * np.exp(-d.min(1) / .08 ** 2)[:, None]       # far from the skin, only what the game does
        if own: turn(m, m.copy(), P, P + V, m.tris, geo.weld_vertices(P))
        m.mat = re.sub(r'mt_c0101(b0001_)', rf'mt_c{race}\1', m.mat); r.append(m)
    _keep_under(r, [m.P for m in ms]); return mdl.write(r, info['bonebb'])


def _keep_under(ms, before, gap=.0008, reach=.012):
    """Skin that was below the fabric stays below it, middle of the triangles included: a coarse triangle of fabric cuts through a rounder body."""
    skin = {id(m) for m in bodies.skin_meshes(ms)}; cloth = [(m, P) for m, P in zip(ms, before) if id(m) not in skin and len(m.tris)]
    if not cloth: return
    P0 = np.concatenate([P for _, P in cloth]); P1 = np.concatenate([m.P for m, _ in cloth]); n = np.cumsum([0] + [len(P) for _, P in cloth]); F = np.concatenate([m.tris + k for (m, _), k in zip(cloth, n)]); f0, f1 = (geo.unit(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])) for P in (P0, P1))
    for m, old in zip(ms, before):
        if id(m) not in skin or not len(m.tris): continue
        T = m.tris; w = geo.weld_vertices(old); N0, N1 = geo.normals_of(old, T, w), geo.normals_of(m.P, T, w); bar = np.array([(a, b, 5 - a - b) for a in range(6) for b in range(6 - a)]) / 5; at = lambda V: np.einsum('sk,nkc->nsc', bar, V[T]).reshape(-1, 3)
        Q0, M0, M1 = at(old), geo.unit(at(N0)), geo.unit(at(N1)); i, j, _, e = geo.on_faces(Q0, P0, F, lambda a, t: (M0[a] * f0[t]).sum(1) > .3, reach); below = np.unique(i[e < 0]); room = np.full(len(Q0), gap); room[i] = np.minimum(gap, -e); P = m.P.copy()
        if not len(below): continue
        for _ in range(6):
            i, _, _, e = geo.on_faces(at(P)[below], P1, F, lambda a, t: (M1[below[a]] * f1[t]).sum(1) > .3, reach); short = e + room[below[i]]; k = short > 1e-5
            if not k.any(): break
            back = np.zeros(w.max() + 1); c = T[below[i[k]] // len(bar)]; use = bar[below[i[k]] % len(bar)] > 0; np.maximum.at(back, w[c][use], np.repeat(short[k], use.sum(1))); P -= N1 * back[w][:, None]
        m.set(0, P)
