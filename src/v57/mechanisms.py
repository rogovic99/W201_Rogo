"""Piesele V57. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V56."""
from copy import deepcopy

from apply import apply

EST = '; cotele sunt estimate din fotografii'
CABLE = 'Coborât cu 24 mm odată cu tunelul; forma din versiunile anterioare'
CARPET = 'Urmează podeaua nouă și traversa din fața banchetei'+EST
MAT = 'Scurtat până la fața traversei; forma din versiunile anterioare'
SILL = 'Pragul se oprește la montantul din spate, ca pe mașină'+EST
CUSHION = 'Mutată cu 100 mm în față și 65 mm în jos, după fotografia laterală; toleranță ±25 mm'
BELT = 'Mutată odată cu spătarul; forma din versiunile anterioare'
PIPE = 'Ocolește cupolele noi ale podelei; forma din versiunile anterioare'
HOUSING = 'Carcasă cu buză dreaptă, fața teșită sus și latura dinspre ușă înclinată; conturul de gabarit rămâne cel din V42'+EST
FOOT = 'Picior triunghiular cu vârful în față, care se închide pe latura carcasei'+EST
SHELL = 'Fără resturile piciorului vechi al oglinzii; forma din V51'
BEARING = 'Refăcut pe axa cardanului'+EST

TEXT = {
    23: 'Burduf cu pliuri și buze; '+BEARING.lower(), 24: 'Rulment cu inele și capace; '+BEARING.lower(),
    25: 'Inel de cauciuc și suport cu două urechi, după planșa 41/015'+EST, 26: 'Două șuruburi cu piuliță și șaibă'+EST,
    131: CUSHION, 132: CUSHION, 133: CUSHION+'. Are acum fusta de pânză de sub marginea din față', 134: 'Spătarul mutat cu 78 mm în față; marginea de sus a rămas la poliță; toleranță ±25 mm',
    410: BELT, 418: BELT, 420: BELT, 421: BELT,
    663: CABLE, 665: CABLE, 666: CABLE, 667: CABLE,
    771: CARPET, 772: 'Mocheta urcă pe fața traversei'+EST, 773: 'Izolația urcă pe fața traversei'+EST, 775: MAT, 777: MAT, 783: SILL, 785: SILL,
    958: 'Traversă înaltă de 165–210 mm, cu trei adâncituri ovale presate pe fiecare parte, găuri și fante; trece peste tunel'+EST,
    960: 'Podeaua din spate are cupola pompei de benzină, cu nervurile ei; partea din față rămâne cea veche'+EST,
    961: 'Podeaua din spate are cupola de deasupra tobei, cu nervurile ei; partea din față rămâne cea veche'+EST,
    1103: 'Tăiat unde îl acoperă podeaua nouă; forma din versiunile anterioare', 1191: 'Tunelul coboară cu până la 70 mm spre traversă'+EST,
    1413: PIPE, 1414: PIPE, 1424: PIPE, 1425: PIPE, 1426: PIPE,
    1464: 'Refăcute după coborârea tunelului: șaua lagărului, ghidajul și clemele'+EST, 1472: 'Dopurile din spate stau pe cupole; forma din V56', 1481: 'Perna urmează tunelul coborât; forma din V56',
    709: 'Medalionul de 38 mm are coroană de email albastru cu MERCEDES, BENZ și lauri în relief, câmp argintiu cu mărgele și steaua peste el; rama rămâne cea din V47'+EST,
    714: 'Inel de 74 mm, bandă teșită cu brațe în muchie, pe tijă în clepsidră, dom și talpă de 38 mm'+EST,
    322: 'Stea întreagă, de 99,8 mm, așezată pe mijlocul capacului; înainte, jumătatea de jos era albastră și ținea de panoul spate',
    324: 'A primit tabla lui din spate, care era trecută la panoul spate; forma din versiunile anterioare',
    874: 'Fără tabla capacului și fără jumătatea de stea, mutate la piesele lor',
    12: 'Vergeaua din V18, fără clopotul de cauciuc, care nu există pe mașină',
    1185: 'Soclu de cauciuc tăiat pe înclinarea aripii, piuliță cromată și ghidajul vergelei'+EST, 1186: 'Tub cu treaptă, brida firului de masă și racordul cablului'+EST,
    1187: 'Suport îndoit, brățară și șuruburi, după planșa 82/345'+EST, 1188: 'Fir scurt cu papuc, după planșa 82/345'+EST,
    852: HOUSING, 856: HOUSING, 853: 'Sticlă pe conturul nou al carcasei'+EST, 857: 'Sticlă pe conturul nou al carcasei'+EST, 854: FOOT, 858: FOOT,
    1200: SHELL, 1201: SHELL,
    424: 'Două arcuri de sârmă, tampon și șuruburi, ca în fotografia clapetei deschise'+EST,
    1003: 'Guler moale în jurul gâtului'+EST, 1004: 'Capac metalic cu mâner în diagonală și stea mică'+EST,
    78: 'Aripa este decupată sub clapetă și are lăcașul gurii de alimentare'+EST,
}


def update(atlas):
    before = {i: deepcopy(atlas.parts(i)) for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n}
    apply(atlas)
    changed = {i for i, p in before.items() if atlas.parts(i) != p}
    assert changed == set(TEXT), changed ^ set(TEXT)
    return TEXT
