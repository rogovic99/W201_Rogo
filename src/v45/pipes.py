"""472, 473, 475: conductele rigide de frână ale mașinii cu ABS, ținute în mănunchi lângă filtrul de aer.

Surse: planșa 42/090 (41 și 44 de la pompă la unitatea ABS, 47 spre roata din stânga față, 50 spre dreapta față, 53 spre
racordul din spate, 68 blocul de cauciuc, 71 colierul) și cele două fotografii ale proprietarului. Pe bloc se citesc literele
„l” și „r” la racordurile din spate și „h” la cel din față sus. Colierele sunt triangulate la (-1525, 705, 440) și
(-1618, 702, 469). Racordurile de jos și coborârile de lângă turn nu se văd: sunt presupuse.
"""
from bay import *

Y0 = 700.
ROW = {'spate': 457.8, 'tur 1': 463.4, 'stânga': 469., 'dreapta': 474.6}      # așezarea în plan, între releu și turn
DROP = {'stânga': 0, 'tur 1': 5.8, 'dreapta': 11.6, 'spate': 17.4}                # pe lângă turn conductele stau una sub alta
NECK = [(-1494, 468.5), (-1478, 460), (-1455, 449.5), (-1430, 446), (-1402, 448.5)]    # axa conductei 47, păstrată din V44


TURN = {'stânga': ((0, 0), (0, 0)), 'tur 1': ((-4.3, -4), (-1.5, -5.7)), 'dreapta': ((4.6, -6.6), (1.5, -11.5)), 'spate': ((-9, -10.5), (-9, -11.5))}


def bundle(k):
    """Drumul comun, din față spre spate: un rând între releu și turn, apoi o coloană."""
    z, d = ROW[k], DROP[k]
    (z1, y1), (z2, y2) = TURN[k]
    row = [(-1638, Y0, z), (-1528, Y0, z), (-1510, Y0+y1, 469+z1), (-1494, Y0+y2, 468.5+z2)]
    return row+[(x, Y0-d, q-(1.2 if d else 0)) for x, q in NECK[1:]]


def paths(block, ports, aim):
    a, b = ports
    left, right, rear = block['roată stânga'], block['roată dreapta'], block['punte spate']
    one, two = block['tur 1'], block['tur 2']
    return {
        'stânga': [left, left+[16, 0, 0], (-1672, 712, 461), (-1660, 726, 465), (-1650, 724, 468), (-1638, 708, 469), (-1626, Y0, 469), (-1600, Y0, 469)],
        'dreapta': [right, right+[16, 0, 0], (-1676, 701, 494), (-1668, 706, 509), (-1662, 718, 509), (-1656, 724, 494), (-1650, 716, 480), (-1642, 703, 475), (-1626, Y0, 474.6)]+bundle('dreapta')[1:]
                   + [(-1378, 684, 452), (-1372, 655, 441), (-1372, 480, 430), (-1388, 458, 420), (-1480, 452, 410), (-1640, 452, 408), (-1725, 446, 412), (-1746.5, 424, 416)],
        # Conductele din față ocolesc blocul pe dinspre motor, pe sub marginea filtrului de aer.
        'spate': [rear, rear-[17, 0, 0], (-1834, 660, 464), (-1836, 580, 462), (-1832, 552, 446), (-1816, 554, 420), (-1790, 580, 412), (-1740, 601, 412), (-1690, 612, 413), (-1662, 613, 413), (-1652, 613, 438), (-1649, 628, 456), (-1649, 690, 457.8)]+bundle('spate')
                 + [(-1394, 672, 445), (-1390, 645, 438.5), (-1390, 520, 424), (-1398, 470, 404), (-1406, 426, 360), (-1402, 404, 338), (-1388, 396, 334.5), (-1359, 387, 334)],
        'tur 1': [one, one-[15, 0, 0], (-1829, 590, 460), (-1826, 572, 444), (-1814, 574, 426), (-1790, 588, 423), (-1740, 602, 423), (-1684, 612, 424), (-1668, 613, 446), (-1661, 630, 462), (-1660, 690, 463.4)]+bundle('tur 1')
                 + [(-1380, 692, 451), (-1352, 691, 460), a+aim[0]*13, a],
        'tur 2': [two, two+[16, 0, 0], (-1674, 606, 468), (-1650, 603, 446), (-1610, 602, 424), (-1374, 602, 418), (-1346, 606, 440), (-1326, 628, 466), (-1290, 660, 474), b+aim[1]*14, b],
    }


def lines(atlas, block, ports, aim):
    p = paths(block, ports, aim)
    solid = {k: pipe(v, 2.5, 13, 12, 4) for k, v in p.items()}
    ends = lambda *items: [union_nut(q, d) for q, d in items]
    put(atlas, 472, {STEEL: [solid['tur 1'], solid['tur 2']],
                     FITTING: ends((ports[0], aim[0]), (ports[1], aim[1]), (block['tur 1'], [-1, 0, 0]), (block['tur 2'], [1, 0, 0]))})
    # Blocurile de cauciuc 68 și colierele 71.
    rubber, ties = [], []
    for x in (-1525, -1618):
        zs = list(ROW.values())
        pad = rbox((x-9, Y0-6, min(zs)-5.5), (x+9, Y0+6, max(zs)+5.5), 2.5, 0)
        pad -= union([box((x-7+4*k, Y0+5.2, min(zs)-6), (x-5.4+4*k, Y0+7, max(zs)+6)) for k in range(4)])
        rubber.append(pad)
        t = x-13
        ties += [rbox((t-2.4, Y0-4.2, min(zs)-4), (t+2.4, Y0+4.2, max(zs)+4), 2, 0), box((t-3.5, Y0-1, max(zs)+3), (t+3.5, Y0+4, max(zs)+9))]
    # 47: între releu și roată rămâne traseul din V44. 50: capătul din dreapta mașinii rămâne cel vechi.
    keep = cut_start(atlas, 473, lambda c, m: ~((c[:, 0] < -1600) & (c[:, 1] > 430) & (c[:, 2] > 0)))
    put(atlas, 473, {STEEL: [solid['stânga'], solid['dreapta']], RUBBER: rubber, BLACK: ties,
                     FITTING: ends((block['roată stânga'], [1, 0, 0]), (block['roată dreapta'], [1, 0, 0]))}, keep)
    keep = cut_start(atlas, 475, lambda c, m: c[:, 0] > -1359)
    put(atlas, 475, {STEEL: [solid['spate']], FITTING: ends((block['punte spate'], [-1, 0, 0]))}, keep)
