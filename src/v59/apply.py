"""Pune modulele peste model, în ordinea dependențelor dintre ele."""
from base import module

MODULES = ('parghii', 'baie', 'raft', 'prag', 'suport_filtru', 'suport_motor', 'carenaj', 'suport_arc', 'tunel', 'toba', 'fata', 'bord', 'portbagaj', 'lampa', 'podea59', 'curea', 'came', 'capac', 'janta')
_apply = module('apply', 'v50', 'apply_v50')


def apply(atlas, names=MODULES):
    return _apply.apply(atlas, names)
