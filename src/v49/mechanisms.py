"""Greșelile din docs/GRESELI.md, reparate. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V48."""
from copy import deepcopy

from apply import apply

BOX = 'Mutat odată cu caseta, cu 70 mm spre interior'
LINE = 'Traseu mutat pe lângă lonjeronul nou'
LOCK = 'Broasca din V46, acum cu ornamentul negru în formă de C, prins cu un șurub'
PANEL = 'Decupajul din dreptul broaștei urmează conturul ornamentului'
SEAL = 'Garnitura trece turtită pe sub ornamentul broaștei'
PILLAR = 'Fața montantului C cu șanțul din fotografii și cu pragul de sub ochi; colțul de jos nu mai intră în ușă'
FLANGE = 'Urmează flanșa montantului, retrasă lângă colțul de jos al ușii'
LINING = 'Prelungită cu 95 mm în spate, pe sub cureaua închizătoarei, cu gaură pentru șurubul ei'
DUCT = 'Canalul de pe podea are 20 mm înălțime în loc de 12'
MAT = 'Ridicat cu 8 mm deasupra canalului de aer'
CHROME = 'Bagheta cromată trece peste rost, cu bucata dintre ușa din spate și pasaj'
ROD = 'Bieletă pe direcția nouă, după mutarea pârghiilor'
DAMPER = 'Amortizorul, mutat odată cu bara centrală scurtată'

TEXT = {
    68: 'Grindă în formă de U, îngustă, mutată spre interior; fața de jos este mai sus, ca în fotografiile de dedesubt', 73: 'Oglinda lonjeronului stâng',
    74: 'Prinderea mutată pe lonjeronul nou', 957: 'Continuarea sub podea pornește din lonjeronul nou, dreaptă și lățită spre spate', 1100: 'Tabla dinspre roată, sub lonjeronul mutat',
    1123: 'Mutate pe lonjeronul nou', 1125: 'Mutate pe lonjeronul nou', 1168: 'Mutată odată cu lonjeronul', 353: 'Mutat odată cu lonjeronul', 356: 'Mutat odată cu lonjeronul',
    1164: 'Traversa din V48, cu urechile scurtate până la lonjeroanele noi', 1165: 'Șuruburile urechilor scurtate', 1166: 'Suport cu urechea scurtată până la lonjeronul nou',
    155: 'Bara din V48, cu mijlocul adus cu 15 mm spre spate, cât lasă baia de ulei', 156: 'Suport cu șa, bandă aproape verticală și talpă cu șurub, sub lonjeronul nou',
    385: 'Caseta din V46, mutată cu 70 mm spre interior, pe lonjeronul nou', **{i: BOX for i in range(386, 395)}, 168: 'Șuruburi prin lonjeronul nou', 169: 'Tabla mutată odată cu caseta',
    170: 'Bară centrală scurtată, între pârghiile mutate spre interior', 171: 'Articulații mutate sub noile pârghii', 172: 'Pârghie intermediară mutată cu 70 mm spre interior',
    173: 'Suport pe lonjeronul drept mutat', **{i: ROD for i in range(174, 182)}, 182: DAMPER, 183: DAMPER, 1405: DAMPER, 1406: DAMPER,
    433: 'Axul inferior, pe linia dintre coloană și caseta mutată', 434: 'Axul inferior, pe linia dintre coloană și caseta mutată', 435: 'Trecerea prin perete, mutată odată cu axul', 436: 'Mutat odată cu caseta',
    925: 'Bosajul lățit spre tunel, cât cere noul loc al axului de direcție', 778: 'Decupajul urmează bosajul lățit', 926: 'Marginea lasă loc lonjeronului nou',
    **{i: LINE for i in (5, 164, 290, 396, 397, 398, 399, 401, 457, 458, 463, 464, 466, 467, 468, 469, 470, 473, 475)}, 1046: 'Retezat lângă lonjeronul nou',
    968: 'Coboară pe sub filtrul de motorină mărit', 1230: 'Țeava din față trece între motor și pârghia mutată',
    139: CHROME, 140: CHROME, 143: CHROME, 144: CHROME,
    383: 'Pompa din V45, cu gâtul lungit până la fulia adâncă', 1354: 'Fulie mai adâncă, după fotografie', 1355: 'Rotorul, mutat odată cu pompa', 384: 'Rezervor mărit la proporția din fotografie', 1356: 'Mărit odată cu rezervorul',
    395: 'Capătul urmează pompa', 400: 'Capătul urmează rezervorul mărit', 651: 'Filtru la mărimea de catalog Mann WK 817/3 x, cu capul turnat la aceeași scară',
    821: 'Burduful supapei EGR are unsprezece cute, iar tubul drept este scurt', 1328: 'Ocolește mecanismul mărit al accelerației, cu până la 15 mm',
    1134: 'Cablu, reglaj și dop cu circa 25% mai mari', 1135: 'Placă mutată în spatele urechii de pe tubul 4, cu cadru, microîntrerupător și mufă', 1136: 'Pârghie și arc cu circa 25% mai mari',
    289: 'Două cleme cu talpa lungită până la chiulasă, după scoaterea scutului termic',
    542: 'Fără cele două plăcuțe care pluteau lângă tavă',
    568: 'Carcasa din V48, cu bosajul și locașul senzorului ABS pe dreapta nasului',
    1072: 'Senzor pe partea dreaptă a nasului diferențialului, ca în fotografiile de dedesubt', 1073: 'Inel la locul nou al senzorului', 1074: 'Șurub de prindere și colțar cu manșon pe podea',
    1075: 'Cablu de la senzor la colțarul de pe podea', 1076: 'Mutat pe dreapta, la trecerea cablului prin podea', 1196: 'Mufă de 35 de pini pe unitatea ABS, cu mănunchi până la cutia de siguranțe',
    299: PILLAR, 307: PILLAR, 304: FLANGE, 312: FLANGE, 1116: 'Brațul stâng lasă 10 mm până la electromotor; forma rămâne estimată',
    **{i: LOCK for i in (248, 254, 260, 265)}, **{i: PANEL for i in (875, 881, 887, 893)}, **{i: SEAL for i in (110, 117, 123, 129)},
    210: 'Capacul ajunge până aproape de peretele despărțitor, cu circa 55 mm mai adânc pe partea dinspre tunel', 153: 'Fusta de jos se înclină spre față, cu 37 mm la mijloc',
    486: LINING, 488: LINING, 453: DUCT, 454: DUCT, 771: 'Ridicată cu 8 mm deasupra canalelor de aer', 774: MAT, 776: MAT,
}


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return {i: TEXT[i] for i in TEXT}
