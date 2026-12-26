"""Punctele 40–42 din docs/GRESELI.md, reparate. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V51."""
from copy import deepcopy

from apply import apply

TEXT = {
    480: 'Buza se rotunjește spre fiecare inel, iar banda ventilatorului are o singură fereastră; locașul radioului este cu 8 mm mai jos',
    441: 'O singură placă neagră, la nivelul ramei, cu min, I, II, III și max; cursorul stă la treapta I',
    499: 'Clapetă cu coamă, martor roșu și trei săgeți în cerc, în capătul din stânga al benzii',
    439: 'Retrase cu 2,6 mm, odată cu inelele', 440: 'Retras cu 2,6 mm, odată cu inelul',
    442: 'Plastic neted; stau în pâlnia ramei, fără gol în jur',
    978: 'Coborât cu 8 mm, ca între el și butoane să rămână fața ramei',
    500: 'Mufa radioului și cea de recirculare stau în spatele aparatelor lor',
}


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return dict(TEXT)
