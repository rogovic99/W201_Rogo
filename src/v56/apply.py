"""Pune modulele peste model, în ordinea dependențelor dintre ele."""
from base import module

MODULES = ('carter', 'distributie', 'ungere', 'marunte', 'exterior', 'caroserie', 'dopuri', 'interior', 'etichete', 'cutie', 'corecturi', 'filtru')
_apply = module('apply', 'v50', 'apply_v50')


def apply(atlas, names=MODULES):
    return _apply.apply(atlas, names)
