"""What is particular to this program: the measures of its bodies (m), the tools that only it has, its colours and its sentences."""
AREAS = [('Chest', 1.22), ('Waist', 1.10), ('Hips', .95), ('Knees', .52), ('Hem', .09)]       # height of each region
LEAN = -100, 100, 10, 'mm', .5; HEM = -100, 100, 10, 'mm', .5; TRAIN = -150, 150, 25, 'mm', .5       # range, first value, unit and step of these tools
LEG = .086, 0, .01; SHOULDER = .128, 1.345, -.014; ARM = .342, -.342, 0       # left side: middle of the thigh, shoulder, direction of the arm
ARMPITS = 1.26; WAIST = 1.04; WAIST_BLEND = .10       # heights: no straight fall above the first; a garment is lengthened below the second, gradually over the third
SCALE = 1.       # size of a part compared with the original, when nothing can be measured
TRIMS = .0006, .0014, .005       # belts and straps: smallest and largest gap above the fabric, largest move
ZOOM = .05, 9.       # height of the picture, closest and farthest
TOOLS = {}; GROUPS = {}; BRUSHES = ()       # tools that only this program has, their group, and those that rub the fabric
SHAPE_KEYS = False       # keep the spare vertices with which the game flattens a garment below another
VIEW = .80, 1.85, 1.       # 3D views: height of the centre, height of the picture, size of the original body compared with the new one
BRUSH = 3.       # Smooth Brush, first size in cm
TIME = 10, 12       # seconds of a conversion, before any is known: always, and per size
PALETTE = ('#1e1319', '#301f28', '#a94f58', '#d28fa0')       # window, fields, selection, outline of the boxes
BONES = 'c0201', 'c0201'       # races whose skeletons carry the original and the new outfit, in the animations
BIGGER = {       # the same measures for the men and for the big men, from the resting place of their bones
    '0101': dict(AREAS=(1.29, 1.15, .99, .55, .095), LEG=(.093, 0, .015), SHOULDER=(.156, 1.435, -.022), ARM=(.384, -.384, 0), ARMPITS=1.34, WAIST=1.08, WAIST_BLEND=.10, VIEW=(.86, 1.95, 1.)),
    '0901': dict(AREAS=(1.64, 1.42, 1.15, .61, .14), LEG=(.171, 0, .01), SHOULDER=(.311, 1.763, -.03), ARM=(.52, -.52, 0), ARMPITS=1.62, WAIST=1.32, WAIST_BLEND=.12, VIEW=(1.02, 2.45, 1.))}
SAY = dict(       # sentences of the window that are not the same in every program
    setup='This program moves outfits from one body to another: women, men, or Roegadyn and Hrothgar men. Lalafell are not covered. Before you start, it has to read the bodies installed on your computer. None of your files leave your computer.',
    mods_folder='<b>Your Penumbra mod folder</b> (every body it contains is recognised by its shape)',
    read_bodies='Read the bodies',
    home='‹  Library',
    delete_pack='Delete the converted pack…',
    delete_hint='Only the pack created by Bodyweave. The original mod is never touched.',
    removed='The original mod and the packs already created stay on your computer. To correct this outfit again, you will have to convert it again.',
    trash='They go to the trash. The original mod, the outfit in this list and what is already installed in Penumbra are not touched.',
    textures='The real colours of the mod. The skin stays plain, and dyes are not shown.',
    start='Choose a part in the picture or the list, then select a tool.',
    created='<b>{pack}</b> is ready.<br><br>1. Import it into Penumbra.<br>2. Choose the same chest size as your body.<br>3. Try the outfit while moving.<br><br>If you see a problem, go back to the home page and click “I saw a problem in game”.',
    bodies='Bodies',
    bodies_intro='Download a body from its page, install it in Penumbra or add its file here: its dot turns green and you can convert to it.',
    bodies_hint='Every body, with a dot: ready, to download, or not found.',
)


_usual = dict(AREAS=tuple(h for _, h in AREAS), LEG=LEG, SHOULDER=SHOULDER, ARM=ARM, ARMPITS=ARMPITS, WAIST=WAIST, WAIST_BLEND=WAIST_BLEND, VIEW=VIEW)
def fit(race):
    """Take the measures of the women, of the men or of the big men, for the outfit that is about to be shown or corrected."""
    m = dict(BIGGER.get(race, _usual)); AREAS[:] = [(n, h) for (n, _), h in zip(AREAS, m.pop('AREAS'))]; globals().update(m, BONES=(f'c{race}',) * 2)


def title(op): return ''       # another name for an edit in the history
