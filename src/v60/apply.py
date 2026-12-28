"""Pune modulele peste model, în ordinea dependențelor dintre ele."""
import materiale60
from base import module

MODULES = ('termostat', 'capota', 'fata60', 'usi60', 'luneta', 'parbriz', 'marunte60')
_apply = module('apply', 'v50', 'apply_v50')


def apply(atlas, names=MODULES):
    materiale60.add(atlas)
    return _apply.apply(atlas, names)
