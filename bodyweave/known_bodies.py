"""Every female body (all races but Lalafell) known to the program: how to recognise it by its name and where its page is. No body is shipped or downloaded: this is only a list."""
import re
XMA, HELIO = 'https://www.xivmodarchive.com/modid/', 'https://heliosphere.app/mod/'
FREE, ACCOUNT, NOWHERE = 'free', 'account', 'nowhere'       # FREE: page checked, direct download without an account. ACCOUNT: the site may ask to sign in. NOWHERE: named by outfits, no page found
MAIN, SLIM, CURVY, MUSCLE, OTHER = 'Most used bodies', 'Slim or androgynous', 'Curvy', 'Muscular', 'Older skin layout (Gen3)'
GEN3 = 'Other skin layout: conversion not tried yet'; CHEST = 'Changes the chest only'; TEXT = 'Also contains: {names}'
# name, pattern (on the name in lower case, + and _ replaced by a space), group, page, access, remark, names for the remark
KNOWN = (
    ('Bibo+', r'\bbibo\b', MAIN, HELIO + 'bibo', FREE), ('Rue+', r'\brue\b', MAIN, HELIO + 'rue', FREE), ('YAB+', r'yet another body|\byab\b', MAIN, HELIO + 'yab', FREE), ('Tre+', r'\btre\b', MAIN, XMA + '38550', ACCOUNT),
    ('LavaBod+', r'lava ?bod|\blava\b|\bla ?rue\b|lavarue', MAIN, HELIO + 'awv0qv39ch0gzavbxxj3js4mb8', FREE, TEXT, 'LaRue, Omoi, Teardrop, Cupcake, Sugar'), ('Neolithe', r'neolithe|neobelly', MAIN, HELIO + 'neolithe', FREE),
    ('Muse+', r'\bmuse\b', SLIM, HELIO + '86ajcavmts1e740efzk50a0ccw', FREE), ('Dionys', r'\bdionys\b', SLIM, HELIO + 'dionys', FREE), ('Tokki', r'\btokki\b', SLIM, HELIO + 'wjvgdjy1ch2xq3gwnx6zpn4hgc', FREE), ('Kräuter', r'kr(ä|a|ae)uter', SLIM, XMA + '32632', ACCOUNT),
    ('Lithe+', r'\blithe\b', SLIM, XMA + '29768', ACCOUNT, 'Retired by its author: replaced by Neolithe'), ('Bibo+ Nymph', r'\bnymph\b', SLIM, XMA + '62886', ACCOUNT), ('Bibo+ Yara', r'\byara\b', SLIM, XMA + '71299', ACCOUNT), ('Bibo+ Vanilla', r'\bbibo\s+vanilla|vanilla bibo', SLIM, XMA + '111563', ACCOUNT),
    ("Wren's Body", r"\bwren", SLIM, XMA + '139680', ACCOUNT), ('KT+', r'\bkt (body|\W|$)', SLIM, XMA + '40243', ACCOUNT), ('Yet Another Masc', r'yet another masc', SLIM, XMA + '103421', ACCOUNT), ('TBSE-F', r'\btbse ?-? ?f\b|body se ?-? ?f\b', SLIM, 'https://schaken-mods.com/forums/topic/194743-the-body-se-f/', ACCOUNT),
    ('Rox+', r'\brox\b|\bbimbo\b', CURVY, HELIO + 'ark1mr1x913376d60hbfbxzj1m', FREE, TEXT, 'Bimbo+ 2.0, Coconut'), ('Citrus+', r'\bcitrus\b', CURVY, HELIO + 'e1yyf33355621cnkmy6sdtm0k4', FREE), ('Rosaline', r'\brosaline\b', CURVY, HELIO + 'rosaline', FREE), ('Rosehip+', r'\brosehip', CURVY, HELIO + 'rosehip', FREE),
    ('Uranus Redux', r'\buranus ?re', CURVY, HELIO + 'uranus-redux', FREE, CHEST), ('Uranus, Jupiter (Bibo+ Plush)', r'\buranus\b|\bjupiter\b', CURVY, XMA + '114124', ACCOUNT), ('Bibo+ Plush', r'\bplush\b', CURVY, XMA + '114082', ACCOUNT), ('Bacchante', r'\bbacchante\b', CURVY, XMA + '114125', ACCOUNT),
    ('Jupiteresque', r'jupiteresque', CURVY, 'https://www.glamourdresser.com/mods/jupiteresque-a-rue-edit', ACCOUNT), ('Lux+', r'\blux\b', CURVY, HELIO + 'bazqvvc3jd0q73v9v922e34ytr', FREE), ('Lux+ Redux', r'\blux\s+redux', CURVY, HELIO + 'w1jj22h9b931d5vm9sw559r00c', FREE), ('Grande+', r'\bgrande\b', CURVY, HELIO + '4pawxv731h0qk4rhn9rygw5840', FREE),
    ('Rue-B', r'\brue ?- ?b\b', CURVY, XMA + '143417', ACCOUNT), ('Yet Another Rue+', r'yet another rue', CURVY, XMA + '89135', ACCOUNT), ('Yet Another Belly', r'yet another belly', CURVY, XMA + '166862', ACCOUNT), ('Yet Another Trickle+', r'yet another trickle', CURVY, XMA + '123146', ACCOUNT), ('Soft Tummy+', r'soft tummy', CURVY, XMA + '165648', ACCOUNT),
    ('Yet Another Titty', r'yet another titty', CURVY, XMA + '101242', ACCOUNT, CHEST), ('Sagii+', r'\bsagii', CURVY, XMA + '119172', ACCOUNT, CHEST), ('Dewdrop', r'\bdewdrop\b', CURVY, XMA + '156751', ACCOUNT, CHEST), ('Gaia', r'\bgaia\b', CURVY, XMA + '134554', ACCOUNT), ('UBimbo', r'\bubimbo\b', CURVY, '', NOWHERE),
    ('Super Buff 2', r'super buff', MUSCLE, XMA + '158098', ACCOUNT), ('Mibo+', r'\bmibo\b', MUSCLE, XMA + '148908', ACCOUNT), ('Bibo+ KNiku', r'\bkniku\b', MUSCLE, XMA + '61658', ACCOUNT),
    ('Pythia 3', r'\bpythia\b', OTHER, HELIO + 'pythia_3', FREE), ('Tight & Firm 3', r'tight ?(&|and|n) ?firm|\btf ?3\b|\btnf\b|\bt&f', OTHER, XMA + '30601', ACCOUNT, GEN3), ('Freyja', r'\bfreyja\b', OTHER, XMA + '31498', ACCOUNT, GEN3), ('Gersimi', r'\bgersimi\b', OTHER, XMA + '33639', ACCOUNT, GEN3),
    ('AB Body', r'\bab body\b', OTHER, XMA + '101701', ACCOUNT, GEN3), ('Doll Body', r'\bdoll body\b', OTHER, XMA + '89035', ACCOUNT, GEN3), ('Eve', r'\beve\b', OTHER, '', NOWHERE, GEN3), ('UNF3', r'\bunf ?3\b', OTHER, '', NOWHERE, GEN3))
# bodies that only change a part: the rest comes from the first of these that is installed
COMPLETED = {'Uranus Redux': ('YAB+', 'Rue+'), 'Uranus, Jupiter (Bibo+ Plush)': ('Bibo+ Plush', 'Bibo+'), 'Bacchante': ('Bibo+ Plush', 'Bibo+'), 'Jupiteresque': ('Rue+',), 'Rosehip+': ('Rox+', 'Citrus+'), 'Rosaline': ('Neolithe', 'Bibo+'), 'Citrus+': ('Rox+', 'Bibo+'), 'LavaBod+': ('YAB+', 'Rue+'), 'Rue-B': ('Rue+',), 'Yet Another Rue+': ('Rue+',),
             'Yet Another Belly': ('YAB+', 'Rue+'), 'Yet Another Trickle+': ('Rue+', 'YAB+'), 'Soft Tummy+': ('YAB+', 'Rue+'), 'Yet Another Titty': ('YAB+', 'Rue+'), 'Yet Another Masc': ('YAB+', 'Rue+'), 'Sagii+': ('Rue+', 'YAB+'), 'Dewdrop': ('YAB+', 'Rue+'), 'Gaia': ('YAB+', 'Rue+'), 'Tokki': ('Tre+',), 'Gersimi': ('Freyja',)}
BASES = ('YAB+', 'Rue+', 'Tre+', 'Bibo+'); FIRST = ('Lux+ Redux', 'Gersimi')       # an edit often carries the name of its base too: the bases are tried last
_by_name = {k[0]: re.compile(k[1]) for k in KNOWN}; _order = [*FIRST, *[k[0] for k in KNOWN if k[0] not in FIRST + BASES], *BASES]


def family_of(name):
    """Which known body a mod is, from its name, or None."""
    n = name.lower().replace('+', ' ').replace('_', ' '); return next((f for f in _order if _by_name[f].search(n)), None)


def table(ready):
    """Rows for the list: (group, name, state, page, access, remark, names). `ready`: families already read on this computer. Bodies the user has that are not in the list come first."""
    have = {f.removesuffix(' (YAS)') for f in ready}; r = [(None, f, 'ready', '', '', '', '') for f in sorted(have - {k[0] for k in KNOWN})]
    for k in KNOWN: name, _, group, page, access, remark, names = (*k, '', '')[:7]; r.append((group, name, 'ready' if name in have else 'missing' if access == NOWHERE else 'available', page, access, remark, names))
    return r
