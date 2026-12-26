"""Piesele V51. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V50, cu tot cu pozițiile noi."""
from copy import deepcopy

from apply import apply

EST = '; forma după fotografii, cotele estimate'
DOOR_F = 'Element cu membrană, tijă până la broască și două șuruburi; membrana este sub capacul de plastic'
DOOR_R = 'Element cu membrană, prins de tabla din spate a ușii, cu tijă până la pârghia broaștei'
WING = 'Marginea întoarsă spre ușă stă acum pe aripă; înainte era desenată în nodul ușii și dispărea odată cu ea'
PILLAR = 'A primit marginea întoarsă de lângă ușă, care era desenată în nodul ușii'
DOOR = 'Marginile aripii, ale montantului și ale ușii vecine s-au mutat la piesele lor; găuri de trecere pentru furtun și cablu'
CARD = 'Panoul ajunge la ornamentul broaștei, deasupra și sub el, cu buză rotunjită lângă cant, ca în fotografii'
SEAL = 'Garnitura stă turtită sub marginea panoului, lângă broască'
SCREW = 'Șurubul de sus, care stătea în aer lângă scrumiera din față, s-a mutat în spatele consolei, unde îl arată planșa'
POST = 'Găuri pentru contactul ușii, capacul de alături și manșonul furtunului'
PILLAR_A = 'Gaură de trecere pentru furtunul și cablul ușii'
FLOOR = 'Deschideri pentru cele două clapete de aerisire'

TEXT = {
    1413: 'Carcasă neagră din două jumătăți, cu ștuț, conector și urechi, după o pompă Hella 000 800 03 48; numărul de pe ea este cel mai nou din planșă, 124 800 21 48'+EST,
    1414: 'Cutie de spumă din două jumătăți în jurul pompei, sub bancheta din spate, în dreapta'+EST,
    1415: DOOR_F+EST, 1416: DOOR_F+EST, 1417: DOOR_R+EST, 1418: DOOR_R+EST,
    1419: 'Capac subțire, prins cu un șurub peste elementul ușii din spate'+EST, 1420: 'Capac subțire, prins cu un șurub peste elementul ușii din spate'+EST,
    1421: 'Element cu tijă la broasca portbagajului, prins cu două șuruburi pe tabla interioară a capacului'+EST,
    1422: 'Capac de protecție peste elementul portbagajului'+EST,
    1423: 'Element lung, cu știft care blochează clapeta rezervorului și manșon de cauciuc'+EST,
    1424: 'Furtunuri de vid de la pompă la cele șase elemente, cu coturi, cleme și treceri de cauciuc; traseul este estimat după planșa 80/045',
    1425: 'Două distribuitoare pe podea, unul la stâlpul din față și racordul de la pompă; locul celui din stânga este estimat',
    1426: 'Cablaj de la pompă la contactele elementelor, cu conectori și cleme; traseul este estimat după planșa 82/585',
    1428: 'Contact cu tijă și burduf în stâlpul A, cu capac în gaura liberă de sub el'+EST, 1429: 'Contact cu tijă și burduf în stâlpul A, cu capac în gaura liberă de sub el'+EST,
    1431: 'Cutie ovală de plastic, cu garnitură și trei ferestre prin care iese aerul din portbagaj'+EST, 1432: 'Cutie ovală de plastic, cu garnitură și trei ferestre prin care iese aerul din portbagaj'+EST,
    1434: 'Manetă de plastic cu săgeți, prinsă cu un șurub lângă pragul ușii șoferului; capătul cablului vechi ajunge la ea'+EST,
    76: WING, 77: WING, 78: WING, 79: WING, 789: PILLAR, 790: PILLAR,
    1200: DOOR, 1201: DOOR, 1202: DOOR, 1203: DOOR, 875: CARD, 881: CARD, 887: CARD, 893: CARD, 110: SEAL, 117: SEAL, 123: SEAL, 129: SEAL,
    487: SCREW, 489: SCREW,
    654: 'Placă de hârtie pliată cu ramă de cauciuc și plasă metalică, așezată în locașul carcasei; originalul are 379 × 170 × 50 mm și este mai mare decât carcasa din model',
    656: 'Se oprește la peretele carcasei; înainte intra prin element', 657: 'Se oprește la peretele carcasei; înainte intra prin element',
    105: POST, 112: POST, 300: PILLAR_A, 308: PILLAR_A, 1114: FLOOR,
    556: 'Reconstruit: era pus cu susul în jos; fâșia lungă stă sus, peste prag, iar mijlocul coboară în trapez, ca în planșa 69/045',
}


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return {i: TEXT[i] for i in TEXT}
