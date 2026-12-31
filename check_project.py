"""Quick checks without any body, mod or game file: history, packs inside a .zip, "None" options, other races, changed mods, sizes to compare, textures. Usage: python check_project.py"""
import json, re, struct, tempfile, unittest
import numpy as np
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
from bodyweave.pack import Pack
from bodyweave.project import Project, _same_variants, created_packs, forget, forget_packs
from bodyweave.outfit import Outfit, Shape
MODEL = 'chara/equipment/e0553/model/c0201e0553_{}.mdl'


def write_pack(f, name, none='-Omit-', default=None, reverse=False, medium=b'medium'):
    top = [dict(Name=none, Files={}), dict(Name='Small', Files={MODEL.format('top'): 'small.mdl'}), dict(Name='Medium', Files={MODEL.format('top'): 'medium.mdl'})]; meta = dict(Name=name, FileVersion=4, Groups=[dict(Name='Dress', Type='Single', Options=top[::-1] if reverse else top)])
    if default: meta['DefaultData'] = dict(Files={MODEL.format('top'): default})
    with ZipFile(f, 'w') as z: z.writestr('meta.json', json.dumps(meta)); z.writestr('small.mdl', b'small'); z.writestr('medium.mdl', medium)
    return f


class Checks(unittest.TestCase):
    def setUp(self): t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name)
    def groups(self, pack, i, shapes=('Middy', 'Shini')):
        out = self.d / 'out.pmp'; pack.write_data(out, dict(top=i), dict(top={s: s.encode() for s in shapes}), '1')
        with ZipFile(out) as z: return json.loads(z.read('default_mod.json')), [json.loads(z.read(n)) for n in sorted(z.namelist()) if n.startswith('group_')]

    def test_phrases(self):
        """Never the phrase of the last launch, and the same one until the program is closed."""
        from bodyweave import phrases
        kept = {}
        with patch.object(phrases, '_now', None), patch.object(phrases.config, 'read_data', lambda: dict(kept)), patch.object(phrases.config, 'write_data', kept.update):
            for _ in range(20): before = kept.get('phrase'); phrases._now = None; now = phrases.phrase(); self.assertNotEqual(now, before); self.assertEqual((phrases.phrase(), kept['phrase']), (now, now))

    def test_history(self):
        p = Project.__new__(Project); p.T = SimpleNamespace(follows_chest=lambda i: i.startswith('top'), legs_like={}); p.shape_list = (Shape('Middy'), Shape('Shini')); p.base = {f: {'top:0': 0, 'glv:0': 0} for f in p.shape_list}; p.edits = [dict(amount=1)] * 1100; p.cache, p.pos = {}, 1100
        with patch('bodyweave.project.tools.apply_edit', lambda T, f, X, o: {k: v + o['amount'] * (1 if f == 'Middy' else 2) for k, v in X.items()}):
            self.assertEqual(p.state(Shape('Shini')), {'top:0': 2200, 'glv:0': 1100})       # gloves: always those of the first shape
            p.undo(); p.add_edit(dict(amount=3)); self.assertFalse(p.redo()); self.assertEqual(p.state(Shape('Shini')), {'top:0': 2204, 'glv:0': 1102}); self.assertEqual(p.state(Shape('Middy'), 0)['top:0'], 0); self.assertLess(len(p.cache), 60)

    def test_sizes_of_legs(self):
        """Gloves are made once, trousers per legs, a bra per chest, a dress per pair; and an edit shows what the pack will contain, whatever the size shown."""
        def project(dress):
            p = Project.__new__(Project); p.goal = dict(top=dict(S=0, L=0), dwn=dict(a=0, b=0, c=0)); p.choice = dict(top=0, dwn=0, glv=0); same = dict(a='a', b='a', c='a')
            p.T = SimpleNamespace(follows_chest=lambda i: i.startswith('top'), legs_like=dict(top=dict(a='a', b='a', c='c') if dress else same, dwn=dict(a='a', b='b', c='c'), glv=same)); p.shape_list = (p.shape(),); p._list_shapes()
            p.base = {f: {'top:0': 0, 'dwn:0': 0, 'glv:0': 0} for f in p.shape_list}; p.edits = [dict(amount=1)]; p.pos = 1; p.cache = {}; return p
        p = project(False); self.assertEqual(p.shape_list, ('S / a', 'L / a', 'S / b', 'S / c')); self.assertEqual(p.shown_legs(), ('a', 'b', 'c')); self.assertEqual(p.home('dwn:0', p.shape('L', 'b')), 'S / b'); self.assertEqual(p.home('glv:0', p.shape('L', 'b')), 'S / a')
        with patch('bodyweave.project.tools.apply_edit', lambda T, f, X, o: {k: f for k in X}):
            self.assertEqual(p.state(p.shape('L', 'b')), {'top:0': 'L / a', 'dwn:0': 'S / b', 'glv:0': 'S / a'})
            p = project(True); self.assertEqual(p.shape_list, ('S / a', 'L / a', 'S / b', 'S / c', 'L / c')); self.assertEqual(p.state(p.shape('L', 'c')), {'top:0': 'L / c', 'dwn:0': 'S / c', 'glv:0': 'S / a'})
            self.assertEqual(p.state(p.shape('L', 'b'))['top:0'], 'L / a')       # legs so close that the dress is the same
        self.assertEqual(Shape('S'), 'S'); self.assertIsNone(Shape('S').legs)

    def test_menus_for_the_legs(self):
        """One menu for the chest and one for the legs; a single menu of pairs as soon as a garment depends on both."""
        f = self.d / 'm.pmp'; pieces = ('top', 'dwn', 'glv')
        with ZipFile(f, 'w') as z:
            z.writestr('meta.json', json.dumps(dict(Name='M', FileVersion=4, Groups=[dict(Name=p, Type='Single', Options=[dict(Name='A', Files={MODEL.format(p): p + '.mdl'})]) for p in pieces]))); [z.writestr(p + '.mdl', p) for p in pieces]
        def menus(name, top):
            out = self.d / f'{name}.pmp'; dwn = {Shape(None, 'x/1'): b'dx', Shape(None, 'y'): b'dy'}; Pack(f).write_data(out, dict.fromkeys(pieces, 0), dict(top=top, dwn=dwn, glv={Shape('S'): b'g'}), '1')
            with ZipFile(out) as z:
                self.assertEqual(len(set(z.namelist())), len(z.namelist())); base = json.loads(z.read('default_mod.json')); r = {}
                for n in sorted(z.namelist()):
                    if n.startswith('group_'): g = json.loads(z.read(n)); r[g['Name']] = {o['Name']: ''.join(z.read(v.replace('\\', '/')).decode() for _, v in sorted(o['Files'].items())) for o in g['Options']}
                return r, [z.read(v.replace('\\', '/')) for v in base['Files'].values()]
        r, base = menus('two', {Shape('S'): b's', Shape('L'): b'l'}); self.assertEqual(sorted(map(sorted, r.values())), [['L', 'S'], ['x/1', 'y']]); self.assertEqual(base, [b'g'])
        r, base = menus('one', {Shape(c, l): (c + l[0]).encode() for c in 'SL' for l in ('x/1', 'y')}); (g,) = r.values(); self.assertEqual(g, {f'{c} / {l}': f'd{l[0]}{c}{l[0]}' for c in 'SL' for l in ('x/1', 'y')}); self.assertEqual(base, [b'g'])
        r, _ = menus('legs', {Shape('S'): b's'}); self.assertEqual([list(g) for g in r.values()], [['x/1', 'y']])

    def test_pack_inside_zip(self):
        with ZipFile(self.d / 'all.zip', 'w') as z:
            for n in ('Rue', 'YAB'): z.write(write_pack(self.d / f'{n}.pmp', n), f'{n}.pmp')
        self.assertEqual(Pack(self.d / 'all.zip').title, 'Rue'); self.assertEqual(Pack(self.d / 'all.zip', 'YAB.pmp').title, 'YAB')
        with self.assertRaises(ValueError): Pack(self.d / 'all.zip', 'absent.pmp')

    def test_none_option(self):
        base, g = self.groups(Pack(write_pack(self.d / 'a.pmp', 'A')), 1); self.assertEqual([o['Name'] for o in g[0]['Options']], ['-Omit-', 'Middy', 'Shini']); self.assertEqual(g[0]['DefaultSettings'], 1)
        self.assertFalse(g[0]['Options'][0]['Files'] or g[0]['Options'][0]['Manipulations'] or base['Files'] or base['Manipulations']); self.assertTrue(all(list(o['Files']) == [MODEL.format('top')] and not o['Manipulations'] for o in g[0]['Options'][1:]))
        with self.assertRaises(FileExistsError): self.groups(Pack(self.d / 'a.pmp'), 1)

    def test_each_size_has_its_own_identifier(self):
        """Penumbra refuses a whole mod in which two options share an identifier."""
        f = self.d / 'ids.pmp'; ids = [f'00000000-0000-4000-8000-00000000000{i}' for i in range(3)]
        top = [dict(Id=ids[0], Name='-Omit-', Files={}), dict(Id=ids[1], Name='Small', Files={MODEL.format('top'): 'small.mdl'}), dict(Id=ids[2], Name='Medium', Files={MODEL.format('top'): 'medium.mdl'})]
        with ZipFile(f, 'w') as z: z.writestr('meta.json', json.dumps(dict(Name='I', FileVersion=4, Groups=[dict(Id='00000000-0000-4000-8000-000000000009', Name='Dress', Type='Single', Options=top)]))); z.writestr('small.mdl', b'small'); z.writestr('medium.mdl', b'medium')
        found = []
        for _ in range(2): g = self.groups(Pack(f), 1, ('Middy', 'Vanilla', 'Shini'))[1]; found.append([o['Id'] for o in g[0]['Options']]); (self.d / 'out.pmp').unlink()
        self.assertEqual(len(set(found[0])), 4); self.assertEqual(found[0][0], ids[0]); self.assertEqual(found[0], found[1])       # the same ones at the next export

    def test_shape_order(self):
        base, g = self.groups(Pack(write_pack(self.d / 'o.pmp', 'O')), 1, ('Middy', 'Vanilla', 'Shini')); self.assertEqual([o['Name'] for o in g[0]['Options']], ['-Omit-', 'Middy', 'Vanilla', 'Shini'])
        for o in g[0]['Options'][1:]: self.assertTrue(all(v.endswith(f"top_{o['Name']}.mdl") for k, v in o['Files'].items() if k.endswith('.mdl')))

    def test_empty_option_that_shows_the_default_model(self):
        p = Pack(write_pack(self.d / 'b.pmp', 'B', default='small.mdl')); base, g = self.groups(p, 2); self.assertEqual([o['Name'] for o in g[0]['Options']], ['Middy', 'Shini']); self.assertFalse(base['Manipulations'])

    def test_changed_mod(self):
        f = write_pack(self.d / 'c.pmp', 'C'); p = Pack(f); d = dict(source=str(f), choice=dict(top=1), prints=dict(top=p.fingerprint('top', 1)), variants=dict(top='Medium')); p.z.close(); self.assertEqual(_same_variants(d), dict(top=1))
        write_pack(f, 'C', reverse=True); self.assertEqual(_same_variants(d), dict(top=0))
        write_pack(f, 'C', medium=b'new'); self.assertRaises(ValueError, _same_variants, d); d.pop('prints'); self.assertEqual(_same_variants(d), dict(top=1))

    def test_bodies_to_compare(self):
        names = ('Jacket Tre S', 'Jacket Yab M', 'Jacket Rue M (Yiggles)', 'Jacket Rue L', 'Jacket Yab M Buff', 'Shirt Tre S', 'Jacket Bibo M'); f = self.d / 'd.pmp'
        with ZipFile(f, 'w') as z:
            z.writestr('meta.json', json.dumps(dict(Name='D', FileVersion=4, Groups=[dict(Name='Top - Non-buff', Type='Single', Options=[dict(Name=n, Files={MODEL.format('top'): f'{i}.mdl'}) for i, n in enumerate(names)])])))
            for i in range(len(names)): z.writestr(f'{i}.mdl', bytes([i if i != 6 else 1]))
        p = Pack(f); everything = {'tre', 'yab', 'rue', 'bibo'}
        with patch('bodyweave.pack.bodies.installed', lambda: everything): self.assertEqual(p.suggest('top'), 1); self.assertEqual(sorted(p.same_top(3)), [0, 1, 2, 3]); self.assertEqual(p.same_top(4), [4]); self.assertEqual(p.same_top(5), [5])       # never another garment, never the same model twice
        with patch('bodyweave.pack.bodies.installed', lambda: {'rue', 'yab'}): self.assertEqual(p.suggest('top'), 1)
        with patch('bodyweave.pack.bodies.installed', set): self.assertEqual(p.suggest('top'), 1)

    def test_jacket_worn_as_a_jewel(self):
        J = 'chara/accessory/a0103/model/c0201a0103_wrs.mdl'; f = self.d / 'f.pmp'
        with ZipFile(f, 'w') as z:
            z.writestr('meta.json', json.dumps(dict(Name='F', FileVersion=4, Groups=[dict(Name='Size', Type='Single', Options=[dict(Name=n, Files={MODEL.format('top'): f't{n}.mdl', J: f'j{n}.mdl'}) for n in ('Small', 'Medium')])])))
            for n in ('Small', 'Medium'): z.writestr(f't{n}.mdl', f't{n}'); z.writestr(f'j{n}.mdl', f'j{n}')
        p = Pack(f); self.assertEqual((p.suggest('top'), p.suggest('wrs'), p.with_top('wrs', 0)), (1, 1, 0)); out = self.d / 'fo.pmp'
        p.write_data(out, dict(top=1, wrs=1), {k: {s: b'x' for s in ('Middy', 'Shini')} for k in ('top', 'wrs')}, '1')
        with ZipFile(out) as z: base = json.loads(z.read('default_mod.json')); g = [json.loads(z.read(n)) for n in z.namelist() if n.startswith('group_')]
        self.assertEqual(len(g), 1); self.assertEqual([o['Name'] for o in g[0]['Options']], ['Middy', 'Shini']); self.assertTrue(all(set(o['Files']) == {MODEL.format('top'), J} for o in g[0]['Options']))

    def test_opacity_needs_proof(self):
        import struct
        import numpy as np
        from bodyweave import opacity, textures
        tex = lambda b: struct.pack('<IIHHHH', 0, 0x1450, 8, 8, 1, 1) + bytes(12) + struct.pack('<13I', 80, *[0] * 12) + bytes([b, 0, 0, 255]) * 64
        names = b'chara/x_n.tex\0character.shpk\0'; mtrl = struct.pack('<IHHHHBBBB', 0, 0, 0, len(names), 14, 1, 0, 0, 0) + struct.pack('<HH', 0, 0) + names + struct.pack('<4HI', 0, 0, 0, 1, 0) + struct.pack('<IIB3x', textures.NORMAL, 0, 0)
        def ask(files, attributes=(), shown=''):
            pack = SimpleNamespace(read=files.__getitem__, provided=lambda f: [k for k in files if f(k)]); mesh = SimpleNamespace(get=lambda u: np.array([[.1, .1], [.8, .1], [.1, .8]]), tris=np.array([[0, 1, 2]] * 4), subs=[(0, 3, ()), (3, 1, attributes)])
            return bool(opacity.opaque(pack, SimpleNamespace(T=mesh.tris, mat='/mt_a.mtrl', ms=[mesh]), shown)[-1])       # the optional piece is the last triangle
        M = 'chara/material/mt_a.mtrl'; N = 'chara/x_n.tex'
        self.assertTrue(ask({M: mtrl, N: tex(255)})); self.assertFalse(ask({M: mtrl, N: tex(120)})); self.assertFalse(ask({M: mtrl})); self.assertFalse(ask({M: mtrl, N: tex(255)}, ('atr_tv_a',))); self.assertTrue(ask({M: mtrl, N: tex(255)}, ('atr_tv_a',), 'ab')); self.assertFalse(ask({M: mtrl.replace(b'character.shpk', b'characterglass'), N: tex(255)}))

    def test_skin_seen_through_an_opening(self):
        import numpy as np
        from bodyweave import geo
        c = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * .05; box = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
        seen = lambda T: bool(geo.seen_from_outside(np.zeros((1, 3)), np.array([[0, 0, 1.]]), [(c[T], 0.)])[0]); self.assertFalse(seen(box)); self.assertTrue(seen(box[:-2]))

    def test_models_without_textures(self):
        import io
        def pack(name, options):
            b = io.BytesIO()
            with ZipFile(b, 'w') as z:
                z.writestr('meta.json', json.dumps(dict(Name=name, FileVersion=4, Groups=[dict(Name='G', Type='Multi', Options=options)])))
                for o in options:
                    for v in o['Files'].values(): z.writestr(v, b'/mt_c0201e0001_top_lace.mtrl\0' if v.endswith('.mdl') else name.encode())
            return b.getvalue()
        top = MODEL.format('top'); folder = top.split('/model/')[0]; material = folder + '/material/v0001/mt_c0201e0001_top_lace.mtrl'; f = self.d / 'g.zip'; imc = dict(Type='Imc', Manipulation=dict(Entry=1023, PrimaryId=1, EquipSlot='Body', Variant=1))
        with ZipFile(f, 'w') as z: z.writestr('a/Models only.pmp', pack('Models only', [dict(Name='A', Files={top: 'a.mdl'})])); z.writestr('a/Original.pmp', pack('Original', [dict(Name='A', Files={top: 'a.mdl', material: 'x.mtrl'}, Manipulations=[imc])]))
        p = Pack(f, 'a/Models only.pmp'); self.assertEqual(len(p.notice), 1); self.assertIn('Original', p.notice[0]); out = self.d / 'go.pmp'; p.write_data(out, dict(top=0), dict(top=dict(Middy=b'x')), '1')
        with ZipFile(out) as z: base = json.loads(z.read('default_mod.json')); self.assertEqual(z.read(base['Files'][material].replace('\\', '/')), b'Original')
        self.assertEqual([m['Type'] for m in base['Manipulations']], ['Imc']); g = self.d / 'g.pmp'; g.write_bytes(pack('Models only', [dict(Name='A', Files={top: 'a.mdl'})])); self.assertEqual(len(Pack(g).notice), 1)
        self.assertEqual(Pack(f, 'a/Original.pmp').notice, [])

    def test_different_garments(self):
        def square(x): return SimpleNamespace(vc=3, mat='/mt_c0201e0001_top_a.mtrl', tris=np.array([[0, 1, 2]]), UV=np.array([[x, 0.], [x + .3, 0.], [x, .9]]), el=lambda u: True)
        models = {'small.mdl': [square(0)], 'medium.mdl': [square(0), square(.5)]}; p = Pack(write_pack(self.d / 'h.pmp', 'H')); names = {p.read(k): v for k, v in models.items()}
        with patch('bodyweave.pack.mdl.read', lambda b: (names[b], {})): self.assertEqual(p.garments('top'), [1, 0]); self.assertEqual(p.suggest('top'), 1); self.assertEqual(p.same_top(1), [1])
        names[b'small'] = models['medium.mdl']; p._garments.clear()
        with patch('bodyweave.pack.mdl.read', lambda b: (names[b], {})): self.assertEqual(p.garments('top'), [0, 0]); self.assertEqual(sorted(p.same_top(1)), [0, 1])

    def test_options_of_the_mod(self):
        """A chest panel that is on by default and hides the skin piece “f”, as each option flips its bits."""
        import numpy as np
        from bodyweave import toggles
        group = dict(Type='Imc', Name='Top', DefaultSettings=1, Identifier=dict(PrimaryId=6014, EquipSlot='Body'), DefaultEntry=dict(AttributeMask=32), Options=[dict(Name='Panel', AttributeMask=33), dict(Name='Collar', AttributeMask=4)])
        multi = dict(Type='Multi', Name='More', DefaultSettings=0, Options=[dict(Name='No belt', Manipulations=[dict(Type='Atr', Manipulation=dict(Attribute='atr_belt', Entry=False, Slot='Body', Id=6014))])])
        pack = SimpleNamespace(options=dict(top=[dict(eq='e6014')]), groups=[group, multi], problem={}); s, start = toggles.read(pack, dict(top=0)); self.assertEqual([(t.title, t.on) for t in s], [('Panel', True), ('Collar', False), ('No belt', False)])
        names = ((), ('atr_tv_a',), ('atr_tv_c',), ('atr_tv_f',), ('atr_belt',)); mesh = SimpleNamespace(tris=np.zeros((10, 3), int), subs=[(2 * i, 2, n) for i, n in enumerate(names)]); part = SimpleNamespace(T=mesh.tris, ms=[mesh], place='top')
        seen = lambda: toggles.visible(part, s, start)[::2].tolist(); self.assertEqual(seen(), [True, True, False, False, True]); s[0].on = False; s[1].on = True; s[2].on = True; self.assertEqual(seen(), [True, False, True, True, False])

    def test_pieces_switched_off_then_on(self):
        """A hidden group switches every piece off and the boxes, with a higher priority, switch them on again; at the same priority, the last group decides."""
        from bodyweave import toggles
        atr = lambda n, v: dict(Type='Atr', Manipulation=dict(Attribute=n, Entry=v, Slot='Body', Id=1)); off = dict(Type='Single', Name='Required', Priority=0, Options=[dict(Name='x', Manipulations=[atr('atrx_a', False), atr('atrx_b', False)])]); on = dict(Type='Multi', Name='Pieces', Priority=3, DefaultSettings=1, Options=[dict(Name=n, Manipulations=[atr(f'atrx_{n}', True)]) for n in 'ab'])
        mesh = SimpleNamespace(tris=np.zeros((3, 3), int), subs=[(0, 1, ()), (1, 1, ('atrx_a',)), (2, 1, ('atrx_b',))]); part = SimpleNamespace(id=0, T=mesh.tris, ms=[mesh], place='top')
        def seen(*groups): s, start = toggles.read(SimpleNamespace(options=dict(top=[dict(eq='e1')]), problem={}, groups=list(groups)), dict(top=0)); return s, lambda: toggles.visible(part, s, start).tolist()
        for order in ((off, on), (on, off)):
            s, v = seen(*order); self.assertEqual(v(), [True, True, False]); s[1].on = True; self.assertEqual(v(), [True] * 3); s[0].on = False; self.assertEqual(v(), [True, False, True])
        on['Priority'] = 0; self.assertEqual(seen(off, on)[1](), [True, True, False]); self.assertEqual(seen(on, off)[1](), [True, False, False])

    def test_doubtful_fabric_is_reported(self):
        """Fabric that sat below the reference body is not declared fine when it was visible in the mod; a real lining stays silent."""
        from bodyweave import checks, geo
        n = 21; x = np.linspace(-.05, .05, n); P = np.array([(a, b + .6, 0.) for a in x for b in x]); i = lambda a, b: a * n + b; F = np.array([t for a in range(n - 1) for b in range(n - 1) for t in ((i(a, b), i(a + 1, b), i(a + 1, b + 1)), (i(a, b), i(a + 1, b + 1), i(a, b + 1)))]); S = SimpleNamespace(signed_distance=lambda x, *a: (np.full(len(x), -.004), np.full(len(x), .004), np.zeros(len(x), int)))
        def part(id, z): Q = P + [0, 0, z]; return SimpleNamespace(id=id, T=F, Y=Q if id == 'a' else (Q - [0, .6, 0]) * [5, 5, 1] + [0, .6, 0], G=np.ones((len(P), 1)), area=np.full(len(F), .01 / len(F)), fabric=geo.Fabric(Q, F), rigid=np.zeros(9, bool), place='top')
        def kinds(source, cover):
            p = part('a', 0.); l = [p] + ([part('b', .01)] if cover else []); skin = dict(P=P - [0, 0, .01], T=F); T = SimpleNamespace(target=lambda s: (None, S), tr=dict(a=slice(0, len(P))), J=dict(Middy=np.tile(np.eye(3), (len(P), 1, 1))), e=np.full(len(P), source), part_list=l, src_view=skin); r = checks._part(T, 'Middy', p, p.Y); return [z.problem_kind for z in r[0]], r[1] > 1
        self.assertEqual(kinds(.001, False), (['skin'], True)); self.assertEqual(kinds(-.001, False), (['check'], False)); self.assertEqual(kinds(-.001, True), ([], False))

    def test_setting_suits_every_shape(self):
        """A softer fabric that removes the fold of one shape is refused if it damages another one, and everything goes back as it was."""
        def choose(scores):
            q = Project.__new__(Project); q.say = lambda m: None; q.shape_list = tuple(map(Shape, ('Middy', 'Vanilla', 'Shini'))); q.setting = [1., 1.]; q.auto = []; q.T = SimpleNamespace(per_shape={'top'}, legs_like={}, J={})
            def reshape(f, first): q.T.J[f] = (f, q.setting[0]); return f, q.setting[0]
            q._reshape = reshape; q.base = {f: reshape(f, 'Middy') for f in q.shape_list}
            with patch('bodyweave.project.checks.analyse', lambda T, f, X: ([SimpleNamespace(problem_kind='fold')] if scores[X][1] else [], scores[X][0])): q._choose_setting()
            self.assertEqual(set(q.base.values()), {(f, q.setting[0]) for f in q.shape_list}); self.assertEqual(q.T.J, q.base); return q.setting[0], bool(q.auto)
        l = ('Middy', 'Vanilla', 'Shini'); table = lambda a, b, c, fold: {(f, k): (v, k == 1. and f == fold) for k, r in ((1., a), (1.8, b), (.4, c)) for f, v in zip(l, r)}
        self.assertEqual(choose(table((10, 10, 10), (5, 5, 20), (10, 10, 10), 'Middy')), (1., False)); self.assertEqual(choose(table((10, 10, 10), (5, 9, 9), (10, 10, 10), 'Middy')), (1.8, True)); self.assertEqual(choose(table((10, 10, 40), (10, 10, 60), (10, 10, 12), 'Shini')), (.4, True)); self.assertEqual(choose(table((10, 10, 10), (1, 1, 1), (1, 1, 1), None)), (1., False))

    def test_smooth_brush(self):
        """The brush flattens a bump where it passes, and nothing else: neither the rest, nor the hem, nor the back of a sleeve, nor a seam."""
        from bodyweave import geo, tools
        def part(P, F): f = geo.Fabric(P, F); return SimpleNamespace(id='a', Y=P, T=F, N=geo.normals_of(P, F, f.w), fabric=f, double=False, rigid=np.zeros(f.lab.max() + 1, bool))
        n = 41; x = np.linspace(-.05, .05, n); i = lambda a, b: a * n + b; F = np.array([t for a in range(n - 1) for b in range(n - 1) for t in ((i(a, b), i(a + 1, b), i(a + 1, b + 1)), (i(a, b), i(a + 1, b + 1), i(a, b + 1)))]); flat = np.array([(a, b, 0.) for a in x for b in x]); r = np.linalg.norm(flat, axis=1); P = flat + np.exp(-(r / .005) ** 2)[:, None] * [0, 0, .004]
        p = part(P, F); c = n * n // 2; w = tools.rub_weight(p, P, P[c], P[c], .02, 1., c); k = tools.rub_rounds(p, P, .02); Q = tools.rub(p, P, w, k); self.assertLess(Q[:, 2].max(), .002); self.assertTrue((Q[r > .021] == P[r > .021]).all()); self.assertTrue((tools.rub(p, P, w, k, [c])[c] == P[c]).all())
        e = i(0, n // 2); H = tools.rub(p, P, tools.rub_weight(p, P, P[e], P[e], .02, 1., e), k); self.assertLess(np.abs(H[:n, 0] + .05).max(), 1e-9)       # a straight hem stays where it is
        T = SimpleNamespace(component=lambda j: p, part_list=[p], tr=dict(a=slice(0, len(P))), seams=np.array([c])); j = np.flatnonzero(w > 0); op = dict(tool='smooth_brush', ids=['a'], where_at=j.tolist(), weight=w[j].tolist(), rounds=k, limit=.001)
        with patch.object(tools, 'clear_skin', lambda T, s, X, *a: X), patch.object(tools.trims, 'lay_parts', lambda T, s, X, **a: X): X = dict(a=P); Z = tools.apply_edit(T, 'x', X, op); self.assertTrue(X['a'] is P and (Z['a'][c] == P[c]).all() and (Z['a'] != P).any()); self.assertLessEqual(np.linalg.norm(Z['a'] - P, axis=1).max(), .001 + 1e-9)
        u = np.linspace(0, 2 * np.pi, n); tube = np.array([(.01 * np.sin(a), y, .01 * np.cos(a)) for a in u for y in x]); q = part(tube, F); w = tools.rub_weight(q, tube, tube[n // 2], tube[n // 2], .04, 1., n // 2); self.assertGreater(w[n // 2], .9); self.assertEqual(w[tube[:, 2] < -.005].max(), 0)

    def test_belt_stays_on_the_fabric(self):
        """A belt of the same part, with long triangles, does not cut through the curved fabric below it, and what is laid on it follows. Even on the earrings: some mods put a jacket there."""
        from bodyweave import geo, trims
        def strip(r, y0, y1, n, m): a = np.linspace(-1, 1, n); y = np.linspace(y0, y1, m); i = lambda u, v: u * m + v; return np.array([(r * np.sin(u), v, r * np.cos(u)) for u in a for v in y]), np.array([t for u in range(n - 1) for v in range(m - 1) for t in ((i(u, v), i(u + 1, v), i(u + 1, v + 1)), (i(u, v), i(u + 1, v + 1), i(u, v + 1)))])
        body, cloth, belt = strip(.09, 0, .3, 41, 31), strip(.1, 0, .3, 41, 31), strip(.1035, .14, .16, 9, 2); P = np.concatenate([cloth[0], belt[0]]); F = np.concatenate([cloth[1], belt[1] + len(cloth[0])]); fabric = geo.Fabric(P, F); lab = fabric.lab[fabric.w]; S = geo.Surface(*body, None, .03)
        part = SimpleNamespace(id='a', place='ear', fabric=fabric, rigid=np.zeros(2, bool)); co = dict(i=np.zeros(0, int), I=np.zeros((0, 3), int), B=np.zeros((0, 3)), direction=np.zeros(0), ext=np.zeros(0, bool), e=np.zeros(0)); T = SimpleNamespace(Y=P, T=F, lab=lab, pid=np.zeros(len(P), int), part_list=[part], tr=dict(a=slice(0, len(P))), Ssrc=S, target=lambda s: (None, S), seams=np.zeros(0, int), co=co, St_n=lambda X: np.zeros((0, 3)))
        t, = trims.find(T); self.assertEqual(len(t.vertices), 18); X = P.copy(); b = lab == lab[-1]; X[b] *= [.97, 1, .97]; self.assertGreater(trims.buried(T, 'x', X, t)[0], .2); Z = trims.lay(T, 'x', X); self.assertLess(trims.buried(T, 'x', Z, t)[0], .01); self.assertTrue((Z[~b] == X[~b]).all()); self.assertLessEqual(np.linalg.norm(Z - X, axis=1).max(), trims.FAR + 1e-9)
        again = trims.lay(T, 'x', Z); self.assertTrue((again == Z).all()); X2 = X.copy(); L2 = trims.lay(T, 'x', X, only=[t]); self.assertLess(trims.buried(T, 'x', L2, t)[0], trims.buried(T, 'x', X, t)[0]); self.assertGreater(trims.noticeable(T, 'x', X, t), 0); self.assertEqual(trims.noticeable(T, 'x', Z, t), 0); self.assertTrue((X == X2).all()); self.assertIs(trims.nearest(T, dict(a=X), 'a', int(np.linalg.norm(X[~b] - X[b][8], axis=1).argmin())), t)

    def test_buckle_is_not_a_ribbon(self):
        """A solid object laid on the fabric has a back: lifting its points one by one would tear it, so it is left alone."""
        from bodyweave import geo, trims
        def sheet(r, w, y0, y1, n, m, back=False): a = np.linspace(-w, w, n); y = np.linspace(y0, y1, m); i = lambda u, v: u * m + v; t = np.array([t for u in range(n - 1) for v in range(m - 1) for t in ((i(u, v), i(u + 1, v), i(u + 1, v + 1)), (i(u, v), i(u + 1, v + 1), i(u, v + 1)))]); return np.array([(r * np.sin(u), v, r * np.cos(u)) for u in a for v in y]), t[:, ::-1] if back else t
        def outfit(*pieces):
            P = np.concatenate([p for p, _ in pieces]); o = np.cumsum([0] + [len(p) for p, _ in pieces]); F = np.concatenate([f + k for (_, f), k in zip(pieces, o)]); lab = np.repeat([0] + [1] * (len(pieces) - 1), [len(p) for p, _ in pieces]); return SimpleNamespace(Y=P, T=F, lab=lab, pid=np.zeros(len(P), int), part_list=[SimpleNamespace(id='a', rigid=np.zeros(2, bool))], Ssrc=geo.Surface(*sheet(.09, 1, 0, .3, 41, 31), None, .03))
        cloth, front, back, panel = sheet(.1, 1, 0, .3, 41, 31), sheet(.104, .4, .14, .16, 9, 3), sheet(.1015, .4, .14, .16, 9, 3, True), sheet(.104, .4, .1, .2, 9, 5); self.assertEqual(len(trims.find(outfit(cloth, panel))), 0); self.assertEqual(len(trims.find(outfit(cloth, front))), 1); self.assertEqual(len(trims.find(outfit(cloth, front, back))), 0)

    def test_skin_tucked_below_the_fabric(self):
        """The tip of the chest goes below the fabric, and the rest of the skin does not move."""
        from bodyweave import project
        def sheet(n, z): x = np.linspace(-.05, .05, n); P = np.array([(a, b, z) for a in x for b in x]); i = lambda a, b: a * n + b; return P, np.array([t for a in range(n - 1) for b in range(n - 1) for t in ((i(a, b), i(a + 1, b), i(a + 1, b + 1)), (i(a, b), i(a + 1, b + 1), i(a, b + 1)))])
        skin, T = sheet(41, 0.); r = np.linalg.norm(skin[:, :2], axis=1); skin[:, 2] = np.clip(.004 - r, 0, None); cloth, U = sheet(9, .002)
        with patch('bodyweave.project._shown_fabric', lambda s, X, place: (cloth, U)): q = project._tuck(None, {}, 'top', skin, T)
        self.assertLess(q[:, 2].max(), .002); self.assertTrue((q[r > .012] == skin[r > .012]).all())
        with patch('bodyweave.project._shown_fabric', lambda s, X, place: (cloth, U[:0])): self.assertTrue((project._tuck(None, {}, 'top', skin, T) == skin).all())       # no fabric there: bare skin is left alone

    def kept_project(self, mark='1'):
        from bodyweave import project
        mod = self.d / 'mod.pmp'; mod.exists() or mod.write_bytes(b'mod'); q = project.Project.__new__(project.Project); part = SimpleNamespace(id='top:0', Y=np.zeros((3, 3))); q.pack_path = mod; q.pack = SimpleNamespace(internal=None); q.choice = dict(top=0); q.prints = {}; q.shape_list = (Shape('Medium'),); q.setting = [1., 1.]
        e = lambda p: dict(hash=p + mark); q.goal = dict(top=dict(Medium=e('top')), dwn=dict(A=e('dwn')), glv=e('glv'), sho=e('sho'))
        q.T = SimpleNamespace(bodies=dict(top=dict(hash='source')), part_list=[part], Y=part.Y, J=dict(Medium=np.zeros((3, 3, 3)))); q.base = dict(Medium={'top:0': np.ones((3, 3))}); q.edits = [dict(tool='smooth_out')]; q.auto = ['x']; return q

    def test_kept_results(self):
        from bodyweave import config
        o = patch.object(config, 'DATA', self.d / 'data'); o.start(); self.addCleanup(o.stop); q = self.kept_project(); q.setting = [.4, 1.]; q._save_result([1., 1.]); r = self.d / 'data/results'; self.assertEqual(sorted(f.suffix for f in r.iterdir()), ['.json', '.npz'])
        def again(auto=True, mark='1'): n = self.kept_project(mark); n.edits = []; ok = n._load_result(auto); return ok and (n.setting, n.edits, float(n.base['Medium']['top:0'].sum()))
        self.assertEqual(again(), ([.4, 1.], [dict(tool='smooth_out')], 9.)); self.assertFalse(again(False))       # other setting: not the same positions
        self.assertFalse(again(mark='2')); self.assertTrue(again())       # an updated body never brings back the results of the previous one
        g, = r.glob('*.json'); text = g.read_text(); g.write_text('{"edits": []}'); self.assertFalse(again()); g.write_text('[]'); self.assertFalse(again()); g.write_text(text); self.assertTrue(again())
        z, = r.glob('*.npz'); z.write_bytes(z.read_bytes()[:300]); self.assertFalse(again()); q._save_result([1., 1.]); self.assertTrue(again()); z.unlink(); q.setting = [2., 1.]; q._save_result(None); self.assertFalse(list(r.glob('*.json')))       # a description never stays alone

    def test_other_races(self):
        """A race that uses the very same file follows the converted one; a race with a model of its own goes back to the common one; men and Lalafell are not touched."""
        J = lambda c: MODEL.format('top').replace('c0201', c); rule = lambda race, gender='Female', slot='Body': dict(Type='Eqdp', Manipulation=dict(Entry=8, Gender=gender, Race=race, SetId='553', Slot=slot)); f = self.d / 'r.pmp'
        files = {J('c0201'): 'a.mdl', J('c0801'): 'a.mdl', J('c1801'): 'viera.mdl', J('c0101'): 'man.mdl', J('c1201'): 'lala.mdl'}; rules = [rule('Miqote'), rule('Viera'), rule('Midlander', 'Male'), rule('Lalafell'), rule('Viera', slot='Legs')]
        with ZipFile(f, 'w') as z: z.writestr('meta.json', json.dumps(dict(Name='R', FileVersion=4, Groups=[dict(Name='Size', Type='Single', Options=[dict(Name='A', Files=files, Manipulations=rules)])]))); [z.writestr(n, n) for n in set(files.values())]
        out = self.d / 'ro.pmp'; Pack(f).write_data(out, dict(top=0), dict(top=dict(Medium=b'new')), '1')
        with ZipFile(out) as z:
            l = [json.loads(z.read(n)) for n in z.namelist() if n.endswith('.json') and n != 'meta.json']; every = [o for d in l for o in (d.get('Options') or [d])]; got = {k: z.read(v.replace('\\', '/')) for o in every for k, v in o['Files'].items()}
        self.assertEqual(got, {J('c0201'): b'new', J('c0801'): b'new', J('c0101'): b'man.mdl', J('c1201'): b'lala.mdl'})
        self.assertEqual([(m['Manipulation']['Race'], m['Manipulation']['Slot']) for o in every for m in o['Manipulations']], [('Miqote', 'Body'), ('Midlander', 'Body'), ('Lalafell', 'Body'), ('Viera', 'Legs')])

    def test_pieces_that_go_together(self):
        """The legs follow the LaRue or Yiggle variant of the chest, hands and feet only the Yiggle one."""
        from bodyweave.bodies import twin
        l = [dict(title=t) for t in ('Gen A', 'Small - Gen B', 'LaRue - Gen A', 'LaRue - Small - Gen B', 'Yiggle - LaRue - Small - Gen B')]; h = [dict(title=t) for t in ('Short Nails', 'Yiggle - Short Nails')]
        self.assertEqual([twin(l, 'Small - Gen B', c) for c in ('Omoi', 'LaRue - Omoi', 'Yiggle - LaRue - Omoi')], ['Small - Gen B', 'LaRue - Small - Gen B', 'Yiggle - LaRue - Small - Gen B']); self.assertEqual(twin(l, 'LaRue - Gen A', 'Sugar'), 'Gen A')
        self.assertEqual([twin(h, 'Short Nails', c) for c in ('LaRue - Omoi', 'Yiggle - LaRue - Omoi')], ['Short Nails', 'Yiggle - Short Nails']); self.assertEqual(twin([dict(title='Medium')], 'Medium', 'Yiggle - Large'), 'Medium')

    def test_known_bodies(self):
        """Names met in real packs, and the colour of each dot."""
        from bodyweave.known_bodies import family_of, table
        for name, family in (('LavaBod+ v2.2.5', 'LavaBod+'), ('Rue+', 'Rue+'), ('Yet Another Body+', 'YAB+'), ('Bibo+', 'Bibo+'), ('Uranus Redux', 'Uranus Redux'), ('[Dark & Moon] - Pythia 3.0', 'Pythia 3')): self.assertEqual(family_of(name), family, name)
        t = {r[1]: r[2] for r in table(['Rue+', 'Mine'])}; self.assertGreater(len(t), 50); self.assertEqual([t[n] for n in ('Rue+', 'Mine', 'LavaBod+', 'UBimbo')], ['ready', 'ready', 'available', 'missing'])

    def test_layers_pressed_together(self):
        """A fine sheet 0.3 mm in front of a coarse one is found, and goes back in front after the coarse one has moved."""
        from bodyweave import geo
        from bodyweave.outfit import PRESSED, Outfit
        def sheet(n, z): u = np.linspace(0, .1, n); P = np.array([(x, y, z) for x in u for y in u]); i = np.arange(n * n).reshape(n, n); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); return P, np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        (A, Ta), (B, Tb) = sheet(4, 0.), sheet(21, .0003); P = np.concatenate([A, B]); n = len(A); i, t, w, e = geo.on_faces(P, P, np.concatenate([Ta, Tb + n]), lambda q, f: (q >= n) & (f < len(Ta)), PRESSED)
        self.assertEqual(len(i), len(B)); self.assertTrue(np.allclose(e, .0003) and np.allclose(np.einsum('nk,nkc->nc', w, P[Ta[t]])[:, :2], P[i][:, :2]))
        parts = [SimpleNamespace(id=k, fabric=geo.Fabric(p, f), P=p, Y=p, T=f, N=np.tile([0., 0, 1], (len(p), 1)), rigid=np.zeros(1, bool)) for k, p, f in (('top:0', A, Ta), ('top:1', B, Tb))]
        T = SimpleNamespace(pressed=dict(i=i, I=Ta[t], B=w, e=e), part_list=parts, tr={'top:0': slice(0, n), 'top:1': slice(n, len(P))}); X = P.copy(); X[:n, 2] += .001 * (1 + X[:n, 0] / .1); self.assertTrue((X[n:, 2] < .001).all())
        with patch('bodyweave.outfit.as_one_block', lambda p, v: v): Y = Outfit.press(T, X, np.ones(len(X), bool))
        front = Y[i, 2] - np.einsum('nk,nk->n', w, Y[Ta[t], 2]); self.assertTrue(np.allclose(front, .0003, atol=5e-5)); self.assertTrue(np.allclose(Y[:n], P[:n] + [0, 0, 1] * (.001 * (1 + P[:n, :1] / .1))))

    def test_heels_whose_feet_share_one_texture(self):
        """Both feet drawn with the texture of the same one: each is still recognised as arched. In the texture of the game, where the two sides share one drawing, nothing is looked for in the mirror image."""
        from bodyweave import bodies
        v, z = (g.ravel() for g in np.meshgrid(np.linspace(0, 1, 14), np.linspace(0, 1, 30))); n = len(v); i = np.arange(n).reshape(30, 14); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        one = np.c_[.05 + .05 * v, .02 + .02 * np.sin(3 * v), -.08 + .2 * z]; u = np.c_[.05 + .3 * v, .1 + .3 * z]; left = u * [-1, 1] + [1, 0]; toe = np.tile(z > .7, 2).astype(float)
        def feet(P, right, left, layout): return dict(P=np.concatenate([P * [-1, 1, 1], P]), T=np.concatenate([T, T[:, ::-1] + n]), UV=np.concatenate([right, left]), W=np.c_[1 - toe, toe], bone_names=['j_asi_d_l', 'j_asi_e_l'], layout=layout)
        r = np.radians(25); R = np.array([[1, 0, 0], [0, np.cos(r), -np.sin(r)], [0, np.sin(r), np.cos(r)]]); body = feet(one, u, left, 'bibo'); angle = lambda p, k: np.degrees(np.arccos((np.trace(p[k][0]) - 1) / 2))
        for uv in ((u, left), (u, u), (left, left)):
            skin = feet(one @ R.T, *uv, 'bibo'); p = bodies.foot_pose(body, skin); self.assertEqual(len(p), 4); [self.assertAlmostEqual(angle(p, k), 25, 3) for k in p]
            x, ok = bodies.shift(body, skin, body['UV'], body['P']); self.assertGreater(ok.mean(), .99); self.assertTrue(np.allclose((body['P'] + x)[ok], skin['P'][ok], atol=1e-4))
        game = feet(one, u, u, 'a'); self.assertFalse(bodies.shift(game, game, left[:5], one[:5])[1].any()); self.assertEqual(bodies.merge([body, skin])['layout'], 'bibo'); self.assertEqual(bodies.merge([body, game])['layout'], '')

    def test_no_spike_between_the_toes(self):
        """A few points of a foot that follow the wrong toe move like their neighbours again; the rest of the skin does not change at all."""
        from bodyweave.bodies import even_toes
        x, z = map(np.ravel, np.meshgrid(np.linspace(0, .1, 41), np.linspace(0, .1, 41))); c = (np.arange(40)[:, None] * 41 + np.arange(40)).ravel(); T = np.concatenate([np.stack([c, c + 1, c + 42], 1), np.stack([c, c + 42, c + 41], 1)]); P = np.stack([x, .05 + 0 * x, z], 1)
        d = np.stack([.004 * x / .1, 0 * x, .002 + 0 * x], 1); self.assertTrue(np.array_equal(even_toes(P, T, d), d)); near = np.hypot(x - .05, z - .05); bad = d.copy(); bad[near < .003] += [.006, .003, 0]; r = even_toes(P, T, bad)
        self.assertLess(np.linalg.norm(r - d, axis=1).max(), .0015); self.assertTrue(np.array_equal(r[near > .02], d[near > .02])); self.assertTrue(np.array_equal(even_toes(P + [0, 1, 0], T, bad), bad))

    def test_toe_between_a_nail_and_the_sole(self):
        """The sole and the nail of a toe are not two layers, the toe is between them; the sole and the strap below it are."""
        from bodyweave import geo
        from bodyweave.outfit import Outfit, Part
        def sheet(z, k, up=1): g = np.linspace(-.03, .03, k); x, y = map(np.ravel, np.meshgrid(g, g)); c = (np.arange(k - 1)[:, None] * k + np.arange(k - 1)).ravel(); T = np.concatenate([np.stack([c, c + 1, c + k + 1], 1), np.stack([c, c + k + 1, c + k], 1)]); return np.stack([x, y + .05, 0 * x + z], 1), T[:, ::up]
        def pairs(lift):
            o = Outfit.__new__(Outfit); o.part_list = []; l = sheet(.0055, 13), sheet(-.0055, 21, -1), sheet(-.009, 17, -1)       # nail, sole, strap ; the skin is at 5 mm on both sides
            for i, (P, T) in enumerate(l): p = Part.__new__(Part); p.id, p.place, p.Y, p.T = f'sho:{i}', 'sho', P + [0, lift, 0], T; p.fabric = geo.Fabric(p.Y, T); p.N = geo.normals_of(p.Y, T, p.fabric.w); p.rigid = np.zeros(1, bool); o.part_list.append(p)
            (A, Ta), (B, Tb) = sheet(.005, 21), sheet(-.005, 21, -1); o.Y = np.concatenate([p.Y for p in o.part_list]); o.Ssrc = geo.Surface(np.concatenate([A, B]) + [0, lift, 0], np.concatenate([Ta, Tb + len(A)]), None, .03); o._order_layers(); who = np.repeat([0, 1, 2], [len(p.Y) for p in o.part_list]); return {(int(a), int(b)) for a, b in zip(who[o.co['i']], o.co['pj'])}
        self.assertEqual(pairs(0), {(1, 2), (2, 1)}); self.assertIn((0, 1), pairs(1.))       # elsewhere than on the foot, nothing changes

    def test_toes_of_the_author(self):
        """What the author did to the toes of an arched foot is found again on the new body: a nail has to lie on them."""
        from bodyweave.outfit import Outfit
        x, z = map(np.ravel, np.meshgrid(np.linspace(.03, .1, 21), np.linspace(0, .1, 31))); c = (np.arange(30)[:, None] * 21 + np.arange(20)).ravel(); T = np.concatenate([np.stack([c, c + 1, c + 22], 1), np.stack([c, c + 22, c + 21], 1)]); foot = lambda y: dict(P=np.stack([x, y + 0 * x, z], 1), T=T, UV=np.stack([x * 4, z * 8 + .05], 1), W=np.ones((len(x), 1)), bone_names=['a'], layout='bibo')
        lift = .004 * z / .1; a, b, skin = foot(.02), foot(.03), foot(.02 + lift); o = SimpleNamespace(skins=dict(sho=skin), _sunk=lambda *k: np.zeros(len(x), bool)); o.toes = Outfit._own_toes(o, a)
        self.assertTrue(np.allclose(Outfit._with_toes(o, a)['P'], skin['P'], atol=3e-4)); self.assertTrue(np.allclose(Outfit._with_toes(o, b)['P'], b['P'] + np.stack([0 * x, lift, 0 * x], 1), atol=3e-4)); o.toes = None; self.assertIs(Outfit._with_toes(o, b), b)

    def test_bodies_do_not_pile_up_in_memory(self):
        """Every body is compared with the skin of the mod, but only the chosen one stays in memory."""
        from bodyweave import bodies
        x, y = map(np.ravel, np.meshgrid(np.linspace(-.1, .1, 21), np.linspace(1, 1.2, 21))); c = (np.arange(20)[:, None] * 21 + np.arange(20)).ravel(); T = np.concatenate([np.stack([c, c + 1, c + 22], 1), np.stack([c, c + 22, c + 21], 1)])
        def body(k): return dict(P=np.stack([x, y, .1 + k * .002 * np.sin(20 * y)], 1), T=T, W=np.ones((441, 1)), bone_names=['a'], UV=np.stack([x * 4 + .5, y * 4 - 4 + .1], 1), layout='bibo')
        C = bodies.Catalogue.__new__(bodies.Catalogue); C.c = {}; C.f = [dict(file=str(k), place='top', family=f'body {k}', title='', naked=True, target=False, layout='bibo') for k in range(6)]
        with patch('bodyweave.bodies._load', lambda f: body(int(f.stem))): e, gap = C.choose('top', body(3)); self.assertEqual((e['file'], gap), ('3', 0.)); C.read_data(e); self.assertLessEqual(len(C.c), 2)

    def test_piece_without_a_triangle(self):
        """The last piece of fabric may have vertices and no triangle: the mod still converts."""
        from bodyweave import geo
        from bodyweave.outfit import Outfit, Part
        o = Outfit.__new__(Outfit); o.part_list = []; g = np.linspace(-.1, .1, 9); x, y = map(np.ravel, np.meshgrid(g, g)); c = (np.arange(8)[:, None] * 9 + np.arange(8)).ravel(); T = np.concatenate([np.stack([c, c + 1, c + 10], 1), np.stack([c, c + 10, c + 9], 1)])
        for i, z in enumerate((.002, .006)):
            p = Part.__new__(Part); p.id, p.place, p.T = f'top:{i}', 'top', T; p.Y = np.stack([x, y + 1, 0 * x + z], 1)
            if i: p.Y = np.concatenate([p.Y, [[.031, 1.012, .0023]]])
            p.fabric = geo.Fabric(p.Y, T); p.N = geo.normals_of(p.Y, T, p.fabric.w); p.rigid = np.zeros(1 + i, bool); o.part_list.append(p)
        o.Y = np.concatenate([p.Y for p in o.part_list]); o.Ssrc = geo.Surface(np.stack([2 * x, y + 1, 0 * x], 1), T, None); o._order_layers(); self.assertGreater(len(o.co['i']), 0)

    def test_notes_of_this_version(self):
        """Every version has its patch notes in the three languages, shown by GitHub on its page, and its place in the changelog and in the application sheet."""
        from bodyweave import config, updates
        d = Path(__file__).parent; s = (d / 'packaging' / 'release_notes.md').read_text(encoding='utf-8'); self.assertEqual(s.splitlines()[0], f'# Patch notes · {config.VERSION}'); self.assertIsNotNone(updates.version_key(config.VERSION))
        for l in ('English', 'Français', 'Deutsch'): self.assertIn('\n- ', s.split(f'\n## {l}\n')[1].split('\n## ')[0], l)
        self.assertIn(f'version="{config.VERSION.replace("-", "~")}"', (d / 'packaging' / 'io.github.rootcaster.Bodyweave.metainfo.xml').read_text(encoding='utf-8'))
        c = (d / 'CHANGELOG.md').read_text(encoding='utf-8'); self.assertEqual(re.findall(r'(?m)^## \[(\d[^]]*)\]', c)[0], config.VERSION); self.assertIn(f'\n[{config.VERSION}]: ', c)

    def test_hole_on_the_chest(self):
        """A small round hole on the chest is filled; the neck, and a hole elsewhere, are left alone."""
        from bodyweave.bodies import closed
        t = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        def ring(y): r = np.stack([np.cos(t), np.sin(t)], 1); P = np.concatenate([np.c_[r * a + [0, y], np.full(16, .1)] for a in (.01, .06)]); i = np.arange(16); j = (i + 1) % 16; return dict(P=P, T=np.concatenate([np.stack([i, i + 16, j + 16], 1), np.stack([i, j + 16, j], 1)]), W=np.ones((32, 1)), UV=P[:, :2], bone_names=['a'])
        p = ring(1.25); q = closed(p); self.assertEqual((len(q['P']), len(q['T'])), (33, len(p['T']) + 16)); F = q['P'][q['T']]; n = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0])[:, 2]; self.assertTrue((n > 0).all()); low = ring(.5); self.assertIs(closed(low), low)

    def test_combined_boxes_that_bring_nothing(self):
        """Boxes that work together keep their files in containers: their names have none, and the pack is written all the same."""
        f = write_pack(self.d / 'g.pmp', 'M')
        with ZipFile(f) as z: meta = json.loads(z.read('meta.json'))
        meta['Groups'] += [dict(Name='Boxes', Type='Combining', Options=[dict(Name='A')], Containers=[dict(Files={}), dict(Files={'chara/x.tex': 'x.tex'})]), dict(Name='Nothing', Type='Combining', Options=[dict(Name='B')], Containers=[dict(Files={}), dict(Files={})])]
        with ZipFile(f, 'w') as z: z.writestr('meta.json', json.dumps(meta)); z.writestr('small.mdl', b'small'); z.writestr('medium.mdl', b'medium'); z.writestr('x.tex', b't')
        out = self.d / 'go.pmp'; Pack(f).write_data(out, dict(top=0), dict(top=dict(Medium=b'new')), '1')
        with ZipFile(out) as z: g = {k['Name']: k for k in (json.loads(z.read(n)) for n in z.namelist() if n.startswith('group_'))}; self.assertEqual(z.read('x.tex'), b't')
        self.assertNotIn('Nothing', g); self.assertEqual([c['Files'] for c in g['Boxes']['Containers']], [{}, {'chara/x.tex': 'x.tex'}]); self.assertEqual(g['Boxes']['Options'], [dict(Name='A')])

    def test_penumbra_folder_and_crossing_est_and_multi(self):
        """An installed Penumbra mod folder opens directly; crossing copies Est skeleton entries and promotes Multi garment textures."""
        mod_dir = self.d / 'LiveMod'; mod_dir.mkdir()
        M = lambda c, p='top': MODEL.format(p).replace('c0201', c)
        est = dict(Type='Est', Manipulation=dict(Entry=12, Gender='Male', Race='Midlander', SetId=553, Slot='Body'))
        opts = [dict(Name='Hat', Files={'chara/hat.tex': 'hat.tex'}), dict(Name='Coat', Files={M('c0101'): 'm.mdl', 'chara/coat.tex': 'coat.tex'}, Manipulations=[est])]
        (mod_dir / 'meta.json').write_text(json.dumps(dict(Name='LiveMod', FileVersion=4, Groups=[dict(Name='Install', Type='Multi', DefaultSettings=3, Options=opts)])))
        for fn in ('hat.tex', 'm.mdl', 'coat.tex'): (mod_dir / fn).write_bytes(fn.encode())
        p = Pack(mod_dir, race='0101'); self.assertEqual(p.title, 'LiveMod'); out = self.d / 'crossed.pmp'
        p.write_data(out, dict(top=0), dict(top=dict(Medium=b'new')), '1', target='0201')
        with ZipFile(out) as z:
            base = json.loads(z.read('default_mod.json')); g = [json.loads(z.read(n)) for n in z.namelist() if n.startswith('group_')]
        self.assertEqual(set(base['Files']), {M('c0201'), 'chara/coat.tex'})
        self.assertIn(('Female', 'Midlander', 12), [(m['Manipulation']['Gender'], m['Manipulation']['Race'], m['Manipulation']['Entry']) for m in base['Manipulations'] if m['Type'] == 'Est'])
        self.assertEqual([o['Name'] for o in g[0]['Options']], ['Hat', 'Coat'])
        out2 = self.d / 'same.pmp'; p.write_data(out2, dict(top=0), dict(top=dict(Medium=b'new')), '1')
        with ZipFile(out2) as z: g2 = [json.loads(z.read(n)) for n in z.namelist() if n.startswith('group_')]
        self.assertEqual([o['Name'] for o in g2[0]['Options']], ['Hat'])

    def test_list_of_outfits(self):
        source = write_pack(self.d / 'mod.pmp', 'M'); made = [self.d / 'v1.pmp', self.d / 'v2.pmp']; [ZipFile(m, 'w').writestr('bodyweave/top.mdl', b'x') for m in made]
        f = self.d / 'M.json'; f.write_text(json.dumps(dict(source=str(source), exports=[str(source), *map(str, made), str(self.d / 'moved.pmp')]))); self.assertEqual(created_packs(json.loads(f.read_text())), made)       # never the original mod, nor a missing file
        forget_packs(f, made[:1]); self.assertEqual(created_packs(json.loads(f.read_text())), made[1:]); a = forget(f); f.write_text('{}'); b = forget(f)
        self.assertFalse(f.exists()); self.assertTrue(a.exists() and b.exists() and a != b and source.exists() and all(m.exists() for m in made))

    def test_enabled_option_wins(self):
        """As in Penumbra: the chosen variant, then an enabled option, then what the mod always puts, then the options left aside."""
        from bodyweave import pictures
        o = lambda **k: dict(Files=dict(k)); g = dict(Type='Single', DefaultSettings=1, Options=[o(a='off', b='off', c='off', d='off'), o(a='on', b='on')]); p = SimpleNamespace(options=dict(top=[dict(option=o(a='chosen'))]), problem=o(a='always', b='always', c='always'), groups=[g], part_names={n: n for n in ('off', 'on', 'chosen', 'always')})
        self.assertEqual(pictures._files(p, 'top', 0), dict(a='chosen', b='on', c='always', d='off'))

    def test_textures(self):
        from bodyweave import pictures, textures
        def tex(rgba): return struct.pack('<IIHHHH', 0, 0x1450, 2, 2, 1, 1) + bytes(12) + struct.pack('<13I', 80, *[0] * 12) + bytes([rgba[2], rgba[1], rgba[0], rgba[3]]) * 4
        def mtrl(folder):
            names = [f'chara/{folder}/{n}.tex' for n in ('n', 'id')]; s = b''.join(n.encode() + b'\0' for n in names) + b'character.shpk\0'; at = [0, len(names[0]) + 1, len(names[0]) + len(names[1]) + 2]; table = np.zeros((32, 32), '<f2'); table[2, :3] = 1, 0, 0; table[3, :3] = 0, 0, 1
            return struct.pack('<IHHHHBBBB', 0, 0, 2048, len(s), at[2], 2, 0, 0, 0) + struct.pack('<4H', at[0], 0, at[1], 0) + s + table.tobytes() + struct.pack('<4HI', 0, 0, 0, 2, 0x10) + struct.pack('<IIBBBB', textures.NORMAL, 0, 0, 0, 0, 0) + struct.pack('<IIBBBB', textures.INDEX, 0, 1, 0, 0, 0)
        m = 'chara/equipment/e0001/material/v000%d/mt_c0201e0001_top_a.mtrl'; data = {'1.mtrl': mtrl('lost'), '2.mtrl': mtrl('ok'), 'n.tex': tex((128, 128, 90, 255)), 'id.tex': tex((17, 255, 0, 255))}; o = dict(Files={m % 1: '1.mtrl', m % 2: '2.mtrl', 'chara/ok/n.tex': 'n.tex', 'chara/ok/id.tex': 'id.tex'})
        p = SimpleNamespace(options=dict(top=[dict(option=o, eq='e0001')]), problem={}, groups=[], part_names={k: k for k in data}, read=data.__getitem__); part = SimpleNamespace(place='top', mat='/mt_c0201e0001_top_a.mtrl')
        with patch('bodyweave.pictures._from_game', lambda p: None):
            t = pictures.dress(p, dict(top=0), part); self.assertEqual(t.colour[5, 5].tolist(), [255, 0, 0, 90]); self.assertTrue(t.see_through and not t.one_sided); o['Files'].pop(m % 2); self.assertIsNone(pictures.dress(p, dict(top=0), part))

    def test_men(self):
        """A mod for women and for men: only the chosen clothes are converted, the others stay; Highlander men get their own model where the author made one."""
        M = lambda c, p='top': MODEL.format(p).replace('c0201', c); rule = lambda race, gender: dict(Type='Eqdp', Manipulation=dict(Entry=8, Gender=gender, Race=race, SetId='553', Slot='Body')); f = self.d / 'both.pmp'; names = ('woman', 'man', 'high', 'elezen', 'roe', 'hroth')
        files = dict(zip(map(M, ('c0201', 'c0101', 'c0301', 'c0501', 'c0901', 'c1501')), (n + '.mdl' for n in names)))
        with ZipFile(f, 'w') as z: z.writestr('meta.json', json.dumps(dict(Name='Suit', FileVersion=4, Groups=[dict(Name='Suit', Type='Single', Options=[dict(Name='A', Files=files, Manipulations=[rule('Highlander', 'Male'), rule('Elezen', 'Male'), rule('Elezen', 'Female')])])]))); [z.writestr(n + '.mdl', n) for n in names]
        p = Pack(f); self.assertEqual((p.race, p.races), ('0201', ['0201', '0101', '0901'])); p = Pack(f, race='0101'); self.assertEqual(p.options['top'][0]['file_path'], 'man.mdl'); self.assertTrue(p.for_highlander(p.options['top'][0])); out = self.d / 'men.pmp'; new = b'new'; p.write_data(out, dict(top=0), dict(top={'-': new}), '1', high={id(new): b'new high'})
        with ZipFile(out) as z: d = json.loads(z.read('default_mod.json')); got = {k: z.read(v.replace('\\', '/')) for k, v in d['Files'].items()}
        self.assertEqual(got, {M('c0201'): b'woman', M('c0101'): b'new', M('c0301'): b'new high', M('c0901'): b'roe', M('c1501'): b'hroth'}); self.assertEqual([(m['Manipulation']['Race'], m['Manipulation']['Gender']) for m in d['Manipulations']], [('Highlander', 'Male'), ('Elezen', 'Female')])
        out = self.d / 'switch.pmp'
        p.write_data(out, dict(top=0), dict(top={'-': new}), '1', target='0901')
        with ZipFile(out) as z:
            d = json.loads(z.read('default_mod.json'))
            got = {k: z.read(v.replace('\\', '/')) for k, v in d['Files'].items()}
        self.assertEqual(got[M('c0101')], b'man')
        self.assertEqual(got[M('c0901')], new)
        self.assertNotIn(M('c1501'), got)
        self.assertEqual({m['Manipulation']['Race']: m['Manipulation']['Entry'] for m in d['Manipulations'] if m['Manipulation']['Race'] in ('Roegadyn','Hrothgar')}, {'Roegadyn':8,'Hrothgar':0})
        p = Pack(f, race='0901'); self.assertFalse(p.for_highlander(p.options['top'][0]))

    def test_names_of_the_men(self):
        """Each variant of TBSE under its own name, and never a body of another kind."""
        from bodyweave import bodies, known_bodies as k
        for n, r in {'[HS] The Body SE': 'TBSE', 'The Body SE-X IVCS2 V1_1_0': 'TBSE-X', '[HS] The Body SE-X ALT (For Midlanders)': 'TBSE-X ALT', '[HS] The Body SE-Q': 'TBSE-Q', '[HS] The Body SE - Bara Body Edit': 'Bara Body Edit', 'Chain - TBSEX': 'TBSE-X', 'TBSE-F': None, 'Rue+': None}.items(): self.assertEqual(k.family_of(n, k.MAN), r, n)
        self.assertEqual(k.family_of('TBSE-F'), 'TBSE-F'); self.assertEqual(k.family_of('The hrBody 3 IVCS2', k.GIANT), 'HR3'); self.assertIsNone(k.family_of('The Body SE'))
        e = lambda place, family, **m: dict(file=place + family, place=place, hash=place + family, family=family, title='-', naked=True, layout='b', target=True, **m); index = [e(p, 'Rue+') for p in bodies.PLACES] + [e(p, 'TBSE', race='0101') for p in bodies.PLACES] + [e('top', 'TBSE-Q', race='0101')]
        with patch('bodyweave.bodies.catalogue_index', lambda: index):
            c = bodies.Catalogue(); self.assertEqual((c.families(k.WOMAN), c.families(k.MAN), c.families(k.GIANT)), (['Rue+'], ['TBSE', 'TBSE-Q'], [])); self.assertEqual(c.usual('glv', 'TBSE-Q')['family'], 'TBSE'); self.assertFalse(bodies.outdated()); self.assertTrue(bodies.ready())
            self.assertRaises(ValueError, c.choose, 'top', None, None, '', k.GIANT)
        with patch('bodyweave.bodies.catalogue_index', lambda: index[:4]): self.assertTrue(bodies.outdated())

    def test_skin_through_a_large_triangle(self):
        """The height of the fabric along the normal of the skin: in front, behind, beside, and the outermost of two layers."""
        import numpy as np
        from bodyweave import geo
        t = np.array([[[0, 0, 1.], [1, 0, 1.], [0, 1, 1.]], [[0, 0, 1.01], [1, 0, 1.01], [0, 1, 1.01]]]); P = np.array([[.2, .2, .995], [.2, .2, 1.04], [.2, .2, .9], [2, 2, 1.]]); n = np.tile([0, 0, 1.], (4, 1))
        z, i, w = geo.pierced(P, n, t, .06); np.testing.assert_allclose(z[:2], [.015, -.03]); self.assertEqual(i.tolist(), [1, 1, -1, -1]); np.testing.assert_allclose(w[0], [.6, .2, .2])

    def test_measures(self):
        """The tools reach the shoulders and the hips of the people who wear the outfit, and the measures of the women come back."""
        from bodyweave import own, tools
        before = (list(own.AREAS), own.SHOULDER, own.VIEW); own.fit('0901'); self.assertGreater(tools.AREAS[0][1], 1.6); self.assertEqual(own.BONES, ('c0901', 'c0901')); own.fit('0201'); self.assertEqual((tools.AREAS, own.SHOULDER, own.VIEW), before); self.assertEqual(own.BONES, ('c0201', 'c0201'))

    def test_body_added_before_the_first_reading(self):
        """A body added from a file at the first launch: the bodies are still to be read, and none of their parts may be missing."""
        from bodyweave import bodies
        l = [dict(family='Bibo+', place=p, target=True) for p in bodies.PLACES]; game = dict(family='Vanilla', place='top', target=False)
        for index, r in (([], False), ([e | dict(added=True) for e in l], False), (l + [game], True), ([e | dict(added=True) for e in l] + [game], True), (l[:2] + [game], False)):
            with patch('bodyweave.bodies.catalogue_index', lambda: index): self.assertEqual(bodies.ready(), r)
        with tempfile.TemporaryDirectory() as d, patch('bodyweave.bodies.DATA', Path(d) / 'app_data'), patch('bodyweave.bodies._Mod', lambda p: SimpleNamespace(name='Bibo+')), patch('bodyweave.bodies.read_body', lambda m, race: [1]), patch('bodyweave.bodies._write_body', lambda folder, index, *a: index.append(dict(l[0]))):
            self.assertEqual(bodies.add_body('Bibo+.pmp'), 'Bibo+'); self.assertTrue(bodies.catalogue_index()[0]['added']); self.assertFalse(bodies.ready())


if __name__ == '__main__': unittest.main()
