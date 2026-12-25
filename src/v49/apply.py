"""Pune modulele peste model, cu motorul din V48; piesele cu material None îl păstrează pe cel vechi."""
from base import module

MODULES = ('lonjeron', 'directie', 'vecini', 'flancuri', 'motor', 'compartiment', 'antiblocare', 'montant', 'ornament', 'interior')
_apply = module('apply', 'v48', 'apply_v48')


def apply(atlas, names=MODULES):
    put = _apply._put

    def keeping(a, i, groups, kept=()):
        old = a.parts(i)[0]['material'] if None in groups else None
        put(a, i, {old if m is None else m: s for m, s in groups.items()}, kept)
    _apply._put = keeping
    return _apply.apply(atlas, names)
