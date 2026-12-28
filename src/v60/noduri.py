"""Pozițiile noi din V60: piesele despre care proprietarul a întrebat și cele care mai lipseau față de planșe."""
from base import module

_base = module('noduri', 'v56', 'noduri_v56_v60')
_base.FIRST = 1501
_base.ASSEMBLIES = [
    ('Termostat de motorină și schimbător de căldură', 'Combustibil', [0, -.18, .3], ['47/045'], [
        ('corp', 'Corp termostat motorină cu trei racorduri', [], [0, 0, 0]),
        ('capac', 'Capac termostat motorină (cot verde) cu inel O și siguranță', [], [-.09, 0, 0]),
        ('surub', 'Șurub termostat motorină pe bloc', [], [0, .02, .1]),
        ('furtunuri', 'Furtunuri termostat motorină cu coliere', ['47/045:14', '47/045:17'], [0, .04, .08]),
        ('schimbator', 'Schimbător de căldură motorină, pe ieșirea spre calorifer', [], [.1, .1, .04]),
    ]),
    ('Garnituri și tampoane capotă', 'Caroserie', [0, .18, 0], ['88/120'], [
        ('garn_far', 'Garnituri capotă deasupra farurilor cu nituri', ['88/120:152', '88/120:155'], [-.08, 0, 0]),
        ('garn_aripi', 'Garnituri pe marginea aripilor (485 și 460 mm)', ['88/120:147'], [0, .04, 0]),
        ('tampoane', 'Tampoane capotă pe aripi (2)', ['88/120:80'], [.05, .02, 0]),
    ]),
    ('Prinderi și garnituri lângă faruri', 'Caroserie', [-.2, 0, 0], ['88/015', '68/055'], [
        ('prinderi_panou', 'Șuruburi și tampoane panou sub far', ['88/015:89', '88/015:92'], [0, -.06, 0]),
        ('garn_pasaj', 'Garnituri între pasajul roții și far cu nituri', ['68/055:41', '68/055:44'], [.06, .05, 0]),
    ]),
    ('Folii și amortizoare uși', 'Interior', [0, 0, 0], ['72/200', '73/075'], [
        ('folie_fs', 'Folie ușă față stânga', ['72/200:5'], [0, 0, .12]),
        ('folie_fd', 'Folie ușă față dreapta', ['72/200:5'], [0, 0, -.12]),
        ('folie_ss', 'Folie ușă spate stânga', ['73/075:5'], [0, 0, .12]),
        ('folie_sd', 'Folie ușă spate dreapta', ['73/075:5'], [0, 0, -.12]),
        ('amortizoare', 'Plăci amortizoare pe fețele ușilor (4)', ['72/200:8', '73/075:8'], [0, .05, 0]),
    ]),
    ('Burdufuri cabluri uși', 'Electrice', [0, 0, 0], ['82/075'], [
        ('burduf_fata', 'Burdufuri cabluri uși față cu inele', ['82/075:20', '82/075:23'], [0, 0, 0]),
        ('burduf_spate', 'Burdufuri cabluri uși spate', ['82/075:29'], [0, 0, 0]),
    ]),
    ('Alimentare lunetă încălzită', 'Electrice', [.1, .12, .05], ['82/075'], [
        ('cablu_luneta', 'Cablu lunetă încălzită', ['82/075:42'], [0, 0, 0]),
        ('conector_luneta', 'Conector, suport și șurub cablu lunetă', ['82/075:45', '82/075:48', '82/075:51', '82/075:57'], [0, .04, .04]),
    ]),
    ('Ornament inferior parbriz', 'Caroserie', [-.12, .14, 0], ['67/015'], [
        ('orn_st', 'Ornament sub parbriz, stânga', ['67/015:38'], [0, 0, .06]),
        ('orn_dr', 'Ornament sub parbriz, dreapta', ['67/015:38'], [0, 0, -.06]),
        ('snur', 'Șnur de etanșare și benzi de cauciuc', ['67/015:41', '67/015:44'], [.03, .04, 0]),
        ('cleme_orn', 'Cleme ornament cu nituri', ['67/015:47', '67/015:35'], [0, -.05, 0]),
        ('opritoare', 'Opritoare parbriz jos cu șuruburi și colțare sus', ['67/015:11', '67/015:14', '67/015:16', '67/015:17'], [.03, -.08, 0]),
    ]),
    ('Capace șine centuri', 'Interior', [0, .08, 0], ['91/165'], [
        ('capace_sina', 'Capace șine centuri pe tunel (2)', ['91/165:20'], [0, 0, 0]),
    ]),
    ('Supapă roată de rezervă', 'Roți', [0, .05, 0], ['40/015'], [
        ('supapa_rezerva', 'Supapă și căpăcel, roata de rezervă', ['40/015:75', '40/015:80'], [0, 0, 0]),
    ]),
    ('Cheie și cutii de rezervă', 'Interior', [.15, .1, 0], ['72/030', '58/015'], [
        ('cheie', 'Cheie contact', ['72/030:101'], [.05, 0, 0]),
        ('cutie_becuri', 'Cutie cu becuri de rezervă', ['58/015:50'], [0, 0, 0]),
        ('cutie_sigurante', 'Cutie cu siguranțe de rezervă', ['58/015:47'], [0, .06, 0]),
    ]),
]
names, add = _base.names, _base.add
NEW = [r[0] for r in names()]
ID = {r[7]: r[0] for r in names()}

# Repere EPC corectate la piese deja modelate.


def repere(atlas, rows):
    """773 primește reperele izolației din spate; 147 purta 88/030:29, învelișul întreg al barei, iar piesa este panoul 88/015:86."""
    by_id = {int(r[0]): r for r in rows}
    for i, add_ in ((773, ['68/085:44', '68/085:62']), (147, ['88/015:86'])):
        row, node = by_id[i], atlas.g['nodes'][i]
        pos = [p.strip() for p in row[4].split(',') if p.strip()]
        pos = add_ if i == 147 else pos+[q for q in add_ if q not in pos]
        row[4] = ', '.join(pos)
        node['extras']['epc_pos'] = ','.join(pos)
        next(s for r in atlas.data['registry'] if r['name'] == row[2] for s in r['subs'] if s['name'] == row[3])['pos'] = pos
