"""Materiale noi în V60, după culorile din fotografii."""
from copy import deepcopy
from base import module

material = module('materials48', 'v48', 'materials48_v60').material
NEW = [material('Plastic verde-măsliniu (capac termostat)', (.115, .12, .04), 0, .42),
       material('Folie de protecție (ușă)', (.62, .6, .52), 0, .5),
       material('Plastic gri închis (ornament parbriz)', (.035, .036, .038), 0, .62)]
GREENCAP, FOIL, TRIM = range(283, 283+len(NEW))


def add(atlas):
    assert len(atlas.g['materials']) == GREENCAP
    atlas.g['materials'].extend(deepcopy(NEW))
