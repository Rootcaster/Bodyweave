"""Bodyweave window: what is particular to this program. The rest is in window.py, from_mod.py and to_bodies.py."""
from .window import *
from .from_mod import *
from .to_bodies import *
from .by_size import *

WEARERS = {known_bodies.WOMAN: 'Women', known_bodies.MAN: 'Men', known_bodies.GIANT: 'Roegadyn and Hrothgar men'}


class MainWindow(BySize, ToBodies, FromMod, Window):
    def known(self): return bodies.Catalogue().families()
    read_again = False
    def show_home(self):
        super().show_home()
        if not self.read_again and bodies.outdated() and Path(self.e_mods.text().strip() or '?').is_dir() and not self.busy: self.read_again = True; self.run_setup()       # once, read by a version that did not look for the bodies of the men

    # ----- women, men, Roegadyn and Hrothgar men
    def fill_goal(self):
        race = self.pack.race; cat = bodies.Catalogue(); families = list(dict.fromkeys(cat.families(race) + cat.families())); self.c_family.clear(); [self.c_family.addItem(f, f) for f in families]; k = (config.read_data().get('target_by_race') or {}).get(race) or config.read_data().get('target_family')
        if families: self.show_target(k if k in families else families[0]); return
        empty(self.g_target); self.c_shapes = {}; self.c_legs = {}; self.c_pieces = {}; self.g_target.addWidget(label(project.NO_BODY[race]() + ' ' + txt('The Bodies page tells where to find one.'), 's')); self.g_target.addStretch(1); self.convert_action.setEnabled(False)
    def show_target(self, family, last=None): super().show_target(family, last); k = config.read_data().get('target_by_race') or {}; config.write_data(target_by_race={**k, self.pack.race: family})
    def show_choices(self, p):
        super().show_choices(p)
        if len(p.races) < 2: return
        c = QComboBox(); [c.addItem(txt(WEARERS[r]), r) for r in p.races]; c.setCurrentIndex(p.races.index(p.race)); c.setMinimumWidth(360); l = label('Clothes for', folded=False); l.setMinimumWidth(130); self.g_choices.insertLayout(0, row(l, c, None)); self.c_race = c
        c.activated.connect(lambda i: p.races[i] != self.pack.race and self.run_job(lambda d: self._for_race(p, p.races[i]), self.show_choices, 'Reading the mod', lambda m, d: (c.setCurrentIndex(p.races.index(p.race)), self.show_error(m, d))))
    def _for_race(self, p, race): q = Pack(p.pack_path, p.internal, race=race); [q.garments(k) for k in q.options]; return q
    def goal(self):
        goal = super().goal()
        goal['source_race'] = self.pack.race
        return goal
    def skeletons(self): return f'c{self.p.pack.race}', f'c{self.p.race}'
    def show_outfit(self, p, message=None):
        before = own.VIEW; own.fit(p.race); super().show_outfit(p, message)
        if own.VIEW != before: self.turn(self.cam.yaw)       # taller or smaller people
    def _build_bodies(self, w):
        self.body_race = QComboBox(); [self.body_race.addItem(txt(t), k) for k, t in ((None, 'Everyone'), *WEARERS.items())]; self.body_race.activated.connect(lambda _: self.fill_bodies()); super()._build_bodies(w); w.layout().itemAt(4).layout().insertWidget(1, self.body_race)       # beside the search
    def fill_bodies(self): known_bodies.shown = self.body_race.currentData(); super().fill_bodies()

    def show_bases(self): self.l_base = label('', 'ok'); self.g_choices.addWidget(self.l_base); [c.currentIndexChanged.connect(lambda _: self.show_base()) for c in self.combos.values()]; self.show_base()
    def show_base(self):
        """Body for which the chosen variants were made, measured on their own skin."""
        if not hasattr(self.pack, 'bases'): self.pack.bases = {}; self.cat = bodies.Catalogue()
        found = []
        for pl, c in self.combos.items():
            i = c.currentData()
            if i is None or i < 0 or pl not in PLACES: continue
            if (pl, i) not in self.pack.bases:
                try: s = bodies.read_skin(self.pack.raw_model(self.pack.options[pl][i])); e, d = self.cat.choose(pl, s, self.pack.region_of(), self.pack.options[pl][i]['title'], self.pack.race) if s and len(s['P']) > 60 else (None, None); self.pack.bases[pl, i] = None if d is None else txt('unknown body, read from the outfit') if d > .0002 and s['layout'] == e['layout'] else self.cat.title(e)
                except Exception: self.pack.bases[pl, i] = None
            if self.pack.bases[pl, i]: found.append(f'{txt(NAMES[pl])} : <b>{escape(self.pack.bases[pl, i])}</b>')
        self.l_base.setText(txt('Base recognised') + '<br>' + '<br>'.join(found) if found else txt('This outfit shows no skin: its base is guessed from its name.'))


def main(file_path=None, lang=None): return run(MainWindow, file_path, lang)
