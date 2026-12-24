"""Mecanismele ușilor, capotei și portbagajului. Întoarce {nod: descriere} pentru tot ce s-a schimbat."""
import bonnet
import boot
import clear
import hardware
import materials
import regulator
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
    return text
