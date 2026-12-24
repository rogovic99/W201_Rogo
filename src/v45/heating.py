"""930 peretele negru din fața ventilatorului și 669 conducta de încălzire, după fotografiile proprietarului.

Planșa 68/055 arată panoul (poziția 14) cu garniturile lui, iar 83/180 conducta 50, manșonul mare 65 și furtunul scurt 35.
În fotografii ventilatorul încălzirii nu se vede din compartimentul motor: în fața lui este un perete negru, cu un manșon rotund
prin care iese conducta. Cotele sunt estimate.
"""
from bay import *

from drive import HEATER
from engine import body

FRONT, SEAT = -1189., (722., -200.)
END = body(HEATER)                                         # racordul pompei de apă
PIPE = [(-1177, *SEAT), (-1214, 708, -216), (-1262, 668, -266), (-1306, 642, -304), (-1350, 636, -323), (-1420, 632, -332), (-1512, 624, -338)]      # triangulat
HOSE = [(-1497, 625.5, -337), (-1512, 624, -338), (-1548, 616, -340), (-1590, 598, -322), (-1630, 566, -316), (-1680, 542, -304), (-1722, 540, -272), (-1770, 552, -232), (-1804, 562, -196), END+[0, -2, -30], END+[0, 1, 4]]


def wall():
    """Panoul 14 din planșa 68/055: tablă cu buză crestată sus, gaură mare în dreapta mașinii, prag jos și garnituri 17 și 20."""
    path = np.array([(FRONT, -262), (FRONT, 52), (-1080, 98), (-1080, 290)], float)
    def strip(t, y0, y1, back=0):
        out = Manifold()
        for a, b in zip(path, path[1:]):
            n = np.array([b[1]-a[1], a[0]-b[0]])/np.linalg.norm(b-a)
            n = n if n[0] > 0 else -n
            out += hull([(p[0]+n[0]*k, y, p[1]+n[1]*k) for p in (a, b) for k in (back, back+t) for y in (y0, y1)])
        return out
    panel = strip(2.5, 640, 781)+box((FRONT, 770, -250), (FRONT+2.5, 806, 52))
    roof = rbox((FRONT, 780, -188), (-1095, 806, 57), 14, 2)-box((FRONT+2.4, 770, -230), (-1080, 803.4, 70))
    panel += roof-box((FRONT-5, 700, -230), (-1080, 781, 70))
    for z in (-150, -72, 6):
        panel -= box((FRONT-4, 797, z-9), (FRONT+14, 812, z+9))                       # crestăturile buzei de sus
    panel -= box((FRONT-4, 768, -270), (FRONT+8, 812, -234))                           # locul cablajului din dreapta
    panel += hull([(FRONT-1.6, y, z) for y in (771, 777) for z in (-120, 25)]+[(FRONT+1, y, z) for y in (768, 780) for z in (-123, 28)])
    panel += strip(9, 640, 643)
    panel -= cylinder((FRONT-6, *SEAT), (FRONT+6, *SEAT), 20, n=48)
    seals = strip(6, 632, 640, 1)+box((FRONT+.5, 640, -267), (FRONT+6, 766, -262))
    bolts = Manifold()
    for y, z in ((790, -190), (790, 30), (690, -245), (660, 30)):
        bolts += cylinder((FRONT-1.2, y, z), (FRONT+.5, y, z), 8, n=28)+cylinder((FRONT-5.5, y, z), (FRONT-1, y, z), 5.2, n=6)
    big = turned([(-3, 16), (-3, 22), (0, 22), (0, 27), (3, 28), (6, 26), (9, 19), (18, 16.5), (18, 13.4), (-3, 13.4)], (FRONT, *SEAT), (-1, 0, 0), 56)
    return {PLASTIC: [panel], GALV: [bolts], RUBBER: [big, seals]}


def heater(atlas):
    """Conducta 50 cu urechea ei de prindere, furtunul 35 până la supapă și furtunul din față (planșa 83/180)."""
    keep = []
    for p in atlas.parts(669):
        if p['material'] in (RUBBER, GALV):
            v, _, f, *_ = atlas.data_of(p)
            rear = v[f].mean(1)[:, 0] > -1112
            if rear.any():
                keep.append(atlas.keep(p, rear))
    def clamp(c, d, r):
        c, d = np.asarray(c, float), np.asarray(d, float)
        return turned([(-6, r-.3), (-6, r+1), (6, r+1), (6, r-.3)], c, d, 48)+rbox(c+[-7, r-1, -10], c+[7, r+6, 6], 1.5)
    link = pipe([(-1183, *SEAT), (-1163, 718, -184), (-1148, 710, -140), (-1123, 700, -131)], 12.8, 14, 28, 3)
    clamps = [clamp((-1508, 624.4, -337.6), (-1, -.09, -.06), 16.2), clamp((-1131, 703.2, -133.9), (1, -.4, .36), 12.9)]
    screw = cylinder((-1508, 643.3, -357), (-1508, 643.3, -331), 3, n=16)+nut((-1508, 643.3, -362), (-1508, 643.3, -355), 9)
    tab = box((-1361, 640, -326), (-1339, 676, -323.5))+cylinder((-1350, 668, -330), (-1350, 668, -322), 5.5, n=6)
    return keep, {ENAMEL: [pipe(PIPE, 13, 45, 28, 4)], RUBBER: [pipe(HOSE, 15.8, 30, 28, 4), link], GALV: clamps+[tab], FITTING: [screw]}


def update(atlas):
    keep, group = heater(atlas)
    put(atlas, 669, group, keep)
    put(atlas, 930, wall(), list(atlas.parts(930)))
    return {
        669: 'Țeavă neagră cu ureche de prindere, care vine de la supapă și iese din perete printr-un manșon rotund, colier și furtun de cauciuc; furtunul din față ajunge la racordul pompei de apă',
        930: 'Izolația veche, plus peretele negru din fața ventilatorului, cu buza crestată, garniturile, șuruburile și manșonul conductei',
    }
