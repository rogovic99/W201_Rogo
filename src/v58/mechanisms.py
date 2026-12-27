"""Piesele V58. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V57."""
from copy import deepcopy

from apply import apply

EST = '; cotele sunt estimate din fotografii'
PLATE = '; formă după planșă, fără fotografie; cotele sunt estimate'
WEIGHT = 'Greutăți turnate, cu clemă de oțel peste buza jantei'+PLATE
SEAT = 'Tavă presată cu marginea răsfrântă, arcuri plate în zigzag, bandă sub saltea și relief trapezoidal în față'+EST
COVER = 'Capac turnat cu clapetă, locaș de deget și margini întoarse peste stop'+EST
TOPS = 'Cinci șuruburi autofiletante cu guler'+EST
SIDE = 'Două șuruburi autofiletante cu guler'+EST

TEXT = {
    1176: 'Țeavă cu furcă, șei, consolă și placă de capăt sudate'+EST, 1177: 'Șuruburi cu șaibă; numele „stânga” vine din V8, piesa reală stă pe partea cealaltă'+EST,
    1178: 'Piulițe cu guler; numele „dreapta” vine din V8, piesa reală stă pe partea cealaltă'+EST, 1179: 'Consolă din tablă îndoită'+EST, 1180: 'Placă din tablă ambutisată'+EST,
    1221: 'Conducta coboară 16 mm pe sub traversă; restul formei din versiunile anterioare',
    1018: SEAT, 1030: SEAT,
    994: 'Flanșă filetată cu hexagon de 46 mm și codul turnat'+EST, 993: 'Inel O pe filet și garnitură plată sub flanșă'+EST, 995: 'Cap alb cu trei pini, colivie portocalie și tub, la scara flanșei'+EST,
    998: 'Inel O la racordul de sub rezervor'+PLATE, 989: 'Bandă de spumă lipită pe fața rezervorului'+PLATE, 990: 'Trei tampoane de cauciuc sub rezervor'+PLATE,
    82: 'Suport din tablă îndoită'+PLATE, 84: 'Carcasa traductorului cu racord și piuliță'+PLATE, 85: 'Cablu cu mufă și pasaj'+PLATE, 274: 'Conector cu 16 contacte'+PLATE,
    276: 'Manșon dreptunghiular cu buză dublă și guler pe cablu'+PLATE, 278: 'Ramificație cu mufa pusă pe pinii sondei din rezervor'+PLATE, 279: 'Ramificație cu mufă și papuci'+PLATE, 280: 'Șurub M4 × 28, șaibă elastică și piuliță'+PLATE,
    281: 'Coliere și cleme de cablaj'+PLATE, 282: 'Mufă și cablu la contactul frânei'+PLATE, 285: 'Tub riflat cu manșon conic prin panoul despărțitor'+PLATE,
    547: 'Priză rotundă cu capac, contacte numerotate și fire'+EST, 550: 'Decupaj pentru lampă; restul formei din versiunile anterioare',
    554: 'Carcasă, dispersor cu nervuri, bec sofit și contacte'+EST+'; locul pe peretele lateral este neconfirmat',
    22: 'Hexagon de 55 mm cu șanfren la capete și guler'+PLATE, 43: 'Șaibă de cauciuc de 18 mm, cu trei nervuri de recunoaștere'+PLATE, 212: 'Șurub, piuliță-clemă și șaibă'+PLATE, 214: 'Contrafișă din tablă îndoită, cu șurub'+PLATE,
    350: 'Profil de cauciuc cu buză'+PLATE, 419: 'Dopuri filetate cu locaș în cruce și șaibă'+PLATE, 723: WEIGHT, 728: WEIGHT, 733: WEIGHT, 738: WEIGHT,
    973: 'Tampoane ovale sus, după fotografia traversei, și bucșe jos'+EST, 1174: 'Console din tablă îndoită, cu șuruburi'+PLATE,
    1109: 'A primit panoul de închidere de jos (64/015:14), care lipsea; restul formei din versiunile anterioare'+EST,
    1120: 'Profil U de aluminiu cu nervuri lungi; are 68 mm înălțime, față de vreo 112 mm în fotografie, fiindcă claxoanele și învelișul nu lasă loc'+EST,
    1122: 'Tablă în Z cu prezoane și tălpi'+EST, 1124: 'Tablă în Z cu prezoane și tălpi'+EST, 1123: 'Șuruburi și piulițe cu guler'+EST, 1125: 'Șuruburi și piulițe cu guler'+EST,
    1127: 'Profil U de aluminiu cu nervuri lungi'+EST, 1129: 'Placă trapezoidală cu nervuri frânte'+EST, 1131: 'Placă trapezoidală cu nervuri frânte'+EST,
    1130: 'Prezoane cu garnituri, șuruburi și piulițe'+EST, 1132: 'Prezoane cu garnituri, șuruburi și piulițe'+EST,
    718: 'Saltea de spumă cu pernițe, câmpuri netede și tăietură în arc deasupra grilei'+EST, 213: 'Panouri subțiri cu fante, nervuri și șurub'+PLATE, 551: COVER, 553: COVER,
    560: TOPS, 565: TOPS, 561: SIDE, 566: SIDE,
}


def update(atlas):
    before = {i: deepcopy(atlas.parts(i)) for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n}
    apply(atlas)
    changed = {i for i, p in before.items() if atlas.parts(i) != p}
    assert changed == set(TEXT), changed ^ set(TEXT)
    return TEXT
