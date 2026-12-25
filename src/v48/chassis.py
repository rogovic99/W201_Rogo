"""Partea caroseriei de care se prinde puntea: lonjeronul peste punte, cuibul arcului, locul amortizorului. EPC 61/045.

În V8 aici erau doar patru cilindri oblici, fără corespondent pe mașină. Traseul lonjeronului este estimat: trece prin prinderile
cadrului auxiliar, ale arcului și ale amortizorului, care au cote din fotografii.
"""
from kit import *

F, R, S = P['front'], P['rear'], P['spring']
TOP = (1310., 524.)


def rail():
    way = [((918, 506, 548), 78, 36), ((957, 526, 517), 84, 30), ((1020, 556, 496), 86, 48), ((1090, 592, 478), 86, 64), ((1306, 594, 436), 92, 60), ((1418, 556, 392), 86, 54), ((1470, 500, 392), 84, 50), ((1500, 452, 392), 80, 46), ((1518, 380, 392), 74, 40)]
    pts = np.array([q[0] for q in way], float)
    d = np.gradient(pts, axis=0)
    rings = []
    for (c, w, h), e in zip(way, d):
        side = unit(np.cross([0, 1, 0], e))
        o = rounded(w, h, 12, 6)
        rings.append(np.asarray(c, float)+o[:, :1]*side+o[:, 1:]*np.cross(unit(e), side))
    s = loft(rings)
    s += rbox([1366, 574, 250], [1446, 596, 420], 8, 1)
    for c, y, h in ((F, 531, 9), (R, 578, 30)):                        # tălpile de sprijin ale lagărelor
        s += turned([(y, 40), (y+3, 50), (y+h, 56)], [c[0], 0, c[2]], [0, 1, 0], 48)
    return s-cylinder([S[0], 500, S[2]], [S[0], 585, S[2]], 64, n=56)


def seat():
    """1105 și 1107: cuibul de sus al arcului, ambutisat, cu guler sudat de lonjeron."""
    s = turned([(531, 72), (531, 77), (537, 77), (541, 71), (586, 68), (592, 60), (592, 0)], [S[0], 0, S[2]], [0, 1, 0], 64)
    s -= turned([(520, 73), (535, 69), (583, 65.5), (589, 58), (589, 0)], [S[0], 0, S[2]], [0, 1, 0], 64)
    return s-cylinder([S[0], 580, S[2]], [S[0], 600, S[2]], 15, n=32)


def tower():
    """1111: întăritura de sub podea prin care trece tija amortizorului."""
    x, z = TOP
    s = turned([(621.8, 26), (621.8, 52), (626, 56), (636, 56), (637.6, 40), (637.6, 26)], [x, 0, z], [0, 1, 0], 56)-cylinder([x, 600, z], [x, 660, z], 14, n=32)
    s += turned([(596, 60), (596, 64), (625, 62), (625, 58)], [x, 0, z], [0, 1, 0], 56)-turned([(590, 57.5), (640, 55)], [x, 0, z], [0, 1, 0], 56)
    return s


KEEP = {1112: {}}


def parts():
    return {1107: {PVC: [seat()]}, 1111: both({PVC: [tower()]}), 1112: both({PVC: [rail()]})}


RIGHT = {1107: 1105}
