"""Pune modulele peste model, cu motorul din V50."""
from base import module

MODULES = ('centralizare', 'maruntisuri', 'portbagaj', 'panouri', 'reparatii')
_apply = module('apply', 'v50', 'apply_v50')


def apply(atlas, names=MODULES):
    return _apply.apply(atlas, names)
