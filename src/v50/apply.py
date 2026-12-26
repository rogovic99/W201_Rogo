"""Pune modulele peste model, cu motorul din V49."""
from base import module

MODULES = ('aripi', 'usi', 'lateral')
_apply = module('apply', 'v49', 'apply_v49')


def apply(atlas, names=MODULES):
    return _apply.apply(atlas, names)
