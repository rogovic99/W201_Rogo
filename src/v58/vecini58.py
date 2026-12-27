"""Vecinii care fac loc pieselor V58: locașul lămpii 554 în capitonajul lateral 550 și conducta de vid 1221, care trece pe sub traversa bordului."""
from base import module
from croi import ease, warp
from tabla import poly

_pan = module('panouri', 'v51', 'panouri_v51')
PLAN = dict(e=(0, 0), t=(1, 0), d=(0, 1), depth=0)                # capitonajul lateral, privit din portbagaj


def parts():
    return {}


def patch(atlas):
    ring = poly([(1900.5, 706.5), (1981.5, 706.5), (1981.5, 731.5), (1900.5, 731.5)], 2)      # deschiderea carcasei, sub rama ei
    _pan.cut(atlas, 550, ring.to_polygons()[0], PLAN)

    def lower(p):
        q = p.copy()
        q[:, 1] -= 16*ease(-880, -840, p[:, 0])*(1-ease(-768, -735, p[:, 0]))
        return q
    warp(atlas, 1221, lower, ((-885, 700, 160), (-730, 790, 220)), 9)
