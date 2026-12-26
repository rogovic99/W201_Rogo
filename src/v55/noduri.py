"""Pozițiile noi din V55: piesele care lipseau față de planșele EPC."""

FIRST = 1435
# ansamblu, secțiune, decalaj în vederea descompusă (m), planșe, [(cheie, componentă, repere, decalaj propriu)]
ASSEMBLIES = [
    ('Ungerea motorului', 'Motor și răcire', [0, -.35, 0], ['01/015', '01/045', '18/015'], [
        ('pompa', 'Pompă de ulei cu sorb și șuruburi', ['18/015:5', '18/015:11', '18/015:17', '18/015:23', '18/015:26', '18/015:29', '18/015:101'], [0, 0, 0]),
        ('supapa', 'Supapă de suprapresiune (bușon, arc, piston)', ['18/015:41', '18/015:47', '18/015:53', '18/015:59'], [0, -.08, 0]),
        ('suport_sorb', 'Suport sorb cu șuruburi', ['18/015:113', '18/015:119', '18/015:125', '18/015:128'], [.08, 0, 0]),
        ('pinion_pompa', 'Pinion pompă de ulei cu șurub', ['18/015:77', '18/015:83', '18/015:89'], [-.08, 0, 0]),
        ('lant_pompa', 'Lanț pompă de ulei', ['18/015:137', '18/015:138'], [-.13, 0, 0]),
        ('patina_pompa', 'Întinzător lanț pompă cu bolț și arc', ['18/015:143', '18/015:149', '18/015:155', '18/015:161'], [-.08, .05, .08]),
        ('senzor', 'Senzor nivel ulei cu inel și șuruburi', ['01/045:143', '01/045:146', '01/045:149', '01/045:155'], [0, 0, .1]),
        ('duze', 'Duze de răcire pistoane (5)', ['01/015:89', '01/015:95'], [0, .1, .08]),
    ]),
    ('Șinele lanțului de distribuție', 'Motor și răcire', [-.25, .2, 0], ['05/015'], [
        ('intinzator', 'Întinzător hidraulic cu inel de etanșare', ['05/015:89', '05/015:101', '05/015:107', '05/015:119', '05/015:155'], [0, 0, -.1]),
        ('sina_chiulasa', 'Șină chiulasă cu știfturi', ['05/015:71', '05/015:77', '05/015:83'], [0, .06, .05]),
        ('sina_bloc', 'Șină bloc cu știfturi', ['05/015:59'], [0, -.06, .05]),
    ]),
    ('Baia de ulei: garnitură și piesă laterală', 'Motor și răcire', [0, -.3, 0], ['01/045'], [
        ('garnitura_baie', 'Garnitură baie de ulei', ['01/045:47'], [0, .06, 0]),
        ('lateral_baie', 'Piesă laterală baie cu garnitură și șuruburi', ['01/045:11', '01/045:17', '01/045:23', '01/045:29'], [0, 0, -.12]),
    ]),
    ('Piese mici ale mecanismului motor', 'Motor și răcire', [0, .3, 0], ['03/015', '03/030', '07/060'], [
        ('sigurante', 'Siguranțe bolț piston (10)', ['03/030:47'], [0, .1, 0]),
        ('axiale', 'Semiinele axiale arbore cotit', ['03/015:125'], [0, -.05, .1]),
        ('pene', 'Pene disc arbore cotit (2)', ['03/015:17'], [-.1, 0, 0]),
        ('variator', 'Variator avans pompă de injecție', ['07/060:11', '07/060:14', '07/060:17', '07/060:20', '07/060:23', '07/060:26'], [-.1, .1, 0]),
    ]),
    ('Inscripții și capace de cric', 'Caroserie', [0, 0, 0], ['75/030', '68/030'], [
        ('sigla190', 'Inscripție „190 D”', ['75/030:65'], [.15, 0, 0]),
        ('sigla25', 'Inscripție „2.5”', ['75/030:80'], [.15, 0, 0]),
        ('clapete_cric', 'Clapete locaș cric (4)', [], [0, -.1, 0]),
        ('suporti_cric', 'Suporți cauciuc cric (4)', ['68/030:56'], [0, -.15, 0]),
    ]),
    ('Podea: traverse și prinderi', 'Caroserie', [0, -.25, 0], ['61/015'], [
        ('traverse', 'Traverse scaune față (stânga și dreapta)', ['61/015:32'], [0, 0, 0]),
        ('console', 'Console șine scaune, spate (4)', ['61/015:20', '61/015:29'], [0, .05, 0]),
        ('intaritura', 'Întăritură sub tunel cu console și șuruburi', ['61/015:47', '61/015:50', '61/015:53'], [0, -.1, 0]),
        ('prinderi_tunel', 'Prinderi pe tunel (frână de mână, lagăr cardanic, cabluri)', ['61/015:11', '61/015:56', '61/015:62', '61/015:65', '61/015:68'], [0, .12, 0]),
        ('suport_cutie', 'Întărituri suport cutie de viteze', ['61/015:44'], [0, -.05, 0]),
        ('prinderi_centuri', 'Prinderi închizătoare spate cu legătură și piulițe', ['61/015:71', '61/015:74', '61/015:77'], [0, .08, 0]),
    ]),
    ('Scurgeri de apă sub parbriz', 'Caroserie', [-.1, .25, 0], ['62/105'], [
        ('scurgeri', 'Scurgeri de apă (stânga și dreapta)', ['62/105:17', '62/105:20'], [0, .05, 0]),
        ('furtun_apa', 'Furtun scurgere stânga cu bridă', ['62/105:23', '62/105:26'], [0, 0, .08]),
        ('jgheab', 'Jgheab în pasajul roții dreapta cu nituri', ['62/105:29', '62/105:32'], [0, 0, -.08]),
    ]),
    ('Dopuri de caroserie', 'Caroserie', [0, -.2, 0], ['68/030'], [
        ('dopuri_podea', 'Dopuri podea', ['68/030:14', '68/030:20', '68/030:65'], [0, 0, 0]),
        ('dopuri_spate', 'Dopuri pasaje roți spate și portbagaj', ['68/030:14', '68/030:44', '68/030:71', '68/030:104'], [.05, 0, 0]),
        ('dopuri_fata', 'Dopuri lonjeroane față', ['68/030:5', '68/030:8', '68/030:23', '68/030:26'], [-.05, 0, 0]),
        ('dopuri_perete', 'Dopuri perete despărțitor', ['68/030:17', '68/030:38', '68/030:59'], [-.08, .1, 0]),
    ]),
    ('Izolații fonice caroserie', 'Interior', [0, .2, 0], ['68/085'], [
        ('izol_perete', 'Izolație perete despărțitor, mijloc și dreapta sus', ['68/085:11', '68/085:14'], [-.1, 0, 0]),
        ('izol_stalpi_a', 'Izolație stâlpi A', ['68/085:26', '68/085:29', '68/085:32'], [-.05, .05, 0]),
        ('izol_prag', 'Izolație lonjeroane (2)', ['68/085:35'], [0, -.05, 0]),
        ('izol_spate', 'Izolație podea și perete spate', ['68/085:71'], [.1, 0, 0]),
        ('izol_bancheta', 'Izolație și pernă tunel sub banchetă', ['68/085:63', '68/085:65'], [0, .08, 0]),
        ('izol_roti', 'Izolație pasaje roți spate', ['68/085:74', '68/085:77'], [0, .05, 0]),
        ('izol_plafon', 'Izolație plafon, laterale și spate', ['68/085:80', '68/085:83'], [0, .15, 0]),
        ('izol_stalpi_c', 'Izolație stâlpi C', ['68/085:86'], [.05, .1, 0]),
        ('nituri_izol', 'Nituri și piulițe izolație podea', ['68/085:53', '68/085:56'], [0, .03, 0]),
    ]),
    ('Console pasaje roți spate', 'Caroserie', [0, .1, 0], ['63/015'], [
        ('console_roti', 'Console pasaje roți spate, interior (2)', ['63/015:35'], [0, 0, 0]),
    ]),
    ('Etichete și plăcuțe', 'Caroserie', [0, .1, 0], ['58/015'], [
        ('eticheta_ulei', 'Etichetă control nivel ulei', ['58/015:59'], [0, .05, 0]),
        ('placuta_tip', 'Plăcuță de tip cu nituri (fără date)', ['58/015:53', '58/015:56'], [0, .05, 0]),
        ('eticheta_racire', 'Etichetă lichid de răcire', ['58/015:62'], [0, .05, 0]),
        ('etichete_presiune', 'Etichete presiune anvelope', ['58/015:44', '58/015:45'], [-.05, 0, 0]),
    ]),
    ('Cutie: lagăre și piese mici', 'Transmisie', [0, -.35, 0], ['26/530', '26/545'], [
        ('capac_fata', 'Capac față cu tub de ghidare', ['26/530:20', '26/530:24', '26/530:22', '26/530:18', '26/530:14', '26/530:26', '26/530:29'], [-.12, 0, 0]),
        ('inele_dop', 'Inele de etanșare la dopuri', ['26/530:50'], [0, -.05, -.05]),
        ('teanc_axial', 'Rulmenți și șaibe între arbori', ['26/545:26', '26/545:29', '26/545:32', '26/545:35', '26/545:38', '26/545:41', '26/545:44', '26/545:47', '26/545:50'], [0, .08, 0]),
        ('arcuri_sincron', 'Arcuri inele sincron', ['26/545:11', '26/545:65', '26/545:109', '26/545:127', '26/545:190'], [0, .1, 0]),
        ('distantiere', 'Distanțiere și siguranță la piesa intermediară', ['26/545:134', '26/545:139', '26/545:140'], [0, .06, 0]),
        ('lagar_spate', 'Șaibă și rulment cu ace, arbore intermediar', ['26/545:178', '26/545:181', '26/545:202'], [0, -.06, 0]),
        ('tabla_marsarier', 'Tablă lângă pinionul de marșarier', ['26/545:163'], [0, -.05, .05]),
    ]),
]


def names():
    """(id, ansamblu, secțiune, componentă, repere, numele nodului, decalaj propriu, cheie). Părintele vine după componentele lui."""
    i = FIRST
    for title, group, offset, epc, parts in ASSEMBLIES:
        single = len(parts) == 1
        for k, (key, label, pos, sub) in enumerate(parts):
            yield i, title, group, label, pos, title if single else f'{title} · {k:02} {label}', sub, key
            i += 1
        i += not single


NEW = [r[0] for r in names()]
ID = {r[7]: r[0] for r in names()}


def add(atlas, rows=None):
    g, table = atlas.g, list(names())
    for title, group, offset, epc, parts in ASSEMBLIES:
        look = dict(grupa=group, deplasare=offset, epc=', '.join(epc))
        ids = []
        atlas.data['registry'].append(dict(name=title, group=group, epc=epc, offset=offset, faces=0, subs=[]))
        atlas.data['geo9'][title] = []
        for i, _, _, label, pos, name, sub, _ in (r for r in table if r[1] == title):
            assert len(g['nodes']) == i
            extras = dict(denumire=label, epc_pos=','.join(pos), **(look if len(parts) == 1 else dict(deplasare_sub=sub)))
            g['nodes'].append(dict(name=name, mesh=len(g['meshes']), extras=extras))
            g['meshes'].append(dict(primitives=[]))
            atlas.data['registry'][-1]['subs'].append(dict(name=label, pos=pos))
            atlas.data['geo9'][title].append([])
            ids.append(i)
            if rows is not None:
                rows.append([str(i), group, title, label, ', '.join(pos)]+['']*11)
        if len(parts) > 1:
            g['nodes'].append(dict(name=title, children=ids, extras=dict(look, epc_ids=', '.join(epc), offset=offset)))
            ids = [len(g['nodes'])-1]
        g['scenes'][0]['nodes'] += ids
