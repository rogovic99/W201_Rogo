"""Piesele V59. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V58; 1098 și 1167 ies prin scoase.py."""
from copy import deepcopy

from apply import apply

EST = '; cotele sunt estimate din fotografii'
LINER = 'O singură căptușeală, de la spoiler la prag, cu nervuri, urechi, buzunar și limbă; include fosta poziție 1098'+EST
FIX = 'Garnitură pe marginea din afară, șase piulițe de plastic, șurub și piuliță-clemă'+EST
CUP = 'Cupă presată cu două aripi sudate pe lonjeron și bridă pentru furtun și cabluri; include fosta poziție 1167'+EST

TEXT = {558: LINER, 563: LINER, 559: FIX, 564: FIX, 67: CUP, 72: CUP}


def update(atlas):
    before = {i: deepcopy(atlas.parts(i)) for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n}
    apply(atlas)
    changed = {i for i, p in before.items() if atlas.parts(i) != p}
    assert changed == set(TEXT), changed ^ set(TEXT)
    return TEXT
