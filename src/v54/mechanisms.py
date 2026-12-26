"""Panoul fără recirculare. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V52; 499 iese prin scoase.py."""
from copy import deepcopy

from apply import apply

TEXT = {
    441: 'O singură placă neagră până la ambele capete, cu min, I, II, III și max; fără loc pentru recirculare',
    500: 'Fără mufa comutatorului de recirculare, pe care mașina nu îl are',
}


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return dict(TEXT)
