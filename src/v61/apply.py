"""Pune modulele peste model."""
from base import module

MODULES = ('dopuri61', 'banca', 'flansa')
_apply = module('apply', 'v50', 'apply_v50')


def apply(atlas, names=MODULES):
    return _apply.apply(atlas, names)
