"""Mecanismele ușilor, capotei și portbagajului. Întoarce {nod: descriere} pentru tot ce s-a schimbat."""
import absunit
import bonnet
import boot
import clear
import column
import behind
import console
import dash
import hardware
import footpedals
import footwell
import firewall
import materials
import post
import regulator
import routes
import steering
import trim
from shop import *


def update(atlas):
    materials.add(atlas)
    text = {}

    def both(left, right, groups, about):
        put(atlas, left, groups)
        text[left] = about
        if right is not None:
            put(atlas, right, flipped(groups))
            text[right] = about

    names = ['Carcasă turnată, sector dințat, două brațe încrucișate cu patine, arc spiral și trei suporți elastici', 'Șina de aluminiu din tabla ușii, în care alunecă patina de jos',
             'Șuruburile șinei de jos', 'Motor cu reductor melcat, pinion în sector și fișă albă', 'Cablul motorului cu manșon și fișă']
    for l, r, g, t in zip(range(753, 758), range(747, 752), regulator.front(), names):
        both(l, r, g, t)
    names = ['Șină curbă cu scripeți albaștri, cablu în două fire și mufă', 'Patina albă cu buton și brida geamului', 'Motor cu tambur de cablu în carcasă nervurată', 'Cablul motorului, izolație verde']
    for l, r, g, t in zip((765, 766, 768, 769), (759, 760, 762, 763), regulator.rear(), names):
        both(l, r, g, t)
    both(767, 761, regulator.rear_buffers(), 'Două tampoane de cauciuc la capetele șinei')

    F, R = hardware.door(True), hardware.door(False)
    H = 'Două balamale din foi ambutisate de 5 mm: foaia hexagonală pe stâlp, foaia îngustă pe ușă, trei lagăre și bolț'
    rows = [('hinges', 113, 106, 125, 119, H), ('bolts', 114, 107, 126, 120, 'Șuruburi hexagonale cu guler, câte patru de balama'),
            ('strap', 115, 108, 127, 121, 'Opritor cu jgheab ambutisat, rolă, nituri, lamă cu ochi, capac de plastic și consolă'),
            ('fix', 116, 109, 128, 122, 'Bolțul opritorului cu siguranță și șuruburile lui'),
            ('lock', 254, 248, 265, 260, 'Broască cu placă zincată nervurată, corp de plastic, tablă galbenă, gheară, pârghii și role albe'),
            ('knob', 256, 250, 266, 261, 'Tija butonului de blocare, îndoită după traseul din ușă'), ('handle', 257, 251, 267, 262, 'Tija mânerului interior cu cleme de ghidaj'),
            ('eye', 258, 252, 268, 263, 'Ochi de închidere cu limbă în U, fereastră, capace de plastic și placă de reglaj')]
    for k, fl, fr, rl, rr, t in rows:
        both(fl, fr, F[k], t)
        both(rl, rr, R[k], t)
    both(255, 249, F['cover'], 'Capac negru în formă de C în jurul gurii broaștei')

    clear.update(atlas)                                    # înaintea tablelor noi, care au trecerile lor
    trim.update(atlas, regulator.front_mounts(), regulator.rear_mounts())
    for left in (*trim.FRONT, *trim.REAR):
        text[left] = text[trim.RIGHT[left]] = 'Panoul coborât vertical sub linia mânerului, cu până la 38 mm spre habitaclu, ca macaraua să încapă în spate'
    for i in (*trim.SKINS[True], *trim.SKINS[False]):
        text[i] = 'Tabla interioară a ușii cu goluri răsfrânte, nervuri și cant; treceri pentru broască și opritor'

    both(88, 91, bonnet.hinge(), 'Balama cu patru bare: braț pe capotă, două bare argintii nervurate, bucșe și zăvor de blocare')
    both(87, 90, bonnet.console(), 'Suporții pivoților de pe pasajul roții, cu șuruburile lor')
    both(89, 92, bonnet.buffer(), 'Tampon de cauciuc cu tijă filetată și piuliță')
    both(94, None, bonnet.latch(), 'Cârlig, tijă de ghidare și manetă pe traversă; placă cu gură pătrată și cârlig de siguranță pe capotă')
    arm, hook = boot.arm()
    both(97, 100, arm, 'Braț cu gât de lebădă din țeavă, jgheab cu fante sub capac, placa arcului, bolț și urechi pe caroserie')
    both(98, 101, boot.spring(hook), 'Arc transversal cu spire strânse și cârlige lungi')
    both(99, 102, boot.buffer(), 'Dop conic de cauciuc cu locaș pătrat, pe peretele din spate al capacului')
    skin = boot.lid_surface(atlas)
    new = atlas.primitive(PAINT, *merge(*[mesh(s, 34) for s in boot.frame(skin)]))
    atlas.g['meshes'][atlas.g['nodes'][324]['mesh']]['primitives'] = [*atlas.parts(324), new]
    text[324] = 'Tabla exterioară din V45 și rama interioară: canale, nervură, două diagonale cu fante și peretele din spate'
    both(103, None, boot.seal(skin), 'Garnitură pe marginea jgheabului, coborâtă la prag în spate')
    text[988] = 'Gâtul de umplere ocolește brațul drept al capacului'
    text[512] = text[513] = 'Coborât sub rama interioară a capacului'
    text[555] = 'Trecere pentru brațele capacului'
    both(323, None, boot.ends(), 'Întărituri între jgheaburi și tabla capacului')
    both(1223, None, boot.lock(), 'Cilindru cromat, corp de plastic, tălpi nervurate cu bucșe, gheară și arcuri')
    both(1224, None, boot.striker(), 'Ochi de tablă groasă cu fante de reglaj și buclă')

    text[117] = text[110] = 'Garnitura stă pe treapta tablei interioare, pe lângă balamale, și ocolește gura broaștei'
    text[312] = text[304] = 'Garnitura urmează flanșa montantului C, mutată spre habitaclu în dreptul ochiului'
    text[310] = text[302] = 'Plăcile zincate de sub ochi, cu conturul tălpii, pe fața din față a montanților B și C'
    text[308] = text[300] = 'Partea de jos refăcută: flanșe subțiri, față plană pentru ochi, nas spre exterior pentru balamale și prag sub ochi'
    text[129] = text[123] = 'Garnitura trece pe lângă balamale, pe treapta ușii dinspre habitaclu'
    text[307] = text[299] = 'Fața pe care stă ochiul se lărgește spre habitaclu, după fotografiile cu ușa din spate deschisă'
    text[311] = text[303] = 'Garnitura urmează flanșa montantului B în dreptul broaștei'
    text[861] = text[866] = 'Marginea dinspre ușa din față urmează flanșa montantului B'
    text[403] = text[411] = 'Mutat cu 12 mm spre față, în partea adâncă a montantului'
    text[404] = text[412] = 'Chinga din montant urmează retractorul'
    text[974] = 'Decupaj pentru tija încuietorii capotei'
    text[556] = 'Decupaj pentru încuietoare, două găuri pentru tampoane și colțuri tăiate pentru garnitură'
    text[275] = 'Ocolește ochiul de închidere al portbagajului'
    text[1010] = 'Furtunul subțire ocolește balamaua dreaptă a capotei'
    text[1173] = text[1101] = text[1170] = 'Decupaj pentru încuietoarea capotei'
    direction(atlas, both, text)
    return text


def direction(atlas, both, text):
    """Direcția: caseta, legăturile, coloana, contactul și traversa; piesele prinse pe coloană o urmează."""
    parts = {**steering.gear(), **steering.mounts(), **steering.linkage(), **steering.lines(), **steering.crossmember(), **column.build(steering.A, steering.END)}
    about = {385: 'Casetă turnată cu levier forjat spre față, ax de ieșire canelat; oglindită după fotografii cu volan pe dreapta', 386: 'Șurub M10 de strângere și inel de siguranță', 387: 'Capac octogonal cu opt șuruburi M8, inel central și nervuri; arbore canelat',
             388: 'Capac de aluminiu cu patru șuruburi', 389: 'Șurub de reglaj cu piuliță', 390: 'Șurubul poziției de mijloc', 391: 'Capacul supapei cu siguranță', 392: 'Racord de presiune cu hexagon lung', 393: 'Racord de retur', 394: 'Furca de jos a cuplajului, pe canelurile casetei',
             397: 'Furtun nou până la racordul casetei', 398: 'Furtun nou până la racordul casetei', 168: 'Trei șuruburi prin lonjeron', 169: 'Tablă de protecție spre electromotor', 170: 'Bară centrală dreaptă, în spatele traversei, cu ureche pentru amortizor', 171: 'Articulații cu bolțul în sus, sub leviere',
             182: 'Amortizor cu rezervor spre dreapta și ochi la capete', 1406: 'Tija, între rezervor și tubul de praf', 183: 'Consolă pe partea dreaptă și șuruburile amortizorului', 174: 'Țeavă cu filete la capete', 175: 'Brățară cu șurub și contrapiuliță', 176: 'Articulație deasupra levierului, cu piulița jos', 177: 'Articulație sub levierul fuzetei, cu piulița sus',
             1164: 'Grindă dreaptă și cochilie arcuită spre bucșele din față, după vederea de jos', 1165: 'Șuruburi la consolele din spate', 429: 'Manta de 43 mm cu flanșă, urechi, placa comutatorului și ramura contactului', 430: 'Șuruburile coloanei', 431: 'Ax canelat de 25 mm', 432: 'Doi rulmenți, inel alb și siguranță',
             433: 'Cuplaj elastic cu furcă și șurub M8', 434: 'Țeavă gofrată de siguranță cu capăt pătrat', 435: 'Burduf în trepte și inel alb', 436: 'Disc elastic și furca de sus', 359: 'Jumătatea de sus a carcasei, butoi îngustat spre bord', 360: 'Jumătatea de jos, cu locașul manetei', 273: 'Priză rotundă cu șapte contacte',
             1212: 'Șurub cu cap înecat și locaș hexagonal', 1217: 'Corp de zamac în L cu gât de blocare și colier', 1218: 'Capac în două trepte și cilindru', 1219: 'Soclu cu șapte contacte'}
    right = {174: 178, 175: 179, 176: 180, 177: 181}
    for i, groups in parts.items():
        both(i, right.get(i), groups, about[i])
    for i, groups, t in zip((172, 173, 1405), steering.idler(), ('Levier pendular oglindit după cel al casetei', 'Suport ambutisat cu manșon, pe lonjeronul drept', 'Bucșe de cauciuc și distanțier')):
        put(atlas, i, flipped(groups))
        text[i] = t
    turn = column.follow(np.eye(3))-column.follow(np.zeros((1, 3)))
    for i in (1209, 1210, 1211, 1213, 1214, 1215, 1216):
        out = []
        for p in atlas.parts(i):
            v, n, f, c, t = atlas.data_of(p)
            out.append(atlas.primitive(p['material'], column.follow(v), n@turn, f, c, t))
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out
        text[i] = 'Mutat odată cu coloana: cu circa 105 mm mai spre șofer și cu 7° mai vertical, după desenul de fabrică'
    dash.update(atlas, both, text)
    console.update(atlas, both, text)
    behind.update(atlas, text)
    text.update(routes.update(atlas))
    roof = footwell.update(atlas, text)
    firewall.update(atlas, text, roof)
    footpedals.update(atlas, text)
    absunit.update(atlas, text)
