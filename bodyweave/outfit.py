"""An outfit: named parts, automatic fitting to the target body and rebuilding of the models."""
import re
import numpy as np
from . import bodies, geo, known_bodies, mdl, trims
from .bodies import JEWELS, PLACES
from .language import txt
SKIN = re.compile(r'b0001_', re.I)
KEYWORDS = [('panty|pantie|thong|brief|undies|underwear', 'Panties'), ('noxskirt|garter', 'Garter belt'), ('skirt|jupe', 'Skirt'), ('dress|robe|gown', 'Dress'), ('vest|jacket|coat', 'Jacket'), ('corset', 'Corset'), ('cape|cloak', 'Cape'), ('bra(?!c)', 'Bra'), ('pants|trouser|jean', 'Trousers'), ('short', 'Shorts'), ('stock|sock|tights|hose|leg(?!s)', 'Stockings'), ('boot', 'Boots'), ('heel|shoe', 'Shoes'), ('glove|glv', 'Gloves'), ('sleeve', 'Sleeves'), ('belt', 'Belt'), ('strap|harness', 'Straps'), ('armor|metal|plate', 'Armour'), ('chain|jewel|pierc|ring|gem|gold', 'Jewellery'), ('fur|feather', 'Fur'), ('lace', 'Lace'), ('choker|collar', 'Choker'), ('shirt|top_top|tunic', 'Top'), ('bottom', 'Lower body')]
DEFAULT_NAMES = dict(top='Top', dwn='Lower body', glv='Gloves', sho='Shoes', ear='Earrings', nek='Necklace', wrs='Bracelets', ril='Left ring', rir='Right ring')


CHEST = {known_bodies.WOMAN: (1.0, 1.32, 1.14, 1.03), known_bodies.MAN: (1.08, 1.42, 1.22, 1.11), known_bodies.GIANT: (1.36, 1.90, 1.56, 1.40)}       # fabric stretched over the chest: lowest and highest point (m), height that it reaches at least, height from which it counts
FOOT = {known_bodies.GIANT: 1.35}       # size of the foot compared with the others
PRESSED = .0006       # metres between two layers pressed together


COARSE = .03       # length of the edges (m) from which a fabric has too few points to follow the skin


class Shape(str):
    """A size of chest and a size of legs. Reads like the chest alone when the outfit has only one size of legs, and like the legs alone for a model that does not depend on the chest."""
    def __new__(c, chest, legs=None): s = str.__new__(c, ' / '.join(x for x in (chest, legs) if x is not None)); s.chest, s.legs = chest, legs; return s


class Part:
    def __init__(self, id, place, mat, mesh_list):
        self.id, self.place, self.mat, self.ms = id, place, mat, mesh_list; n = 0; T = []; self.starts = []
        for m in mesh_list: T.append(m.tris + n); self.starts.append(n); n += m.vc
        self.Y = np.concatenate([m.P for m in mesh_list]); self.T = np.concatenate(T); self.UV = np.concatenate([m.UV if m.el(4) else np.zeros((m.vc, 2)) for m in mesh_list]); bone_names = sorted({b for m in mesh_list for b in m.bones}); W = np.concatenate([m.weights(bone_names) for m in mesh_list]); self.G = bodies.regions(W, bone_names)
        self.fabric = geo.Fabric(self.Y, self.T); self.N = geo.normals_of(self.Y, self.T, self.fabric.w); self.double = self.fabric.double(self.T); self.bone_weights = {o: W[:, k] for k, o in enumerate(bone_names)}; t = self.fabric; l = t.lab[t.w]; k = t.lab.max() + 1
        lo = np.full((k, 3), np.inf); hi = -lo; np.minimum.at(lo, l, self.Y); np.maximum.at(hi, l, self.Y); self.extent = np.linalg.norm(hi - lo, axis=1); self.rigid = self.extent < .045
        e = self.Y[self.T]; self.area = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) / 2; self.title = txt(self._guess_name())

    def on_torso(self): return float((self.G[:, 0] > .5).mean())
    def _guess_name(self):
        b = self.mat.split('/')[-1].lower().removesuffix('.mtrl'); q = re.sub(r'^mt_c\d+[eba]\d+_', '', b); rest_of_name = re.sub(r'^(top|dwn|glv|sho|ear|nek|wrs|ril|rir)_?', '', q)
        for m, n in KEYWORDS:
            if re.search(m, rest_of_name): return n
        h = np.ptp(self.Y[:, 1]); small = self.area[(self.extent < .10)[self.fabric.lab[self.fabric.w[self.T[:, 0]]]]].sum() > .5 * self.area.sum()
        if self.place in JEWELS and h > .15 and self.on_torso() > .2: return 'Jacket' if (self.G[:, 1:3].max(1) > .7).mean() > .1 else 'Top'
        if small and self.place not in JEWELS: return 'Small details'
        if self.place == 'top' and self.Y[:, 1].min() < .72 and h > .5: return 'Dress'
        if self.place == 'dwn':
            b = self.Y[self.Y[:, 1] < .72]; skirt = len(b) > 50 and (np.abs(b[:, 0]) < .02).mean() > .03
            return 'Skirt' if skirt and self.Y[:, 1].max() > .85 else 'Trousers' if self.Y[:, 1].min() < .5 and self.Y[:, 1].max() > .85 else 'Stockings' if self.Y[:, 1].max() < .85 else 'Lower body' if h > .25 else 'Panties'
        return DEFAULT_NAMES[self.place]


def rename_part(part_list):
    seen = {}
    for p in part_list: seen.setdefault(p.title, []).append(p)
    for n, l in seen.items():
        if len(l) > 1:
            pl = [p.place for p in l]; where = dict(top='top', dwn='legs', glv='hands', sho='feet')
            for i, p in enumerate(l): p.title = f'{n} ({txt(where[p.place])})' if pl.count(p.place) == 1 and p.place in where else f'{n} {i + 1}'


class Outfit:
    """Everything that depends on the pack, the chosen variants and the target body, before any edit. goal: dict(top={name shown: piece}, dwn=piece, glv=piece, sho=piece), pieces taken from bodies.Catalogue."""
    race = known_bodies.WOMAN       # whose clothes these are
    def __init__(self, pack, choice, goal, say=lambda x: None):
        self.pack, self.choice, self.goal = pack, dict(choice), goal; self.race = pack.race; self.part_list = []; self.skins = {}; self.raw_models = {}; cat = bodies.Catalogue(); family = pack.region_of()
        for pl in PLACES + JEWELS:
            if pl not in self.choice: continue
            b = pack.raw_model(pack.options[pl][self.choice[pl]]); ms, info = mdl.read(b); self.raw_models[pl] = (ms, info); self.skins[pl] = bodies.read_skin(b)
            par = {}
            for m in ms:
                if m.vc and len(m.tris) and not SKIN.search(m.mat): par.setdefault(m.mat, []).append(m)
            self.part_list += [Part(f'{pl}:{i}', pl, k, v) for i, (k, v) in enumerate(par.items())]
        self.per_shape = {pl for pl in self.choice if pl == 'top' or pl in JEWELS and any(p.on_torso() > .05 for p in self.part_list if p.place == pl)}       # places that need one model per chest shape
        if not self.part_list: raise ValueError(txt('These variants contain no fabric to convert.'))
        rename_part(self.part_list); self.bodies = {}; notes = []; ks = [p for p in self.skins.values() if p is not None]; every = dict(bodies.merge(ks), layout=ks[0]['layout']) if ks and len({p['layout'] for p in ks}) == 1 else None
        for pl in PLACES:
            skin = self._skin_for(pl, every); f, e = cat.choose(pl, skin, family, self._hint(pl), self.race); self.bodies[pl] = f
            if pl == 'top' and (family is None or e is not None and e < .0005): family = f['family']
            if e is not None: notes.append((pl, cat.title(f), e))
        self.recognised = notes; self.cat = cat; src = [cat.read_data(self.bodies[p]) for p in PLACES]; self.learned = set()
        self.pose = bodies.foot_pose(src[3], self.skins['sho']) if self.skins.get('sho') is not None and self.skins['sho']['layout'] == src[3]['layout'] else None
        if self.pose: say(txt('High heels: the foot is arched as in the mod')); self.toes = None; src[3] = self._arched(src[3]); self.toes = self._own_toes(src[3]); src[3] = self._with_toes(src[3])
        for i, pl in enumerate(PLACES):
            skin = self._skin_for(pl, every); e = next((e for p, _, e in notes if p == pl), 0.)
            if e > .0002 and not (pl == 'sho' and self.pose) and skin['layout'] == src[i]['layout']:       # this body is not installed: take its shape from the skin of the mod
                d, ok = bodies.shift(src[i], skin, src[i]['UV'], src[i]['P'])
                ok &= ~self._sunk(pl, src[i], d)
                if ok.mean() > .2: src[i] = {k: v for k, v in src[i].items() if k[0] != '_'} | dict(P=self._behind(pl, src[i], src[i]['P'] + bodies.spread(src[i], d, ok), ok)); self.learned.add(pl)
        self.base_name = ', '.join(dict.fromkeys(txt('unknown body') if pl in self.learned else n for pl, n, _ in notes)) or txt('{body} (assumed)', body=family or known_bodies.base_of(self.race)); say(txt('Body recognised: {bodies}', bodies=self.base_name)); self.pieces = src
        self.src = bodies.merge(src); self.src_view = bodies.merge([self.skins[pl] if pl in self.choice else c for c, pl in zip(src, PLACES) if not (pl in self.choice and self.skins.get(pl) is None)] or src)       # displayed as the original: the skin of the mod itself, the reference body would poke through its fabric
        self.Ssrc = geo.Surface(self.src['P'], self.src['T'], bodies.neighbour_regions(bodies.regions(self.src['W'], self.src['bone_names']))); self.placeholders = {}; self.targets = {}; self.goals = {}; self.J = {}; self.legs_like = {}; self.say = say; self.tick = getattr(say, 'tick', lambda: None)       # tick: lets the user cancel
        self.Y = np.concatenate([p.Y for p in self.part_list]); self.tr = {}; n = 0
        for p in self.part_list: self.tr[p.id] = slice(n, n + len(p.Y)); n += len(p.Y)
        self.G = np.concatenate([p.G for p in self.part_list]); self.e, self.d, _ = self.Ssrc.signed_distance(self.Y, lambda a, b: (self.G[a] * self.Ssrc.G[b]).sum(1) > .15)
        self.destination = bodies.race_of(goal['sho'])
        self.keeps_skin = self.destination == self.race and len({x['layout'] for x in (*ks, *self.pieces, *self.goal_pieces(self.first_shape()))}) == 1       # the skin made by the author can be moved to the new body when all share one texture layout; otherwise the skin of the new body replaces it
        if not self.keeps_skin: self._mod_skin()
        if self.destination != self.race:
            # The source mod may have cut away skin below tight fabric.
            # That cut does not exist on the replacement body.
            covered = (self.d < .035) & (self.e > -.025) & (self.e < .0008)
            self.e[covered] = .0008
        self._order_layers()

    def _fabric(self, place):
        l = [p for p in self.part_list if p.place == place and not p.rigid.all()]
        if not l: return None
        n = np.cumsum([0] + [len(p.Y) for p in l]); return geo.Surface(np.concatenate([p.Y for p in l]), np.concatenate([p.T + k for p, k in zip(l, n)]), None, .06)

    def _sunk(self, place, c, d):
        """Skin that the author pushed deep under the fabric says nothing about the body."""
        S = self._fabric(place)
        if S is None: return np.zeros(len(d), bool)
        N = geo.normals_of(c['P'], c['T'], geo.weld_vertices(c['P'])); i, dist = S.g.closest(c['P'] + d); j = np.maximum(i, 0); return (i >= 0) & ((d * N).sum(1) < -.010) & (((S.P[j] - c['P'] - d) * N).sum(1) > .008)

    def _behind(self, place, c, P, known):
        """Where the author removed the skin of an unknown body, only the fabric tells its shape: the body is behind it."""
        S = self._fabric(place)
        if known.all() or S is None: return P
        f = geo.Fabric(P, c['T']); free = f.average((~known).astype(float)) > .5
        for _ in range(3):
            Q = f.average(P); N = geo.unit(f.smooth_out(f.average(geo.normals_of(P, c['T'], f.w)), 8)); k = np.flatnonzero(free); i, d = S.g.closest(Q[k]); j = np.maximum(i, 0); C = S.P[j]; M = S.N[j] * np.where((S.N[j] * N[k]).sum(1) < 0, -1., 1.)[:, None]; e = ((Q[k] - C) * M).sum(1); out = (i >= 0) & (e > -.0015) & (np.abs((M * N[k]).sum(1)) > .3)
            v = np.zeros_like(Q); v[k[out]] = -((e + .0015)[:, None] * M)[out]; held = np.zeros(len(Q)); held[k[out]] = .8; held[~free] = 1.; v = f.smooth_out(v, 15, held); P = P + v[f.w]
        return P

    def _arched(self, p): return {k: v for k, v in p.items() if k[0] != '_'} | dict(P=bodies.pose_foot(p, self.pose, p['P']))

    def _own_toes(self, p):
        """What the author did to the foot beyond bending the ankle and the toes: the arched body p, and how far the skin of the mod is from it."""
        s = self.skins['sho']; d, ok = bodies.shift(p, s, p['UV'], p['P']); ok &= ~self._sunk('sho', p, d)
        return (p, bodies.even_toes(p['P'], p['T'], bodies.spread(p, d, ok))) if ok.mean() > .2 else None

    def _with_toes(self, p):
        """The same toes on another arched body: whatever lies on the skin, nails for example, has to find it where it really is."""
        if self.toes is None: return p
        a, d = self.toes; I, B, e = bodies.Flat.of(a).find(p['UV'], p['P'][:, 0], p['P']); v = bodies.spread(p, np.einsum('nk,nkc->nc', B, d[I]), e < .004); return {k: v for k, v in p.items() if k[0] != '_'} | dict(P=p['P'] + bodies.even_toes(p['P'], p['T'], v))

    def piece(self, place, shape_name): return self.goal['top'][shape_name.chest] if place == 'top' else self.goal['dwn'][shape_name.legs or next(iter(self.goal['dwn']))] if place == 'dwn' else self.goal[place]

    def goal_pieces(self, shape_name):
        """The four pieces of the target body, with the foot arched as in the mod."""
        if shape_name not in self.goals:
            r = [self.cat.read_data(self.piece(pl, shape_name)) for pl in PLACES]
            for i, pl in enumerate(PLACES):       # already the right body here
                if pl not in self.learned and self.piece(pl, shape_name)['file'] == self.bodies[pl]['file']: r[i] = self.pieces[i]
            if self.pose and r[3] is not self.pieces[3]: r[3] = self._with_toes(self._arched(r[3]))
            self.goals[shape_name] = self._hidden_ends(r) if self.destination == self.race else r
        return self.goals[shape_name]

    def _hint(self, place):
        """Name of the chosen variant. Boots offered in several thigh sizes tell about the legs when the mod has no legs of its own."""
        pl = place if place in self.choice else 'sho' if place == 'dwn' and 'sho' in self.choice else None
        return self.pack.options[pl][self.choice[pl]]['title'] if pl else ''

    def _hidden_ends(self, r):
        """A foot inside a closed boot or a hand inside a glove is never seen: these keep the size chosen by the author, only the leg above follows the new body."""
        for i, pl in ((2, 'glv'), (3, 'sho')):
            if pl not in self.choice or r[i] is self.pieces[i]: continue
            s = self.skins.get(pl); a, b = self.pieces[i], r[i]; size = FOOT.get(self.race, 1.); end = a['P'][:, 1] < .07 * size if pl == 'sho' else np.ones(len(a['P']), bool)
            if s is not None and s['layout'] == a['layout'] and bodies.Flat.of(s)(a['UV'][end], a['P'][end, 0])[2].mean() > .15: continue
            if s is not None and s['layout'] != a['layout']: continue
            if pl == 'glv': r[i] = a; continue
            if a['layout'] != b['layout']: continue
            d, ok = bodies.shift(b, a, b['UV'], b['P']); d = bodies.spread(b, d, ok); w = np.clip((.16 * size - b['P'][:, 1]) / (.08 * size), 0, 1); w = w * w * (3 - 2 * w); r[i] = {k: v for k, v in b.items() if k[0] != '_'} | dict(P=b['P'] + w[:, None] * d)
        return r

    def _skin_for(self, place, every):
        s = self.skins.get(place); return s if s is not None and len(s['P']) > 60 else every if place not in self.choice else None

    def move_skin(self, m, shape_name):
        """A mesh of the author's skin on the new body: positions and weights. What a body adds (nails, piercings) follows the skin it sits on."""
        a, b = self.src, self.target_whole(shape_name); P = m.P
        if bodies.BARE.search(m.mat): d, ok = bodies.shift(a, b, m.UV, P)
        else: d, ok = np.zeros_like(P), np.zeros(len(P), bool)
        if not ok.all():
            k = np.flatnonzero(~ok); S = self.Ssrc; i, _ = S.g.closest(P[k]); j = np.maximum(i, 0); far = i < 0
            if '_shift' not in b: x, o = bodies.shift(a, b, a['UV'], a['P']); b['_shift'] = bodies.spread(a, x, o)
            d[k] = np.where(far[:, None], 0, np.einsum('nk,nkc->nc', S.B[j], b['_shift'][S.I[j]]))
        return P + (bodies.even_toes(P, m.tris, d) if bodies.BARE.search(m.mat) else d)

    def target_whole(self, shape_name):
        """The new body with its four pieces, even those the mod does not carry."""
        k = shape_name, 'whole'
        if k not in self.goals: self.goals[k] = bodies.merge(self.goal_pieces(shape_name))
        return self.goals[k]

    def first_shape(self): return Shape(next(iter(self.goal['top'])), next(iter(self.goal['dwn'])) if len(self.goal['dwn']) > 1 else None)
    def follows_chest(self, id): return id.split(':')[0] in self.per_shape

    MOVED = .002, .005       # a garment needs its own model for other legs when more than this share of it moves by more than this distance
    def compare_legs(self, shapes):
        """For each place, the first size of legs that gives the same model. shapes: one per size of legs, with the same chest. A short top fits every size, a coat or a dress does not."""
        self.legs_like = {}
        for pl in self.choice:
            s = self.skins.get(pl); l = [(p.Y, p.G) for p in self.part_list if p.place == pl] + ([(s['P'], bodies.regions(s['W'], s['bone_names']))] if s is not None else [])
            if pl == 'dwn' or self._carries_legs(pl) or not l: self.legs_like[pl] = {f.legs: f.legs for f in shapes}; continue
            P, G = (np.concatenate(x) for x in zip(*l)); n = len(P) // 8000 + 1; P, G = P[::n], G[::n]; seen = []; like = {}
            for f in shapes:
                self.tick(); x = self.field(f)(P, G); like[f.legs] = next((g for g, y in seen if (np.linalg.norm(x - y, axis=1) > self.MOVED[0]).mean() <= self.MOVED[1]), f.legs)
                if like[f.legs] == f.legs: seen.append((f.legs, x))
            self.legs_like[pl] = like
        return self.legs_like

    def _carries_legs(self, place):
        """Does this garment bring the skin of the legs, as a dress does?"""
        s = self.skins.get(place)
        if s is None or 'dwn' in self.choice and not self.keeps_skin: return False
        return bool((geo.Grid(s['P'], .02).closest(self.pieces[1]['P'][::7])[1] < .004).mean() >= .3)
    def component(self, id): return next(p for p in self.part_list if p.id == id)

    def _mod_skin(self):
        """The author often hollowed out or removed the skin under a tight garment: that fabric was therefore visible even if it
        goes below the reference body (up to 13 mm on the chest, when the mod is made for a smaller one). The converted outfit gets a full body, so the fabric must stay in front of the skin."""
        k = np.isfinite(self.e) & (self.e < .0003) & (self.e > np.where(self.G[:, 0] > .5, -.013, -.006)) & (self.d < .02); ps = [p for p in self.skins.values() if p is not None and len(p['P']) > 60]
        if not k.any(): return
        vu = np.ones(k.sum(), bool); em = np.full(k.sum(), .0003)
        if ps:
            c = bodies.merge(ps); S = geo.Surface(c['P'], c['T'], bodies.neighbour_regions(bodies.regions(c['W'], c['bone_names']))); G = self.G[k]; e, d, j = S.signed_distance(self.Y[k], lambda a, b: (G[a] * S.G[b]).sum(1) > .15); la = (j >= 0) & (d < .012); vu = ~la | (e > -.0002); em = np.where(la & (e > .0003), np.minimum(e, .002), .0003)
        i = np.flatnonzero(k)[vu]; self.e[i] = em[vu]

    def _order_layers(self):
        """Pairs of neighbouring layers in the original: which point is in front of which other part."""
        n = 0; T = []; lab = []; m = 0
        for p in self.part_list: T.append(p.T + n); n += len(p.Y); lab.append(p.fabric.lab[p.fabric.w] + m); m += p.fabric.lab.max() + 1
        self.T = np.concatenate(T); self.lab = np.concatenate(lab); self.pid = np.repeat(np.arange(len(self.part_list)), [len(p.Y) for p in self.part_list]); S = geo.Surface(self.Y, self.T, None, .020); self.St = S; ls = self.lab[S.I[:, 0]]; N = np.concatenate([p.N for p in self.part_list])
        e, d, j = S.signed_distance(self.Y, lambda a, b: self.lab[a] != ls[b]); ok = (j >= 0) & (d > 2e-4) & (np.abs(e) > .55 * d); i = np.flatnonzero(ok); j = j[ok]
        # "outwards" direction: normal of the source body, otherwise normal of the fabric
        k, _ = self.Ssrc.g.closest(self.Y[i]); b = np.where((k >= 0)[:, None], self.Ssrc.N[np.maximum(k, 0)], N[i]); direction = np.sign(e[i]); ext = direction * (S.N[j] * b).sum(1) > 0
        self.co = dict(i=i, I=S.I[j], B=S.B[j], direction=direction, ext=ext, e=np.abs(e[i]), pj=self.pid[S.I[j][:, 0]])
        low = np.flatnonzero((self.Y[i][:, 1] < .16 * FOOT.get(self.race, 1.)) & (self.co['e'] > .002)); across = np.zeros(len(i), bool)
        if len(low): q = self.co; h, _, k = self.Ssrc.signed_distance((self.Y[i[low]] + np.einsum('nk,nkc->nc', q['B'][low], self.Y[q['I'][low]])) / 2, None, True); across[low[(k >= 0) & (h < -.001)]] = True; self.co = {n: v[~across] for n, v in q.items()}       # a sole and a nail are not two layers: the toe is between them

        # layers pressed together, too close to be ordered one point at a time: the one with the finer mesh follows the other
        F = self.Y[self.T]; g = self.lab[self.T[:, 0]]; n_lab = self.lab.max() + 1; size = np.bincount(g, np.linalg.norm(F - np.roll(F, 1, 1), axis=2).mean(1), n_lab) / np.maximum(np.bincount(g, minlength=n_lab), 1); follows = lambda a, b: (size[a] < size[b]) | (size[a] == size[b]) & (a > b)
        i, j, B, e = geo.on_faces(self.Y, self.Y, self.T, lambda a, t: follows(self.lab[a], g[t]), PRESSED); self.pressed = dict(i=i, I=self.T[j], B=B, e=e)

        # seams: edges of two parts lying at the same place in the original (top and bottom of one dress)
        w = geo.weld_vertices(self.Y, 4e-4); g = w.max() + 1; lo = np.full(g, 9999); hi = np.full(g, -1); np.minimum.at(lo, w, self.pid); np.maximum.at(hi, w, self.pid); self.seams = np.flatnonzero((lo < hi)[w]); self.racg = np.unique(w[self.seams], return_inverse=True)[1].ravel()

    def close_seams(self, X, movable):
        """Keep the seams between parts closed, with a smooth transition around them."""
        if not len(self.seams): return X
        g = self.racg; n = g.max() + 1; w = np.where(movable[self.seams], 1., 1e4); m = np.stack([np.bincount(g, w * X[self.seams][:, k], n) for k in range(3)], 1) / np.bincount(g, w, n)[:, None]; V = np.zeros_like(X); V[self.seams] = m[g] - X[self.seams]; t = np.zeros(len(X)); t[self.seams] = 1
        for p in self.part_list:
            q = self.tr[p.id]
            if movable[q.start] and t[q].any(): f = p.fabric; k = np.minimum(1, 2 * f.average(t[q])); v = f.average(V[q]); v = f.smooth_out(np.where(k[:, None] > .9, v, 0), 12, k); X[q] += as_one_block(p, v)[f.w]
        return X

    def press(self, X, movable):
        """Put the layers pressed together back at the distance they had, with a smooth transition around them: smoothed one by one, they would come through each other."""
        co = self.pressed
        for _ in range(8):       # a layer may follow one that has just moved
            k = movable[co['i']]; i = co['i'][k]
            if len(i) < 20: return X
            F = X[co['I'][k]]; n = geo.unit(np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0])); V = np.zeros_like(X); V[i] = np.einsum('nk,nkc->nc', co['B'][k], F) + co['e'][k][:, None] * n - X[i]; t = np.zeros(len(X)); t[i] = np.linalg.norm(V[i], axis=1) < .006       # further away, the two layers no longer belong together
            if not (t[i] * np.linalg.norm(V[i], axis=1) > 3e-5).any(): break
            for p in self.part_list:
                q = self.tr[p.id]
                if not movable[q.start] or not t[q].any(): continue
                f = p.fabric; h = f.average(t[q]); v = f.average(V[q] * t[q][:, None]) / np.maximum(h, 1e-9)[:, None]; m = (h > 0).astype(float); r = f.smooth_out(m, 6); v = np.where(m[:, None] > 0, v, f.smooth_out(v * m[:, None], 6) / np.maximum(r, 1e-6)[:, None] * np.minimum(1, 2 * r)[:, None]); X[q] += as_one_block(p, v)[f.w]
        return X

    def target(self, shape_name):
        if shape_name not in self.targets:
            ps = self.goal_pieces(shape_name); used = [i for i, pl in enumerate(PLACES) if not (pl in self.choice and self.skins.get(pl) is None)] or range(len(ps))       # boots without a foot, gloves without a hand: the pack will not contain any either
            c = bodies.merge([ps[i] for i in used]); self.targets[shape_name] = (c, geo.Surface(c['P'], c['T'], bodies.neighbour_regions(bodies.regions(c['W'], c['bone_names']))))
        return self.targets[shape_name]

    def field(self, shape_name):
        if shape_name not in self.placeholders: self.placeholders[shape_name] = bodies.Field(bodies.landmarks(self.pieces, self.goal_pieces(shape_name), self.say, (self.race, self.destination) if self.destination != self.race else None))
        return self.placeholders[shape_name]

    def adjust(self, shape_name, looseness=1., margin=1., fixes=None, rounds=7):
        """Converted positions of the whole outfit. looseness: smoothness of loose fabric. fixes: {id: positions} that must not move."""
        C = self.field(shape_name); X, J = C(self.Y, self.G, looseness, True, self._loose(C)); self.J[shape_name] = J; _, S = self.target(shape_name); GS = S.G; scale = np.clip(np.cbrt(np.abs(np.linalg.det(J))), .35, 1.); movable = np.ones(len(X), bool)
        for id, P in (fixes or {}).items(): X[self.tr[id]] = P; movable[self.tr[id]] = False
        for p in self.part_list:
            if p.id not in (fixes or {}): X[self.tr[p.id]] = rigids(p, X[self.tr[p.id]], scale[self.tr[p.id]])
        taut = self._bridge(X, movable)
        # wanted: the author decided how close the fabric lies, even below the skin they hid; keep it
        X0 = X.copy(); allow = lambda a, b: (self.G[a] * GS[b]).sum(1) > .15; nearby = np.isfinite(self.e) & (self.e < .03) & (self.d < .035); wanted = np.where(self.e > 0, np.clip(scale * self.e, np.minimum(self.e, .0011) if margin == 1 else .0011 * margin, .004 * margin), np.maximum(self.e * scale, -.02)); sticks = nearby & (self.e < .007) & (self.e > -.002) & ~taut
        co = self.co; io = co['i']; tri_near = self.T[nearby[self.T].all(1) & (self.e[self.T] > -.0002).all(1)]; Gt = self.G[tri_near[:, 0]]; allow_c = lambda a, b: (Gt[a] * GS[b]).sum(1) > .15
        close = np.flatnonzero(movable & nearby)       # the rest of the fabric is not compared with the skin
        for t in range(rounds):
            if t == rounds - 3 and t > 0: taut |= self._bridge(X, movable); sticks &= ~taut       # the contact with the skin brought both sides forward
            self.tick(); last_rounds = t >= rounds - 2; e = np.full(len(X), np.inf); j = np.full(len(X), -1); e[close], _, j[close] = S.signed_distance(X[close], lambda a, b: allow(close[a], b), t > 0); m = j >= 0; b = np.zeros(len(X)); k = m & (e < wanted) & (e > -.035); b[k] = (wanted - e)[k]
            if t < rounds - 3: k = m & sticks & (e > wanted + .002); b[k] = .6 * (wanted - e)[k]
            NV = S.N[np.maximum(j, 0)]
            if t >= rounds - 4: b, NV = self.centres(X, S, allow_c, b, NV, tri_near, movable)
            V = b[:, None] * NV; held = (b > 0) * (.55 if not last_rounds else .92)
            # order of the layers
            Q = np.einsum('nk,nkc->nc', co['B'], X[co['I']]); faces = X[co['I']]; nn = geo.unit(np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])); nn *= np.sign((nn * self.St_n(X)).sum(1))[:, None]
            r = ((X[io] - Q) * nn).sum(1) * co['direction']; g = np.clip(co['e'] * scale[io] * .6, .0003, .002); missing = np.where((r < g) & (r > -.02), g - r, 0); jl = movable[co['I'][:, 0]]; moved = movable[io] & (co['ext'] | ~jl) & (missing > 0)
            i = io[moved]; step = (missing * co['direction'])[moved][:, None] * nn[moved]; more = np.linalg.norm(step, axis=1) > np.linalg.norm(V[i], axis=1); V[i[more]] = step[more]; held[i] = np.maximum(held[i], .55 if not last_rounds else .9)
            # lining that sticks out: the fabric in front moves forward, even if none of its points is exactly opposite
            k = ~co['ext'] & jl & (r < 0) & (missing > 0)
            if k.any():
                step = -(missing * co['direction'])[k][:, None] * nn[k]; ta = np.linalg.norm(step, axis=1); o = np.argsort(ta)
                for c in range(3): v = co['I'][k][o, c]; g2 = ta[o] > np.linalg.norm(V[v], axis=1); V[v[g2]] = step[o][g2]; held[v[g2]] = np.maximum(held[v[g2]], .55 if not last_rounds else .9)
            if not (np.abs(V) > 5e-5).any(): break
            for p in self.part_list:
                q = self.tr[p.id]
                if not movable[q.start]: continue
                f = p.fabric; v = f.average(V[q]); k = f.average(held[q]); o = other_face(p); g = np.linalg.norm(v[o], axis=1) > np.linalg.norm(v, axis=1); v = np.where(g[:, None], v[o], v); k = np.maximum(k, k[o]); v = f.smooth_out(v, 2 if last_rounds else 24 if t < 2 else 10, k * (.5 if t < 2 else 1)); v = as_one_block(p, .5 * (v + v[o])); X[q] += v[f.w]
            X = self.close_seams(X, movable)
        for p in self.part_list:       # isolated points pushed much further than their neighbours: spikes
            q = self.tr[p.id]
            if not movable[q.start]: continue
            f = p.fabric; d = f.average(X[q] - X0[q])
            for _ in range(3):
                bad = np.linalg.norm(d - f.neighbours(d) / np.maximum(f.deg, 1)[:, None], axis=1) > .0012
                if not bad.any(): break
                bad = f.neighbours(bad.astype(float)) + bad > 0; d = f.smooth_out(d, 12, 1. - bad)
            Z = X0[q] + as_one_block(p, d)[f.w]; g = self.G[q]; near = lambda a, b: (g[a] * GS[b]).sum(1) > .15; ok = nearby[q] & (self.e[q] > -.0002)
            e0, _, j0 = S.signed_distance(X[q], near, True); e1, _, j1 = S.signed_distance(Z, near, True); lost = ok & (j1 >= 0) & (e1 < .0004) & (j0 >= 0) & (e0 > e1 + .0002)
            if lost.any():       # not where this would bring the skin out again: on a pointed chest these points are not spikes
                k = np.maximum(f.average(lost.astype(float)), 0) > 0; k = np.maximum(k, k[other_face(p)]).astype(float); w = np.maximum(k, f.smooth_out(k, 6, k)); w = np.clip(2 * w, 0, 1); d2 = d + w[:, None] * (f.average(X[q] - X0[q]) - d); inner = p.T[ok[p.T].all(1)]
                def showing(Y):       # area of fabric under the skin
                    y = Y[inner]; e, _, j = S.signed_distance(y.mean(1), lambda a, b: (g[inner[a, 0]] * GS[b]).sum(1) > .15, True); return np.linalg.norm(np.cross(y[:, 1] - y[:, 0], y[:, 2] - y[:, 0]), axis=1)[(j >= 0) & (e < -.0003)].sum()
                if len(inner):
                    zone = k.copy()
                    for _ in range(8): zone = np.maximum(zone, f.neighbours(zone) > 0)
                    candidates = [Z] + [X0[q] + as_one_block(p, v)[f.w] for v in (d2, *(f.smooth_out(d2, n, np.where(k > 0, h, 1. - zone)) for h, n in ((.8, 30), (.5, 30), (.3, 30))))]; area = [showing(Y) for Y in candidates]
                    best = min(area[1:])       # the softest fabric among those that hide the skin about as well
                    if best < area[0]: Z = candidates[max(i for i in range(1, len(area)) if area[i] <= best + min(.05 * (area[0] - best), 1e-4))]
            X[q] = Z
        X = self._over_skin(X, shape_name, movable, nearby); X = self.settle_small_items(X, movable, scale); X = trims.lay(self, shape_name, X, parts=[i for i, p in enumerate(self.part_list) if movable[self.tr[p.id]].any()])
        X = self.press(X, movable)
        result = {p.id: X[self.tr[p.id]].copy() for p in self.part_list}
        if self.destination != self.race:
            from .tools import clear_skin
            # Layer settling can push a tight panel back under the new skin.
            ids = [p.id for p in self.part_list if movable[self.tr[p.id].start] and p.place in PLACES]
            clear_skin(self, shape_name, result, ids, margin=.002, rounds=10)
        return result

    def _bridge(self, X, movable):
        """Fabric stretched from one side of the chest to the other must stay so on a larger chest, instead of moulding each side: the hollow in the middle never gets deeper than in the original."""
        taut = np.zeros(len(X), bool); push = np.zeros((len(X), 3)); co = self.co; bottom, top, reach, start = CHEST[self.race]
        def hollow(P, k):       # how far behind the line that joins the most forward points of the same height
            r = np.full(len(P), np.nan); y = np.floor(P[k, 1] / .01).astype(int)
            for h in np.unique(y):
                own = l = k[y == h]; o = l[np.lexsort((-P[l, 2], P[l, 0]))]; line = []
                for q in P[o][:, [0, 2]]:
                    while len(line) > 1 and (line[-1][0] - line[-2][0]) * (q[1] - line[-2][1]) >= (line[-1][1] - line[-2][1]) * (q[0] - line[-2][0]): line.pop()
                    line.append(q)
                a = np.array(line); x, z = P[own, 0], P[own, 2]; D = np.where(np.abs(x[:, None] - x[None]) < .008, z[None], -1.).max(1); r[own] = (np.interp(x, a[:, 0], a[:, 1]) - D) * np.clip(1 - (D - z) / .012, 0, 1)       # a point below the chest is not in the hollow between its sides
            return r
        for p in self.part_list:
            q = self.tr[p.id]; Y = p.Y
            if not movable[q.start] or p.rigid.all(): continue
            k = np.flatnonzero((Y[:, 1] > bottom) & (Y[:, 1] < top) & (np.abs(Y[:, 0]) < .13) & (Y[:, 2] > 0) & (self.G[q][:, 0] > .5) & ~p.rigid[p.fabric.lab[p.fabric.w]])
            if len(k) < 40 or Y[k, 1].max() < reach: continue       # a corset stops below
            a = hollow(Y, k)[k]; f = p.fabric; D = X[q] - Y; d = np.zeros((len(Y), 3)); side = []
            for c in (-1, 1):       # how the fabric moves on the tip of each side, at every height
                l = k[(Y[k, 0] * c > .03) & (Y[k, 0] * c < .1)]
                if len(l) < 12: break
                tip = l[np.argsort(-X[q][l, 2])[:max(6, len(l) // 40)]]; x = float(np.median(Y[tip, 0])); g = np.exp(-((Y[k, 1][:, None] - Y[l, 1][None]) / .009) ** 2 / 2 - ((x - Y[l, 0][None]) / .012) ** 2 / 2) + 1e-12; side.append((x, g @ D[l] / g.sum(1, keepdims=True)))
            if len(side) < 2: continue
            (x0, d0), (x1, d1) = side; t = np.clip((Y[k, 0] - x0) / (x1 - x0), 0, 1)[:, None]; more = d0 * (1 - t) + d1 * t - D[k]; inside = np.clip(np.minimum(Y[k, 0] - x0, x1 - Y[k, 0]) / .015, 0, 1)       # between the tips, the fabric follows both of them
            d[k] = more * (np.clip((more[:, 2] - .001) / .004, 0, 1) * np.where(np.isfinite(a), np.clip(1.5 - a / .012, 0, 1), 0) * inside * np.clip((Y[k, 1] - start) / .06, 0, 1))[:, None]
            if d[:, 2].max() < .002: continue
            e = np.sort(np.concatenate([f.w[p.T][:, [0, 1]], f.w[p.T][:, [1, 2]], f.w[p.T][:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); edge = np.zeros(f.w.max() + 1); edge[u[c == 1]] = 1       # an open edge, such as a neckline, stays on the skin
            v = f.smooth_out(f.average(d) * (1 - np.minimum(1, 1.5 * f.smooth_out(edge, 6)))[:, None], 6); push[q] = v[f.w]
        if not push.any(): return taut
        for _ in range(2):       # what lies on that fabric, a bow or a strap, goes forward with it
            k = np.flatnonzero(co['ext'] & (co['pj'] != self.pid[co['i']])); g = np.zeros((len(X), 3)); has = np.zeros(len(X), bool); has[co['i'][k]] = True; under = np.einsum('nk,nkc->nc', co['B'][k], push[co['I'][k]]); o = np.argsort(under[:, 2]); g[co['i'][k[o]]] = under[o]
            for p in self.part_list:
                q = self.tr[p.id]; f = p.fabric
                if not movable[q.start] or not (g[q][:, 2] > .0005).any(): continue
                m = f.average(has[q].astype(float))[:, None]; v = f.average(g[q] * has[q][:, None]) / np.maximum(m, 1e-9); m = (m > 0).astype(float); n = f.smooth_out(m, 12); v = np.where(m > 0, v, f.smooth_out(v * m, 12) / np.maximum(n, 1e-6)) * np.minimum(1, 3 * n); v = f.smooth_out(v, 3)[f.w]; push[q] = np.where(v[:, 2:] > push[q][:, 2:], v, push[q])
        for p in self.part_list:
            q = self.tr[p.id]; f = p.fabric; v = f.average(push[q])
            if movable[q.start]: X[q] += as_one_block(p, v)[f.w]; taut[q] |= np.linalg.norm(v, axis=1)[f.w] > .001
        return taut

    def settle_small_items(self, X, movable, scale):
        """Rings, beads and studs often go through a fabric on purpose. Give each one, as one block, the position it had around that fabric."""
        co = self.co; n = self.lab.max() + 1; rigid = np.concatenate([p.rigid for p in self.part_list]); li, lj = self.lab[co['i']], self.lab[co['I'][:, 0]]; goal = co['e'] * scale[co['i']]; count = lambda b: np.bincount(li, b, n) + np.bincount(lj, b, n)
        def sides(X):
            Q = np.einsum('nk,nkc->nc', co['B'], X[co['I']]); T = X[co['I']]; N = geo.unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); N *= (np.sign((N * self.St_n(X)).sum(1)) * co['direction'])[:, None]; r = ((X[co['i']] - Q) * N).sum(1); return r, N, (r < -.0003) & (r > -.02) & (co['e'] > .0004)
        r, N, bad = sides(X); done = np.zeros((n, 3))
        for _ in range(3):
            move = rigid & (np.bincount(li, bad, n) >= 4); k = move[li] & movable[co['i']] & (np.abs(r) < .02)
            if not k.any(): break
            A = np.zeros((n, 3, 3)); b = np.zeros((n, 3)); np.add.at(A, li[k], N[k][:, :, None] * N[k][:, None]); np.add.at(b, li[k], N[k] * (goal - r)[k][:, None]); m = np.maximum(np.bincount(li[k], minlength=n), 1)[:, None]
            V = np.linalg.solve(A / m[..., None] + .05 * np.eye(3), (b / m)[..., None])[..., 0]; V += done; V *= np.minimum(1, .003 / np.maximum(np.linalg.norm(V, axis=1), 1e-9))[:, None]; V -= done; Y = X + V[self.lab]       # never more than 3 mm: links stay attached
            better = move & (count(sides(Y)[2]) < count(bad)); X = np.where(better[self.lab][:, None], Y, X); done[better] += V[better]; r, N, bad = sides(X)
        return X

    def _over_skin(self, X, shape_name, movable, nearby):
        """Fabric with triangles of several centimetres, as in some clothes of the game: skin comes through between their points. Each point of the skin brings forward the triangle that it goes through, then each layer does the same to the one that covers it."""
        wide = lambda f: len(f.a) and np.median(np.linalg.norm(f.P[f.a] - f.P[f.b], axis=1)) >= COARSE; parts = []
        for p in self.part_list: p.fabric.P = p.Y[p.fabric.rep]; movable[self.tr[p.id].start] and wide(p.fabric) and parts.append(p)
        if not parts: return X
        X = X.copy(); c = self.target(shape_name)[0]; N, G = geo.normals_of(c['P'], c['T'], geo.weld_vertices(c['P'])), bodies.neighbour_regions(bodies.regions(c['W'], c['bone_names']))
        def lift(p, F, points, rounds):
            """points: {} -> points and their normals, wanted height of each triangle met, triangles allowed for them."""
            q = self.tr[p.id]; f = p.fabric
            for _ in range(rounds):
                P, n, wanted, near = points(); x = X[q]; push = np.zeros((len(x), 3))
                for k in np.array_split(np.arange(len(P)), max(1, len(P) // 400)):
                    z, t, w = geo.pierced(P[k], n[k], x[F], .06); need = np.where((t >= 0) & near(k, np.maximum(t, 0)), wanted(k, np.maximum(t, 0)) - z, 0); on = need > 2e-4
                    for i in range(3):
                        v = F[t[on], i]; d = n[k][on] * (need[on] * np.clip(2 * w[on, i], 0, 1))[:, None]; o = np.argsort(need[on]); o = o[np.linalg.norm(d[o], axis=1) > np.linalg.norm(push[v[o]], axis=1)]; push[v[o]] = d[o]
                if not push.any(): return
                a = np.zeros((f.n, 3)); o = np.argsort(np.linalg.norm(push, axis=1)); a[f.w[o]] = push[o]; X[q] = x + as_one_block(p, a)[f.w]
        for p in parts:
            q = self.tr[p.id]; s = self.skins.get(p.place); bare = np.zeros(len(p.Y), bool)       # where the author put no skin, fabric below the body was not hidden
            if s is not None and len(s['P']): bare = ~np.isfinite(geo.Surface(s['P'], s['T']).g.closest(p.Y)[1]) | (geo.Surface(s['P'], s['T']).g.closest(p.Y)[1] > .014)
            e = self.e[q]; F = p.T[(nearby[q][p.T] & ((e[p.T] > -.0002) | bare[p.T] & (e[p.T] > -.02))).all(1)]
            if len(F): above = np.clip(e[F].mean(1), .002, .006); lift(p, F, lambda: (c['P'], N, lambda k, t: above[t], lambda k, t: (p.G[F[t, 0]] * G[k]).sum(1) > .15), 8)
        B = np.array([(a, b, 4 - a - b) for a in range(5) for b in range(5 - a)]) / 4; co = self.co; first = np.array([self.tr[p.id].start for p in self.part_list]); whose = lambda i: np.searchsorted(first, i, 'right') - 1; low, high = whose(co['i']), whose(co['I'][:, 0]); side = np.where(co['ext'], 1, -1)       # the point is in front of the face, or behind
        def samples(r, Y): x = Y[self.tr[r.id]]; F = r.T; m = geo.unit(np.cross(x[F[:, 1]] - x[F[:, 0]], x[F[:, 2]] - x[F[:, 0]])); return np.einsum('sk,nkc->nsc', B, x[F]).reshape(-1, 3), np.repeat(m, len(B), 0)
        for p in parts:
            for r in parts:
                a, b = self.part_list.index(p), self.part_list.index(r); under = side[(low == a) & (high == b)].sum() - side[(low == b) & (high == a)].sum()
                if r is p or under <= 0: continue
                P, n = samples(r, self.Y); z0, t0, _ = zip(*(geo.pierced(P[k], n[k], p.Y[p.T], .001) for k in np.array_split(np.arange(len(P)), max(1, len(P) // 400)))); z0 = np.concatenate(z0); ok = (np.concatenate(t0) >= 0) & (z0 > 0); lift(p, p.T, lambda: (*(v[ok] for v in samples(r, X)), lambda k, t: np.clip(z0[ok][k], .0008, .003), lambda k, t: True), 6)
        return X

    def centres(self, X, S, allow, b, N, faces, movable):
        """Also check the middle of the triangles: a vertex outside is not enough on rounded skin."""
        if not len(faces): return b, N
        e, _, j = S.signed_distance(X[faces].mean(1), allow, True); k = (j >= 0) & (e < .0006) & (e > -.012); m = np.where(k, .0006 - np.where(k, e, 0), 0); b, N = b.copy(), N.copy()
        for c in range(3): v = faces[k, c]; g = m[k] > b[v]; o = np.argsort(m[k][g]); b[v[g][o]] = m[k][g][o]; N[v[g][o]] = S.N[j[k]][g][o]
        b[~movable] = 0; return b, N

    def looseness_of(self):
        """How far each point hangs from the body. Computed again when the outfit was read back from the disk."""
        if not hasattr(self, 'amp'): self._loose(self.field(self.first_shape()))
        return self.amp

    def _loose(self, C):
        """Distance from the body, smoothed along the fabric: a skirt panel moves as one piece."""
        if not hasattr(self, 'amp'):
            m = C.distance(self.Y, self.G); self.amp = np.zeros(len(m))
            for p in self.part_list:
                q = self.tr[p.id]; f = p.fabric; v = f.average(m[q]); l = f.lab; n = l.max() + 1; g = np.zeros(n); np.maximum.at(g, l, v)
                for _ in range(3): v = np.maximum(v, f.smooth_out(v, 25))
                self.amp[q] = np.minimum(f.smooth_out(v, 40), g[l])[f.w]
            co = self.co; pr = co['e'] < .012; i = co['i'][pr]; j = co['I'][pr][:, 0]       # two layers touching each other share the same softness
            for _ in range(3):
                a = self.amp.copy(); np.maximum.at(a, i, self.amp[j]); np.maximum.at(a, j, self.amp[i])
                for p in self.part_list: q = self.tr[p.id]; f = p.fabric; self.amp[q] = f.smooth_out(f.average(a[q]), 20)[f.w]
        return self.amp

    def St_n(self, X):
        N = np.zeros_like(X)
        for p in self.part_list: N[self.tr[p.id]] = geo.normals_of(X[self.tr[p.id]], p.T, p.fabric.w)
        return N[self.co['I'][:, 0]]


def rigids(p, X, scale, which=None):
    """Put small items (buckles, beads, buttons) back without distorting them."""
    X = X.copy(); l = p.fabric.lab[p.fabric.w]; q = p.rigid if which is None else which
    if not q.any(): return X
    return _procrustes(p.Y, X, l, q, scale)


def _procrustes(Y, X, l, q, scale):
    X = X.copy(); n = len(q); c = np.maximum(np.bincount(l, minlength=n), 1)[:, None]; m = lambda V: np.stack([np.bincount(l, V[:, k], n) for k in range(V.shape[1])], 1) / c
    a, b = m(Y), m(X); s = m(scale[:, None]); y = Y - a[l]; x = X - b[l]; H = np.zeros((n, 9))
    for i in range(3):
        for j in range(3): H[:, 3 * i + j] = np.bincount(l, y[:, i] * x[:, j], n)
    U, _, Vt = np.linalg.svd(H.reshape(-1, 3, 3)); D = np.ones((n, 3)); D[:, 2] = np.sign(np.linalg.det(U @ Vt)); R = np.einsum('nji,nj,nkj->nik', Vt, D, U); k = q[l]; X[k] = (b[l] + s[l] * np.einsum('nij,nj->ni', R[l], y))[k]; return X


def other_face(p):
    """For each point of thick fabric, the point on the other face: both must move together (otherwise the lining pokes through)."""
    if not hasattr(p, 'other_face'):
        f = p.fabric; P, N = p.Y[f.rep], p.N[f.rep]; G = geo.Grid(P, .005); i, _ = G.closest(P, lambda a, b: ((N[a] * N[b]).sum(1) < -.6) & (((P[b] - P[a]) * N[a]).sum(1) < 0) & (f.lab[a] == f.lab[b])); p.other_face = np.where(i < 0, np.arange(f.n), i)
    return p.other_face


def as_one_block(p, v, which=None):
    """Same displacement for all points of a small rigid item."""
    q = p.rigid if which is None else which; l = p.fabric.lab; n = len(q); a = np.linalg.norm(v, axis=1) + 1e-9
    if not q.any(): return v
    s = np.bincount(l, a, n); m = np.stack([np.bincount(l, a * v[:, k], n) for k in range(3)], 1) / s[:, None]; return np.where(q[l][:, None], m[l], v)
