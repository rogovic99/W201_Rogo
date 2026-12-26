"""Sticla farurilor dintr-o bucată. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V54."""
from copy import deepcopy

from apply import apply

TEXT = dict.fromkeys((619, 635), 'Sticlă turnată dintr-o bucată: față netedă cu inscripții, spate cu scobituri concave despărțite de creste rotunjite')


def update(atlas):
    ids = [i for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n]
    before = {i: deepcopy(atlas.parts(i)) for i in ids}
    apply(atlas)
    changed = {i for i in ids if atlas.parts(i) != before[i]}
    assert changed == set(TEXT), (changed-set(TEXT), set(TEXT)-changed)
    return dict(TEXT)
