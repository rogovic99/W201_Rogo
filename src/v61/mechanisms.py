"""Piesele V61. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V60."""
from copy import deepcopy

from apply import apply

TEXT = {
    1473: 'Fără cele două dopuri de sub stopuri, pe care mașina proprietarului nu le are; celelalte rămân estimate după planșă',
    131: 'Marginea din spate ajunge sub spătar și pe mijloc, fără golul prin care se vedea podeaua; cât intră sub spătar este estimat',
    132: 'Vergeaua din spate coborâtă cu 15 mm, ca să rămână în burete; cota este estimată',
    929: 'Are acum flanșa pe care este lipită marginea de jos a parbrizului, cu cordonul de adeziv; fără fotografie, forma este estimată',
}


def update(atlas):
    before = {i: deepcopy(atlas.parts(i)) for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n}
    apply(atlas)
    changed = {i for i, p in before.items() if atlas.parts(i) != p}
    assert changed == set(TEXT), changed ^ set(TEXT)
    return TEXT
