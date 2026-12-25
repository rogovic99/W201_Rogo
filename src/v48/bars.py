"""Bara stabilizatoare din spate, după 54210 (A 201 326 33 65 și biela A 124 326 01 16) și planșa 32/165."""
from kit import *

O = P['knuckle']
Y = 505.


def bar_():
    half = [(1064, Y+10, 0), (1064, Y+10, 196), (1068, Y, 236), (1068, Y, 424), (1078, Y, 452), (1150, Y+3, 494), (1206, Y+3, 502), (1240, Y-6, 540), (1258, 470, 575), (1262, 452, 585)]
    pts = [(x, y, -z) for x, y, z in half[:0:-1]]+[(1064, Y+10, 60), *half[1:]]
    pts = [(x, y, -z) for x, y, z in half[:0:-1]]+half[1:]
    s = pipe(curve(pts, 5, 22), 7, n=20)
    for k in (-1, 1):                                         # capătul lățit, cu gaură
        s += Manifold.batch_hull([cylinder([1258, 474, 577*k], [1264, 474, 577*k], 8, n=20), cylinder([1259, 428, 596*k], [1265, 428, 596*k], 15, n=32)])
        s -= cylinder([1240, 428, 596*k], [1290, 428, 596*k], 5.2, n=20)
    return s


def clamp():
    c = A(1068, Y, 398)
    rubber = turned([(-19, 12), (-17, 17), (17, 17), (19, 12)], c, [0, 0, 1], 36)-cylinder(c-[0, 0, 40], c+[0, 0, 40], 7.1, n=28)
    prof = joined([disc((0, 0), 19.5, 40), shape([(-19.5, 0), (19.5, 0), (19.5, 16), (-19.5, 16)])])-joined([disc((0, 0), 17, 40), shape([(-17, 0), (17, 0), (17, 17), (-17, 17)])])
    prof += shape([(-40, 13), (-17, 13), (-17, 16), (-40, 16)])+shape([(40, 13), (17, 13), (17, 16), (40, 16)])
    strap = prof.extrude(28).transform([[1, 0, 0, c[0]], [0, 1, 0, c[1]], [0, 0, 1, c[2]-14]])
    foot = rbox([c[0]-42, Y+16, c[2]-17], [c[0]+42, Y+20, c[2]+17], 1, 1)
    leg = rbox([c[0]-42, Y+18, c[2]+4], [c[0]+42, 580, c[2]+17], 2, 1)
    heads = []
    for k in (-1, 1):
        strap -= cylinder([c[0]+30*k, Y, c[2]], [c[0]+30*k, Y+40, c[2]], 4.4, n=16)
        heads.append(bolt([c[0]+30*k, Y+13, c[2]], [0, -1, 0], 13, 8, 26, 4, 9))
    return {RUBBER: [rubber], BLK: [strap, foot, leg], STEEL: heads}


def link():
    """Biela forjată, plată și ușor arcuită, cu bucșă mare jos (pe șurubul brațului arcului) și ochi cu cap sferic sus."""
    a, b = A(1273, 428, 596), A(1306, O[1], O[2])
    path = curve([a, (1272, 364, 599), (1280, 300, 607), (1303, 252, 624), b], 6, 60)
    s = sweep(path, rounded(16, 9, 2.6, 4), up=(1, 0, 0))
    s += cylinder(a-[6.5, 0, 0], a+[6.5, 0, 0], 14, n=36)+cylinder(b-[13, 0, 0], b+[13, 0, 0], 17.5, n=40)
    s -= cylinder(a-[20, 0, 0], a+[20, 0, 0], 5.2, n=20)+cylinder(b-[30, 0, 0], b+[30, 0, 0], 14.4, n=36)
    ring, rubber, sleeve = bush(b, [1, 0, 0], 14.4, 26, 7.1, 9.5, 1.5)
    return {CASTIRON: [s], BLK: [ring], RUBBER: [rubber], MACHINED: [sleeve], STEEL: [through(a-[4, 0, 0], [1, 0, 0], 12, 5, 15, 7, 10)]}


def parts():
    return {159: {BLK: [bar_()]}, 160: both(clamp()), 161: both(link())}
