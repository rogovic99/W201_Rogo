"""Punctele 33–36 din docs/GRESELI.md, reparate. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V49."""
from copy import deepcopy

from apply import apply

WING = 'Fața exterioară refăcută dintr-o singură suprafață netedă, cu muchie dreaptă și buză la pasajul roții; marginile spre far, capotă și ușă au rămas pe loc'
GLASS_F = 'Geamul coboară sub linia ușii, în profilul lui metalic, cu cele două șine în care alunecă rolele macaralei'
GLASS_R = 'Geamul coboară sub linia ușii, în profilul lui metalic, cu suportul prins de cursorul macaralei'
INNER = 'Buza stă lipită de geam, pe marginea de sus a tapițeriei'
LIFT = 'Brațele coborâte cu patru dinți de sector, cu geamul închis; nimic nu mai trece peste linia ușii'
SLIDER = 'Cursorul stă sub linia ușii și ține suportul geamului'
DOOR = 'Tabla interioară urcă până la linia ușii; plăcile orizontale care tăiau golul geamului au fost decupate'
CARD = 'Marginea de sus ajunge la linia geamului, cu umăr și poliță lată de circa 28 mm; spatele se oprește la tabla ușii'
CARD_R = CARD+'; colțul de lângă broască este neted și ajunge la garnitura ușii'
KNOB = 'Mutat odată cu polița tapițeriei'
ROD = 'Tija trece printre tablă și geam până la butonul mutat'

TEXT = {
    76: WING, 77: WING, 1098: 'Rămâne la 3 mm sub tabla nouă a aripii; în față ieșea prin ea',
    697: GLASS_F, 700: GLASS_F, 703: GLASS_R, 706: GLASS_R, 698: INNER, 701: INNER, 704: INNER, 707: INNER,
    747: LIFT, 753: LIFT, 760: SLIDER, 766: SLIDER, 1200: DOOR, 1201: DOOR, 1202: DOOR, 1203: DOOR,
    875: CARD, 881: CARD, 887: CARD_R, 893: CARD_R, 879: KNOB, 885: KNOB, 890: KNOB, 896: KNOB, 250: ROD, 256: ROD, 261: ROD, 266: ROD,
    134: 'Laterale din material simplu, de la paspoal până la garnitura ușii; acoperă pasajul roții', 275: 'Mutat cu 7 mm spre spate, sub laterala banchetei',
}


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return {i: TEXT[i] for i in TEXT}
