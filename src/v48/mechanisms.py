"""Piesele de sub mașină. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V47."""
from copy import deepcopy

import materials48
from apply import apply

SPRING = {52: 'Arc conic vopsit, așezat între brațul arcului și talerul din caroserie, după punctele de prindere din fotografii', 53: 'Tampon de cauciuc cu buză, sub talerul din caroserie',
          54: 'Amortizor cu gaz, tub și ochi de prindere jos, înclinat după punctele din fotografii', 55: 'Bolț, șaibă și piuliță în urechea brațului',
          56: 'Prinderea de sus, aliniată la noua axă a amortizorului', 1390: 'Tija, aliniată la noua axă', 1391: 'Pistonul, aliniat la noua axă', 1392: 'Ghidajul tijei, aliniat la noua axă', 1393: 'Tamponul de compresie, aliniat la noua axă'}
ARMS = {216: 'Suport de roată turnat, cu urechi pentru cele cinci brațe și loc pentru rulment', 218: 'Articulația dintre suport și brațul arcului',
        219: 'Braț presat, lat la mijloc și îngust spre cadru, cu scaunul arcului și buzele de margine', 220: 'Bolțuri cu șaibă și piuliță în cele două capete',
        221: 'Capac de plastic cu profil bombat, cele patru găuri din fotografii și cleme', 222: 'Braț de cambrare presat, cu bucșe la capete', 223: 'Bolțurile brațului de cambrare',
        224: 'Braț de tracțiune, din cadru spre partea de sus a suportului', 225: 'Bolțurile brațului de tracțiune', 226: 'Bieletă cu cap sferic și manșon de reglaj',
        227: 'Piulițele bieletei', 228: 'Braț de împingere în formă de U, de la cadru la partea de jos a suportului', 229: 'Bolțurile brațului de împingere',
        230: 'Manșonul de plastic al brațului de împingere', 1395: 'Miezul articulației, mutat odată cu axa ei'}
HUB = 'Forma din V47, adusă la fața de prindere a jantei, ET 49'
BRAKE = {601: HUB, 602: HUB, 603: 'Etrierul stă în spatele punții, ca în fotografii, la adâncimea dată de ET 49; forma din V47', 604: 'Plăcuțele, mutate odată cu etrierul', 605: 'Scutul, rotit odată cu etrierul'}
INNER = {**{i: HUB for i in (217, 233, 1364, 1365, 1366, 1378, 1379, 1380, 946, 947, 953, 954, 731, 736)}, **{i: HUB for r in (range(1367, 1371), range(1381, 1385)) for i in r},
         **{i: 'Mutat odată cu etrierul' for i in (1371, 1372, 1385, 1386)},
         **{i: 'Obada din V8; discul este întors spre exterior, cu fața de prindere la ET 49 și bombat peste etrier' for i in (730, 735)}}
SHAFT = {942: 'Forma din V12, vopsită negru', 943: 'Forma din V12, cu finisaj de oțel închis', 945: 'Forma din V12, cu rugina din fotografii, lungită până la butuc'}

TEXT = {
    **INNER, **SPRING, **{i+6: t for i, t in SPRING.items() if i < 60}, **{i+9: t for i, t in SPRING.items() if i > 1000},
    **ARMS, **{i+16: t for i, t in ARMS.items() if i < 1000}, 1404: ARMS[1395], **BRAKE, **{i+6: t for i, t in BRAKE.items()}, **SHAFT, **{i+7: t for i, t in SHAFT.items()},
    292: 'Două traverse unite prin brațe în X, cu urechile celor cinci brațe pe fiecare parte și găurile din fotografii', 293: 'Suportul din față al punții, cu lagăr',
    294: 'Plăcile și șuruburile din spate ale punții', 295: 'Lagăre mari de cauciuc cu taler și șurub, în față', 296: 'Lagăre de cauciuc cu taler și șurub, în spate',
    568: 'Carcasă turnată cu fețe teșite, nervuri, dop de umplere și flanșe laterale', 570: 'Capac din spate cu talpă și nervură', 571: 'Șuruburile capacului, pe contur',
    573: 'Forma din V12, cu finisaj de oțel închis', 579: 'Discurile flanșelor de ieșire',
    159: 'Bară îndoită pe deasupra brațelor, cu capete turtite', 160: 'Bucșe de cauciuc și bride pe caroserie', 161: 'Biele scurte cu bucșe, îndoite prin fața etrierului',
    1230: 'Țeava din față păstrată până la suport, apoi cot în S și catalizatorul din tunel', 1232: 'Șuruburi, piulițe și inel între catalizator și tobă',
    1146: 'Două cochilii presate cu bordură, brâuri transversale și stea; stă pe dreapta, în fața punții', 1147: 'Tampon rotund pe suport, în spatele tobei', 1236: 'Ștuț cu guler până la clemă',
    1141: 'Țeavă pe sub semiaxa dreaptă, apoi spre stânga; tobă ovală cu mantaua din trei câmpuri și capăt simplu', 1142: 'Clemă cu șurub la îmbinarea din fața punții',
    1143: 'Două inele de cauciuc', 1144: 'Cârlige de sârmă pe podeaua portbagajului',
    1047: 'Scut lung în S sub podeaua din dreapta, cu margine răsfrântă', 1048: 'Jgheab boltit cu ondulații, deasupra catalizatorului', 1049: 'Scut cu nervuri între toba din spate și podea', 1050: 'Șuruburi cu șaibă',
    1105: 'Taler rotund pentru arc, pe lonjeron', 1107: 'Taler rotund pentru arc, pe lonjeron', 1111: 'Locașurile amortizoarelor în caroserie',
    1112: 'Pereții din V18, cu lonjeroane care urcă peste punte', 1103: 'Peretele de sub banchetă, decupat pentru arborele cardanic',
    1113: 'Podeaua din V18, în culoarea stratului de protecție', 1114: 'Locaș de roată mai mare și mai spre dreapta, cu stea presată, cupă de scurgere, ochi de remorcare și nervuri laterale',
    956: 'Forma din V46, cu strat de protecție bej la mijloc și negru spre praguri', 957: 'Forma din V46, cu strat de protecție bej', 958: 'Traversă presată în formă de pălărie, pe podea',
    959: 'Dopuri de cauciuc în podeaua de deasupra punții', 960: 'Tablă presată cu nervuri, dopuri, treaptă spre prag, benzi găurite și perete spre punte',
    961: 'Tablă presată cu nervuri, locașul tobei, dopuri, treaptă spre prag, benzi găurite și perete spre punte', 1191: 'Tunelul din V46, scurtat la peretele de sub banchetă și ridicat peste locașul tobei',
    771: 'Forma din V47, ridicată unde trecea prin podea', 772: 'Forma din V47, ridicată peste locașul tobei', 773: 'Forma din V47, ridicată peste podea și peste locașul tobei', 777: 'Forma din V47, ridicată peste locașul tobei',
    1013: 'Mutată odată cu locașul', 1014: 'Mutată odată cu locașul', 1015: 'Mutat odată cu locașul',
    507: 'Mutat 16 mm, lângă locașul roții', 508: 'Mutat odată cu cricul', 509: 'Mutată odată cu cricul',
    457: 'Conductă de oțel pe stânga podelei, prinsă în cleme, apoi peste punte până la rezervor', 458: 'Conductă de retur, paralelă cu turul', 459: 'Furtun de la conductă la sita rezervorului', 460: 'Furtun de la rezervor la retur',
    461: 'Coliere cu șurub', 462: 'Coliere cu șurub', 463: 'Blocuri de cauciuc cu câte trei locașuri și benzi între ele', 464: 'Plăcuțe metalice sub blocuri', 465: 'Câte un șurub în mijlocul blocului',
    475: 'Conducta din față păstrată până sub podea, apoi alături de cele de combustibil', 476: 'Distribuitor în T pe podeaua de deasupra punții', 477: 'Câte o conductă de la distribuitor la fiecare furtun', 478: 'Furtune cu capete, până la etrierele din spatele punții',
    663: 'Cablu cu capăt la pârghie, prin tunel', 665: 'Pârghie de egalizare din plăci, cu șurub de reglaj, cârlig și arc', 666: 'Cablu cu teacă, mufe și treceri de cauciuc, în arc prin fața semiaxei', 667: 'Cablu cu teacă, mufe și treceri de cauciuc, în arc prin fața semiaxei',
    988: 'Două cochilii pe o bordură verticală cu urechi, șapte nervuri pe fața din față; gâtul din V8', 991: 'Plăci pe caroserie în spatele colțurilor bordurii', 992: 'Șaibe mari galvanizate galben, cu piulițe',
    995: 'Traductor tubular cu cap alb, colivie portocalie, trei pini și sită jos', 996: 'Capac oval de cauciuc', 997: 'Sită cu ferestre și dop hexagonal', 999: 'Furtun pe lateralul rezervorului', 1000: 'Colier cu șurub',
    1001: 'Supapă din două trepte, cu ștuț', 1002: 'Burduf în formă de pâlnie',
    8: 'Volantă cu suprafață de frecare, prag pentru mecanism, opt șuruburi și coroană cu 134 de dinți', 9: 'Garnituri cu nituri, șase arcuri de torsiune și butuc canelat',
    10: 'Capac presat cu tălpi, nituri și ferestre, arc-membrană cu 18 lamele și placă de presiune',
    613: 'Electromotor Bosch: bot turnat cu fereastră, flanșă cu două urechi, corp și capac cu nervuri', 614: 'Pinion cu zece dinți, pe ax', 615: 'Solenoid deasupra motorului, cu capac negru',
    616: 'Borna de alimentare cu piuliță', 617: 'Borna de comandă cu fișă', 515: 'Clopotul din V46, cu locașul electromotorului și urechile lui pe stânga', 516: 'Două șuruburi trec prin urechile electromotorului',
    828: 'Tabla dintre bloc și clopot, pe conturul flanșei, cu trecere pentru arborele cotit, baie și electromotor',
    287: 'Firele merg la noile borne și ocolesc electromotorul',
}


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    materials48.add(atlas)
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return {i: TEXT[i] for i in TEXT}
