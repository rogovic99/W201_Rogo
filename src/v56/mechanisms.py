"""Piesele V56. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V55, cu tot cu pozițiile noi."""
from copy import deepcopy

from apply import apply
from noduri import ID

EST = '; cotele sunt estimate'
MOVED = 'Forma veche, mutată odată cu pompa de injecție la locul ei din desenul manualului (12 mm mai sus și 4 mm spre motor)'
GEAR = 'Dinți evolventici ca în V48, mărită cu 10% pentru distanța de 62 mm dintre arbori; dinții intră acum în golurile roții vecine'
SEAT = 'Așezată pe traversa scaunului, nu direct pe podea; forma din versiunile anterioare'
ROOF = 'Marginea ascunsă sub tabla montantului C; înainte ieșea cu 2–3 mm și se vedea ca o fantă'
NOTCH = 'Decupaj peste capătul traversei scaunelor'
SILL = 'Pragul are locașurile celor două clapete de cric'

NEW = dict(
    pompa='Carcasă turnată cu capac, sorb cu sită și șuruburi, după o pompă febi 08733 (602 180 28 01)'+EST,
    supapa='Bușon, arc și piston în corpul pompei, pe axa din desenul 18-215'+EST,
    suport_sorb='Colț de tablă de la sorb la capacul palierului, după planșa 18/015'+EST,
    pinion_pompa='36 de dinți, șase găuri și șurub central, după fotografia piesei; dinții sunt în pas cu lanțul',
    lant_pompa='52 de zale simple, câte ies din desenul 05.10-330; trece pe sub întinzător',
    patina_pompa='Braț galben cu bolț, șaibă și arc, care apasă lanțul pompei din afară, ca în manual'+EST,
    senzor='Senzor în peretele băii, cu inel și două șuruburi; adâncimea vine din cota H a lucrării 01.10-315',
    duze='Câte o duză sub fiecare cilindru, prinsă cu un șurub; jetul bate în fundul pistonului'+EST,
    intinzator='Corp filetat cu inel de 27 × 32 mm și tijă, după lucrarea 05.10-310; tija apasă șina',
    sina_chiulasa='Șină dreaptă din plastic cu două știfturi, după febi 10408 (601 052 03 16)',
    sina_bloc='Piesă în unghi cu două știfturi, între pompa de injecție și arborele cotit, din elevația 05.10-330'+EST,
    garnitura_baie='Garnitură subțire pe conturul îmbinării, cu găuri pentru șuruburi'+EST,
    lateral_baie='Capac lateral al băii, cu garnitură și șuruburi, după planșa 01/045'+EST,
    sigurante='Câte două inele de siguranță la fiecare bolț de piston, în canale',
    axiale='Patru semiinele de 2,4 mm lângă palierul axial; care palier este axial nu am putut confirma',
    pene='Două pene disc între arborele cotit și pinion'+EST,
    variator='Contragreutăți, arcuri și segmente între pinion și pompă, după planșa 07/060'+EST,
    sigla190='Litere cromate pe stânga capacului portbagajului; locul și mărimea vin din fotografiile unui 190 D 2.5 din 1991',
    sigla25='Cifre cromate pe dreapta capacului portbagajului; locul și mărimea vin din fotografiile unui 190 D 2.5 din 1991',
    clapete_cric='Clapete aproape pătrate în praguri, cu tub de cric în spate, ca la un 190 D 2.5 din 1991. Dopul rotund din planșă este pentru mașinile de dinainte de facelift',
    suporti_cric='Tampoane de cauciuc sub praguri, lângă fiecare clapetă'+EST,
    traverse='Traversă ambutisată de la prag la tunel, cu capăt sudat, după un 190 E din 1987 cu interiorul scos'+EST,
    console='Console sudate sub capătul din spate al șinelor'+EST,
    intaritura='Tablă cu console și șuruburi sub tunel, după planșa 61/015'+EST,
    prinderi_tunel='Suportul frânei de mână, prinderile lagărului cardanic și ale cablurilor, sudate pe tunel'+EST,
    suport_cutie='Benzile cu găuri de lângă tunel, din V48, acum cu perete sudat de podea și ca piesă separată'+EST,
    prinderi_centuri='Plăcuțe legate între ele, cu piulițe, pentru închizătoarele centurilor din spate'+EST,
    scurgeri='Pâlnii sub grila parbrizului, stânga și dreapta, după planșa 62/105'+EST,
    furtun_apa='Furtun scurt cu bridă, sub scurgerea din stânga'+EST,
    jgheab='Jgheab prins cu nituri în pasajul roții din dreapta'+EST,
    dopuri_podea='Dopuri în găurile podelei văzute la un 190 E din 1987 fără interior; diametrele vin din catalog și din fotografii',
    dopuri_spate='Dopuri în pasajele roților din spate și în portbagaj; locurile sunt estimate după planșa 68/030',
    dopuri_fata='Dopuri în lonjeroanele din față; locurile sunt estimate după planșa 68/030',
    dopuri_perete='Dopuri în peretele despărțitor; locurile sunt estimate după planșa 68/030',
    console_roti='Colțuri de tablă pe pasajele roților din spate, după planșa 63/015'+EST,
    eticheta_ulei='Etichetă roșie cu motor desenat, după originalul A 601 584 00 40; fără numărul de catalog. Locul este estimat',
    placuta_tip='Plăcuță goală, prinsă cu două nituri: nu poartă datele mașinii. Locul este estimat',
    eticheta_racire='Etichetă galbenă pe vasul de expansiune; textul este redat prin linii. Locul este estimat',
    etichete_presiune='Două etichete pe stâlpul din stânga; textul este redat prin linii. Locul este estimat',
    capac_fata='Capac turnat cu nervuri, tub de ghidare, garnitură, simering, șaibă și șase șuruburi, după planșa 26/530'+EST,
    inele_dop='Inele de cupru sub cele două dopuri ale cutiei',
    teanc_axial='Rulmenți cu ace și șaibe între arborele primar și cel secundar, în ordinea din planșa 26/545'+EST,
    arcuri_sincron='Câte un arc de sârmă la fiecare inel de sincronizare'+EST,
    distantiere='Distanțiere și siguranță lângă piesa intermediară, după planșa 26/545'+EST,
    lagar_spate='Șaibă și rulmenți cu ace sub pinionul treptei a cincea, după planșa 26/545'+EST,
    tabla_marsarier='Tablă îndoită lângă pinionul de marșarier; planșa îi arată conturul, locul este dedus',
)
FIT = 'Conturul vine din planșa 68/085, așezată la 1–3 mm de tablă. Fără fotografie a piesei montate; locul și grosimea sunt estimate'
TEXT = {ID[k]: t for k, t in NEW.items()}
TEXT |= {i: FIT for k, i in ID.items() if k.startswith('izol_')}
TEXT[ID['nituri_izol']] = 'Nituri și piulițe care țin izolația podelei; locurile sunt estimate după planșa 68/085'
TEXT |= {i: MOVED for i in (810, 811, 812, 813, 814, 816, 817, 818, 1310, 1316, 1322, 1328, 1329, 1330, *range(1331, 1343))}
TEXT |= {i: GEAR for i in (530, 531, 532, 533, 534)}
TEXT |= {
    960: 'Benzile cu găuri de lângă tunel au trecut la piesa lor, 1465', 961: 'Benzile cu găuri de lângă tunel au trecut la piesa lor, 1465',
    793: 'Fața de jos este la 62 mm sub axul cotit, ca în trei desene ale manualului; înainte era la 94 mm',
    794: 'Refăcută: îmbinarea urcă la 62 mm sub axul cotit, iar baia trece și pe sub capacul distribuției. Formele din lucrările 01.10-315 și 01.10-040',
    795: 'Mutat în peretele noii băi, la locul din desenul 01.10-315', 1271: 'Șuruburile stau pe noul contur al îmbinării',
    1116: 'Brațele ajung la noua față a blocului', 473: 'Conducta ocolește noua baie de ulei',
    1239: 'Cuzineții axiali fac loc semiinelelor', 1240: 'Capacul axial face loc semiinelelor',
    801: 'Capacul lanțului urmează conturul din elevația 05.10-330, cu scobitura pompei de apă', 802: 'Corpul intră în scobitura capacului distribuției', 1347: 'Rotorul stă în corpul mutat al pompei de apă',
    1296: 'Trei rânduri de dinți: două pentru distribuție și unul pentru pompa de ulei; în pas cu lanțurile', 1297: '36 de dinți în pas cu lanțul, la locul nou al pompei', 1298: '36 de dinți în pas cu lanțul',
    1299: 'Lanț dublu de 126 de zale, câte cere motorul OM602; înainte avea 122 și mergea drept, fără șina întinzătorului',
    1300: 'Șină curbată cu bolț, din elevația 05.10-330, apăsată de întinzătorul hidraulic',
    470: 'Capătul urmează pompa de injecție', 967: 'Urmează variatorul pompei de injecție', 968: 'Capătul urmează pompa de vacuum', 985: 'Ocolește pompa de injecție mutată',
    1099: SILL, 1407: SILL, 1408: SILL,
    771: 'Trece peste traversa scaunelor, ca în fotografii', 773: 'Decupată în jurul traverselor și al prinderilor de pe tunel',
    774: 'Marginea urmează mocheta de pe traversă', 776: 'Marginea urmează mocheta de pe traversă', 1024: SEAT, 1036: SEAT,
    486: NOTCH, 488: NOTCH, 824: 'Fundul carcasei urcat cu 11 mm, ca să nu atingă regulatorul pompei de injecție, ridicat la locul lui din desen',
    299: ROOF, 307: ROOF,
    515: 'Alezajele lagărelor sunt la 62 mm distanță, câți au acum și arborii; fața primește capacul cu tub de ghidare', 519: 'Alezajele și găurile axelor de schimbare sunt acum pe axele arborilor',
    520: 'Lagărele din spate sunt pe axele arborilor', 518: 'Dopurile stau pe inelele lor de etanșare', 521: 'Roată melcată pe arborele secundar și pinion cu ax; înainte pinionul nu avea roată',
    528: 'Trepte, caneluri și dantura prizei directe, cu rulment cu role conice în față', 529: 'Trepte și caneluri pentru sincroane, cu rulment cu role conice; sincronul treptei a cincea nu mai este pe el',
    535: 'Corp cu trei cuie, manșon cu canal pentru furcă, inele de sincronizare din alamă și danturi de cuplare', 536: 'Corp cu trei cuie, manșon cu canal pentru furcă, inele de sincronizare din alamă și danturi de cuplare',
    537: 'Mutat pe arborele intermediar, unde îl pune planșa 26/545', 538: 'La 62 mm sub arborele secundar; înainte era la 56 mm, iar alezajele lui la 72 mm',
    539: 'Angrenează cu ambii arbori; înainte dinții se întrepătrundeau', 540: 'Trei axe cu furci turnate care intră în canalele manșoanelor',
    653: 'Jumătatea dinspre motor: element în picioare, buză verticală cu bara clemelor și fața înclinată în care intră manșoanele. Partea ascunsă este estimată',
    654: 'Mărimea reală, 379 × 170 × 50 mm, așezat în picioare: plasa spre motor, hârtia spre capac', 655: 'Capac spre aripă, cu față oblică, gură rotundă, pene și trei cleme, după un 190 D din 1992; colțul din spate este tăiat',
    656: 'Se oprește în gura capacului', 657: 'Se oprește în ștuțul carcasei', 1082: 'Ocolește colțul capacului filtrului',
}


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return {i: TEXT[i] for i in TEXT}
