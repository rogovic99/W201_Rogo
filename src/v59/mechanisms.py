"""Piesele V59. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V58; 1098 și 1167 ies prin scoase.py."""
from copy import deepcopy

from apply import apply

EST = '; cotele sunt estimate din fotografii'
LINER = 'O singură căptușeală, de la spoiler la prag, cu nervuri, urechi, buzunar și limbă; include fosta poziție 1098'+EST
FIX = 'Garnitură pe marginea din afară, șase piulițe de plastic, șurub și piuliță-clemă'+EST
CUP = 'Cupă presată cu două aripi sudate pe lonjeron și bridă pentru furtun și cabluri; include fosta poziție 1167'+EST

LOWER = 'Coborât odată cu tunelul, după înălțimea spinării din fotografii'+EST
SHAFT = 'Lagărul din mijloc și crucea coboară cu circa 26 mm; capetele rămân prinse de cutie și de diferențial'+EST
SILENCER = 'Urcat în cupola podelei, cu toba centrală'+EST
BEAM = 'Urcat cu 18 mm, odată cu capetele traversei'+EST
RADIATOR = 'cleme de arc, ca pe un 190 D din 1986'
LONG = 'Placa din capăt, în dreptul talpei barei, ridicată până la prezonul de sus'+EST
BOOT = 'Pasajul roții, buzunarul și peretele turnate într-o singură piesă, continuată de colțul din spate'+EST
CORNER = 'Colțul din spate al căptușelii: treapta, cutia mică și clapeta în D; stopul rămâne descoperit'+EST

SHELF = 'Raftul din dreptul amortizorului coborât cu 22 mm, ca urechea căptușelii să aibă perete în spate'+EST

APRON = 'O singură foaie continuă, fără triunghiuri rupte și fără fantă la îmbinarea cu tabla din spate'+EST

LINK = 'Mutată odată cu levierul: ochii barei centrale la 221 mm de axă, ai bieletelor la 255 mm'+EST

TEXT = {
    385: 'Levierul bate spre interior, ca în fotografia de dedesubt; caseta a rămas la locul ei'+EST, 172: 'Oglinda levierului casetei, cu ochii mai spre interior'+EST,
    **dict.fromkeys((170, 171, 174, 175, 176, 177, 178, 179, 180, 181), LINK),
    182: 'Tub de 24 mm și cilindru de 26 mm, la 42 mm de bara centrală; cilindrul se oprește înaintea ochiului'+EST, 183: 'Urechea vine cu amortizorul, talpa rămâne pe loc'+EST, 1406: 'Pe axa nouă a amortizorului'+EST,
    794: 'Fundul din spatele cuvei urcă spre volantă, ca în desenele manualului; lasă loc barei de direcție la bracaj'+EST,
    64: APRON, 69: APRON,
    658: 'Două table presate sub galeria de admisie, cu câte două inele de cauciuc și patru piulițe; montajul este dedus'+EST,
    65: SHELF, 70: SHELF, 1197: 'Prins pe peretele dinspre motor, sub motorul pompei; nu mai trece prin tablă spre roată. Locul prinderii este estimat',
    1116: 'Brațe turnate goale, cu talpă în patru șuruburi, inel cu pană și locaș frezat; cel din stânga nu are fotografie'+EST,
    1117: 'Umbrelă ambutisată între braț și tampon, cu pereții în jos peste cauciuc'+EST,
    558: LINER, 563: LINER, 559: FIX, 564: FIX, 67: CUP, 72: CUP,
    1191: 'Spinarea coborâtă la 390-420 mm în față, cu platformă lată de circa 120 mm'+EST,
    **{i: SHAFT for i in (20, 21, 22, 23, 24, 25, 27)}, 26: 'Suportul lagărului coboară cu tunelul'+EST,
    **{i: LOWER for i in (407, 415, 486, 488, 660, 663, 664, 771, 772, 773, 1041, 1042, 1043, 1464)},
    1146: 'Toba urcată cu 76 mm în cupola podelei, cu cochilia de jos mai adâncă și țevile lângă îmbinare'+EST,
    **{i: SILENCER for i in (1141, 1142, 1147, 1236)}, 667: 'Cablul din dreapta trece peste țeava urcată'+EST,
    1120: 'Profil U de circa 114 mm, sub buza de sus a barei, cu o nervură între suporți și capete închise'+EST,
    1121: 'Urcat cu 62 mm, odată cu armătura'+EST,
    1122: 'Suport în Z cu talpa pe capătul lonjeronului'+EST, 1124: 'Suport în Z cu talpa pe capătul lonjeronului'+EST,
    1123: 'Șuruburi pe aripile traversei și piulițe în spatele lonjeronului'+EST, 1125: 'Șuruburi pe aripile traversei și piulițe în spatele lonjeronului'+EST,
    426: 'Două claxoane unul sub altul, în dreapta montantului din mijloc, pe același șurub'+EST,
    427: 'Cablul claxoanelor ajunge de la farul stânga la montant; traseul este estimat',
    1173: 'Montant plin, cu plăcuța claxoanelor numai spre dreapta'+EST,
    973: 'Bucșe jos și patru '+RADIATOR+', în locul tampoanelor ovale'+EST,
    974: 'Cordon întrerupt la cleme'+EST, 1101: 'Patru fante pentru clemele radiatorului'+EST, 1170: 'Fante pentru cleme; plăcuța este mutată între fantă și șurub'+EST,
    68: LONG, 73: LONG,
    1176: 'Lăsătura de la coloană de circa 36 mm, capetele cu 18 mm mai sus, șa îngustă cu două urechi la 72 mm'+EST,
    1177: BEAM, 1178: BEAM, 1179: BEAM, 1180: BEAM,
    1181: 'Suport ambutisat, contrafișă din aluminiu în Y și două tije, cu șuruburile lor, în locul plăcii provizorii'+EST,
    1182: 'Capătul de sus stă pe spatele țevii'+EST,
    429: 'Găurile flanșei de jos cu 16 mm deasupra axului, în dreptul prezoanelor suportului'+EST, 430: 'Piulițele flanșei urcate odată cu găurile'+EST,
    363: 'Buza de jos a gurii din mijloc urcă peste traversă'+EST, 449: 'Ocolește prin față suportul coloanei'+EST, 451: 'Partea de jos turtită cu câțiva milimetri peste traversă'+EST,
    270: 'Trunchiul trece peste traversă și peste prinderile coloanei; traseul este estimat',
    550: BOOT, 552: BOOT, 551: CORNER, 553: CORNER,
    549: 'Covorul ocolește pasajele și lasă descoperite buzunarele; capacul cu nervuri acoperă numai locașul roții'+EST,
    1114: 'Platformă presată în stânga, la nivelul capacului roții, și treaptă în dreapta locașului'+EST,
    507: 'Cricul cu tub, manivelă și braț, mutat între platformă și roată'+EST, 508: 'Arcul galben de la mijlocul cricului și pâsla de sub el'+EST,
    509: 'Cheie cu două tubulare, lângă cric; locul este estimat', 510: 'Husă rulată, pe marginea dreaptă a locașului; locul este estimat',
    511: 'Mutate lângă husă; locul este estimat',
    512: 'Triunghi întreg, prins sub capac, în locul cutiei'+EST, 513: 'Clema cu pârghia „AUF”, în stânga broaștei'+EST,
    554: 'Mutată în decupajul capacului, lângă tamponul din stânga; becul stă între cele două contacte'+EST,
    279: 'Trece pe brațul balamalei, prin ovalul tablei interioare, până la limba lămpii; traseul este estimat',
    324: 'Trei ovale în tabla interioară, lângă tampoane'+EST,
    1272: 'Camele stau la fazele din manual, cu admisia în spatele fiecărui cilindru, și ating tacheții; cursa de 6,7 mm este estimată',
    **{i: ('Admisie mutată în spatele cilindrului, evacuare în față, după manual' if i % 2 == 0 else 'Urmează supapa lui')+'; deschisă cât cere cama în poziția modelată' for i in range(1276, 1296)},
    **{i: 'Profil real 6J×15 H2, cu canal central, 18 găuri de ventilație și marginea la Ø 415 mm în loc de 404; secțiunea discului este estimată' for i in (720, 725, 730, 735, 1014)},
    **{i: 'Talonul stă acum pe scaunul jantei, la Ø 380 mm' for i in (13, 14, 15, 16)},
    1013: 'Se oprește la buza jantei, care are acum diametrul real',
    **{i: 'Mutate spre exterior cu 4,6 mm, odată cu marginea jantei' for i in (723, 728, 733, 738)},
    1015: 'Coborât 20,5 mm, până pe discul jantei',
    **{i: 'Marginea se oprește înainte de buza jantei; inel cu nervuri și 18 nervuri radiale pe spate'+EST for i in (327, 331, 335, 339)},
    **{i: 'Șase cleme și șase sârme elastice, în locul inelului simplu'+EST for i in (328, 332, 336, 340)},
    808: 'Trece pe sub fulia pompei de apă, apoi cu spatele peste rolă, ca în manual; cu 96 mm mai scurtă decât cea de catalog, fiindcă locul fuliilor este estimat',
    809: 'Braț turnat cu rolă de 80 × 25 mm cu 16 spițe, articulație și furcă, după manual; mai subțire decât cel real',
    1343: 'Prins în furca brațului, cu tija jos'+EST, 1344: 'Cârlige lungi, manșon și pârghia lui de tensionare'+EST,
    801: 'Scaunul brațului întinzător mutat la noua articulație'+EST, 967: 'Un cap de șurub mai scund, sub brațul întinzător'+EST,
}


def update(atlas):
    before = {i: deepcopy(atlas.parts(i)) for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n}
    apply(atlas)
    changed = {i for i, p in before.items() if atlas.parts(i) != p}
    assert changed == set(TEXT), changed ^ set(TEXT)
    return TEXT
