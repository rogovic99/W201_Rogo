"""Piesele de sub mașină. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V47."""
from copy import deepcopy

import materials48
from apply import apply

SPRING = {52: 'Arc conic vopsit, așezat între brațul arcului și talerul din caroserie, după punctele de prindere din fotografii', 53: 'Tampon de cauciuc cu buză, sub talerul din caroserie',
          54: 'Amortizor cu gaz, tub și ochi de prindere jos, înclinat după punctele din fotografii', 55: 'Bolț, șaibă și piuliță în urechea brațului',
          56: 'Prinderea de sus, aliniată la noua axă a amortizorului', 1390: 'Tija, aliniată la noua axă', 1391: 'Pistonul, aliniat la noua axă', 1392: 'Ghidajul tijei, aliniat la noua axă', 1393: 'Tamponul de compresie, aliniat la noua axă'}
ARMS = {216: 'Suport de roată turnat: ramă cu nervuri, scaun de 84 mm, două urechi sus, două brațe în față, ochiul articulației și urechile etrierului; măsurat din fotografia pieselor demontate', 218: 'Articulația dintre suport și brațul arcului',
        219: 'Braț presat, lat la mijloc și îngust spre cadru, cu scaunul arcului și buzele de margine', 220: 'Bolțuri cu șaibă și piuliță în cele două capete',
        221: 'Capac de plastic cu profil bombat, cele patru găuri din fotografii și cleme', 222: 'Braț de cambrare presat, cu bucșe la capete', 223: 'Bolțurile brațului de cambrare',
        224: 'Braț de tracțiune, din cadru spre partea de sus a suportului', 225: 'Bolțurile brațului de tracțiune', 226: 'Bieletă cu cap sferic și manșon de reglaj',
        227: 'Piulițele bieletei', 228: 'Braț de împingere în formă de U, de la cadru la partea de jos a suportului', 229: 'Bolțurile brațului de împingere',
        230: 'Manșonul de plastic al brațului de împingere', 1395: 'Miezul articulației, pe axa ei nouă și la măsura ochiului'}
HUB = 'Forma din V47, adusă la fața de prindere a jantei, ET 49'
BRAKE = {601: HUB, 603: 'Etrierul stă în spatele punții, simetric față de axa roții, prins cu două șuruburi M12 de urechile suportului; forma din V47', 604: 'Plăcuțele, mutate odată cu etrierul', 605: 'Scutul, rotit odată cu etrierul și așezat pe gulerul suportului, cu gaura cablului frânei de mână'}
BEARING = 'Forma din V47, la ET 49; rulmentul de 84×45×39 umple scaunul, iar butucul are fusul de 45 mm'
INNER = {**{i: BEARING for i in (217, 233, 1364, 1365, 1366, 1378, 1379, 1380)}, **{i: HUB for i in (946, 947, 953, 954, 731, 736)},
         **{i: 'Mutat odată cu etrierul' for i in (1371, 1372, 1385, 1386)},
         **{i: 'Obada din V8; discul este întors spre exterior, cu fața de prindere la ET 49 și bombat peste etrier' for i in (730, 735)}}
SHAFT = {942: 'Forma din V12, vopsită negru', 943: 'Forma din V12, cu finisaj de oțel închis', 945: 'Forma din V12, cu rugina din fotografii, lungită până la butuc'}

TRAIN = 'Forma din V46, pe axa arborelui cotit și adusă la lungimea reală a cutiei'
CARDAN = 'Forma din V46, așezată pe flanșa de ieșire a cutiei scurtate'
WHEEL = 'Forma din V47, adusă la fața de prindere a jantei, ET 49'
CALIPER = 'Forma din V47, la ET 49 și rotită cu 18° în jurul axei roții, după urechile fuzetei'
TUNNEL = 'Mutat odată cu peretele tunelului, lărgit lângă pârghiile cutiei'
STRUT = 'Forma din V47, pe axa nouă a amortizorului'

FRONT = {
    44: 'Tub cu manșon îngroșat jos; coboară până la înălțimea butucului și se prinde lateral de fuzetă', 45: 'Două șuruburi M12 jos, din interior în fuzetă, și unul sus, de-a curmezișul, prin urechile fuzetei',
    46: STRUT, 47: STRUT, 48: STRUT, 1396: STRUT, 1397: STRUT, 1398: STRUT,
    174: 'Bieletă lungită până la levierul mutat spre roată', 175: 'Coliere cu șurub pe capetele bieletei noi', 176: 'Capătul interior, pe direcția nouă', 177: 'Capătul exterior, în ochiul levierului de direcție',
    592: WHEEL, 693: WHEEL, 694: WHEEL, 695: WHEEL, 726: WHEEL, 1054: WHEEL, 1373: WHEEL, 1374: WHEEL, 1375: WHEEL,
    593: CALIPER, 594: CALIPER, 595: CALIPER+'; șuruburile intră din interior', 596: CALIPER, 597: CALIPER, 598: CALIPER, 1376: CALIPER, 1377: CALIPER,
    599: 'Tablă ambutisată cu conturul, cele două ferestre și treptele din fotografia scutului, prinsă cu trei șuruburi M6',
    685: 'Braț presat din două table, cu fereastră ovală sub arc, două ochiuri de bucșă și locașul forjat al articulației; conturul este citit din fotografia de dedesubt',
    686: 'Bucșe de cauciuc cu miez și inel de oțel, cu gulere', 687: 'Șuruburi cu discuri excentrice în ambele capete', 688: 'Forma din V47, înclinată pe axa de pivotare', 1403: 'Forma din V47, înclinată pe axa de pivotare',
    689: 'Fuzetă forjată: placă, fus în trepte, urechile etrierului, clema articulației, urechile amortizorului, opritorul și locașul senzorului; măsurată din fotografia unei fuzete cu ABS',
    690: 'Șurub M10 cu piuliță prin clema despicată', 691: 'Levier forjat, prins cu două șuruburi pe fața interioară a fuzetei', 692: 'Două șuruburi M12',
    725: 'Obada din V8; discul este întors spre exterior, cu fața de prindere la ET 49',
    1052: 'Mutat pe fuzeta nouă, în fața amortizorului', 1053: 'Mutat odată cu senzorul', 1055: 'Cablu pe lângă amortizor, din brida lui până la senzor', 1056: 'Mutată pe tubul nou',
}
PAIRED = {**{i: i-10 for i in range(42, 51)}, **{i: i-9 for i in range(592, 600)}, **{i: i-12 for i in range(685, 696)}, 725: 720, 726: 721, **{i: i+10 for i in range(1052, 1061)}, **{i: i-14 for i in range(1373, 1378)},
          **{i: i-9 for i in (1396, 1397, 1398, 1403)}, **{i: i+4 for i in range(174, 178)}}
DRUM = {602: 'Doi saboți cu inimă și garnitură, așezați după încuietoare și rola de reglaj', 605: 'Forma din V47, la ET 49, cu găurile ovale ale arcurilor de fixare și decupajul cablului', 1367: 'Rolă cu dinți, filet și două capete cu fantă, diametral opusă încuietorii',
        1368: 'Încuietoare din două pârghii, trasă de capătul cablului 666', 1369: 'Arcul lung peste încuietoare și arcul scurt peste rola de reglaj', 1370: 'Arcuri de fixare apăsate și rotite cu 90°'}

TEXT = {
    **INNER, **SPRING, **{i+6: t for i, t in SPRING.items() if i < 60}, **{i+9: t for i, t in SPRING.items() if i > 1000},
    **ARMS, **{i+16: t for i, t in ARMS.items() if i < 1000}, 1404: ARMS[1395], **BRAKE, **{i+6: t for i, t in BRAKE.items()}, **SHAFT, **{i+7: t for i, t in SHAFT.items()},
    292: 'Două traverse unite prin brațe în X, cu urechile celor cinci brațe pe fiecare parte și găurile din fotografii', 293: 'Suportul din față al punții, cu lagăr',
    294: 'Plăcile și șuruburile din spate ale punții', 295: 'Lagăre mari de cauciuc cu taler și șurub, în față', 296: 'Lagăre de cauciuc cu taler și șurub, în spate',
    568: 'Carcasă turnată cu fețe teșite, brâu, nervuri, urechea din față în spatele flanșei și gulerele înșurubate de pe tuburi, ca în planșa variantei cu ASD', 569: 'Două dopuri cu locaș hexagonal: golire jos și umplere pe flancul stâng', 572: 'Aerisitorul stă în spate, sus, ca în planșă și în fotografia punții de diesel',
    574: 'Simeringul, mutat odată cu nasul punții', 575: 'Axul pinionului, lungit odată cu nasul punții',
    27: 'Tubul din spate, scurtat cu cei 28 mm cu care s-a lungit nasul punții', 28: 'Mutată odată cu flanșa punții', 29: 'Mutat odată cu flanșa punții', 30: 'Mutate odată cu flanșa punții', 570: 'Capac din spate cu talpă și nervură', 571: 'Șuruburile capacului, pe contur',
    573: 'Forma din V12, cu finisaj de oțel închis, la capătul nasului mai lung', 579: 'Discurile flanșelor de ieșire, cu locașul în șase lobi al șuruburilor semiaxei',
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
    663: 'Cablu cu furcă, de la urechea manetei prin tunel până la egalizator', 665: 'Pârghie din două table deasupra cardanului, cu șurub de reglaj, cârlige și arc', 666: 'Cablu cu teacă, mufe și treceri de cauciuc, prin gaura din suportul roții, prins cu șurubul M8 și cu furcă în spatele scutului', 667: 'Cablu cu teacă, mufe și treceri de cauciuc, prin gaura din suportul roții, prins cu șurubul M8 și cu furcă în spatele scutului',
    988: 'Două cochilii pe o bordură verticală cu urechi, șapte nervuri pe fața din față; gâtul din V8', 991: 'Plăci pe caroserie în spatele colțurilor bordurii', 992: 'Șaibe mari galvanizate galben, cu piulițe',
    995: 'Traductor tubular cu cap alb, colivie portocalie, trei pini și sită jos', 996: 'Capac oval de cauciuc', 997: 'Sită cu ferestre și dop hexagonal', 999: 'Furtun pe lateralul rezervorului', 1000: 'Colier cu șurub',
    1001: 'Supapă din două trepte, cu ștuț', 1002: 'Burduf în formă de pâlnie',
    8: 'Volantă cu două mase, după manualul OM602: masa dinspre motor cu coroana de 144 de dinți, masa dinspre ambreiaj pe rulment, amortizor cu șase arcuri și opt șuruburi', 9: 'Garnituri cu nituri, arcuri și butuc canelat cu 26 de caneluri; discul este bombat peste șuruburile volantei',
    10: 'Capac presat cu tălpi, nituri și ferestre, arc-membrană cu 18 lamele și placă de presiune, pe masa a doua a volantei',
    613: 'Electromotor Bosch: bot turnat cu fereastră, flanșă cu două urechi, corp și capac cu nervuri; stă pe găurile din flanșa blocului', 614: 'Pinion cu zece dinți, pe ax', 615: 'Solenoid deasupra motorului, cu capac negru',
    616: 'Borna de alimentare cu piuliță', 617: 'Borna de comandă cu fișă',
    515: 'Clopot turnat nou, pe conturul flanșei din manual: găurile și știfturile blocului, cupola electromotorului, nervurile, peretele din spate și ghidajul rulmentului; turnat împreună cu carcasa 517',
    516: 'Șase șuruburi în bloc, dintre care două lungi prin urechile electromotorului, și două M10×45 în baie', 517: 'Carcasă turnată cu nervuri, după două vederi din stânga ale cutiei 43032; lungimea totală este de 510 mm',
    828: 'Capacul din spate al blocului, cu simeringul arborelui cotit și șase șuruburi; în locul tablei din V46, care nu exista pe motor',
    793: 'Forma din V47, cu spatele refăcut: carter turnat în jurul volantei, cu găuri, nervuri și deschiderea electromotorului', 794: 'Forma din V47, cu spatele care închide carterul volantei de jos',
    1238: 'Forma din V45, cu flanșa de 93 mm pentru volantă', 526: 'Rulmentul, mutat pe degetele membranei, pe tubul de ghidare', 525: 'Furcă presată pe bolț sferic, în fereastra clopotului', 523: 'Cilindru receptor pe dreapta clopotului, cu două șuruburi',
    524: 'Conductă și furtun până la cilindrul de pe dreapta, pe deasupra clopotului', 1041: 'Carcasă turnată sub podea, cu ax de comandă, ramă și patru prezoane, după EPC 26/030', 1042: 'Trei tije pe stânga, de la pârghiile cutiei la schimbător',
    **{i: TRAIN for i in range(528, 541)}, 518: 'Dop de umplere pe flancul cutiei și dop de golire dedesubt', 519: 'Piesă turnată cu nervuri și urechile suporturilor', 520: 'Capac turnat cu aerisitor, simering și șuruburi',
    521: 'Ieșire oblică pe fața din spate', 522: 'Flanșă cu trei brațe și piuliță de siguranță', 527: 'Trei pârghii pe stânga, cu bucșe, ca în fotografiile cutiei 43032',
    80: 'Axul trece pe lângă capacul nou până la antrenarea din spate', 81: 'Piuliță olandeză și șurub la antrenarea de pe capacul din spate', 1118: 'Suportul urmează capătul din spate al cutiei', 1233: 'Suport din tablă pe urechile piesei intermediare, sub țeavă',
    670: 'Furtunul de retur trece peste clopot', 926: 'Colțul de lângă clopot este mai retras', 778: 'Colțul de lângă clopot este mai retras', 826: 'Senzorul de presiune stă la baza carcasei filtrului de ulei, nu în bloc',
    **FRONT, **{PAIRED[i]: t for i, t in FRONT.items()},
    155: 'Bară de 22 mm îndoită după fotografia de dedesubt, cu lagărele la 160 mm mai în spate decât în V47; mijlocul ocolește baia de ulei', 156: 'Bandă cu șa peste lagăr, contrabridă, placă cu urechi și trei șuruburi, sub lonjeron',
    351: 'Perete străpuns pentru bara stabilizatoare', 354: 'Perete străpuns pentru bara stabilizatoare', 157: 'Bucșe de cauciuc cu bridă, prinse pe marginea din față a brațului',
    1164: 'Traversă presată: grindă joasă la mijloc, brațe spre față și furci în jurul bucșelor din față; ajunge la lonjeroanele modelului cu urechi estimate', 1165: 'Șuruburile traversei și ale suporturilor din spate', 1166: 'Suport în formă de U în jurul bucșei din spate, prins de lonjeron',
    474: 'Furtunul ajunge la etrierul mutat', 349: 'Marginea este retezată lângă furcile traversei', 357: 'Marginea este retezată lângă suporturile din spate și lângă țeava din față',
    **DRUM, **{i+(6 if i < 1000 else 14): t for i, t in DRUM.items()}, 660: 'Forma din V46, cu urechea de care se prinde cablul din față',
    **{i: CARDAN for i in range(17, 22)}, **{i: TUNNEL for i in (453, 454, 481, 486, 488, 774, 776, 928, 1182, 1183)},
    483: 'Forma din V8, acum cu țesătura mochetei', 484: 'Forma din V8, acum cu țesătura mochetei',
    1043: 'Manetă pe axul de comandă, cu burduf interior de cauciuc', 1234: 'Bridă în U peste țeavă, cu arcuri și piulițe, pe suportul cutiei',
    287: 'Firele merg la noile borne și la senzorul de presiune, pe lângă electromotor',
}


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    materials48.add(atlas)
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return {i: TEXT[i] for i in TEXT}
