"""Garniturile și tampoanele capotei, planșa 88/120.

152: garnitura de deasupra farului (classicmercedesparts 49571: fluture rotunjit lat de circa 20 mm, talpă plată cu trei butoni și inscripție), desenată
turtită, cum stă cu capota închisă. 147: garnitura de pe marginea aripii interioare, vizibilă la 190 D din 1986 (The MB Market, fotografia 31); lungimile
485 și 460 mm sunt din catalog, profilul este estimat. 80: tampoanele de pe aceeași margine, doar din planșă.
"""
import numpy as np
from bay import turned
from ducting import flip
from kit import A, both, frame, unit
from litere import letters
from manifold3d import CrossSection
from noduri import ID
from profil import ring2, swept
from tabla import poly, ribbon

RUBBER, BLACK = 210, 4
TIP = np.array([(365, -2031), (400, -2024), (450, -2015), (500, -2006), (550, -1997), (600, -1986), (640, -1978), (660, -1973)], float)      # buza capotei (z, x)


def tip(z):
    return np.interp(z, TIP[:, 0], TIP[:, 1])


def above_lamp():
    line = [(tip(z), 0, z) for z in np.arange(370, 641, 15)]
    lip = CrossSection.circle(1, 48).scale([7.4, 2.6]).translate([12.4, 743.9])
    s = lip-CrossSection.circle(1, 40).scale([5.6, 1.1]).translate([12.4, 743.9])
    foot = [(10.4, 746), (12.6, 751.6), (19.5, 758.6), (29, 762.6)]
    s += ribbon(foot, 1.7, 3)
    out, knobs = swept(s, line), []
    d = unit(A(9.5, 4, 0))
    n = A(d[1], -d[0], 0)                                         # fața de jos a tălpii
    for z in (388, 505, 622):
        c = A(tip(z)+24.2, 760.6, z)
        knobs.append(turned([(-3.4, 1.8), (.5, 1.8), (.6, 4.4), (2.2, 4.4), (3, 3.2)], c+n*.6, n, 28))
    text = []
    for word, z in (('MERCEDES-BENZ', 520), ('201 880 01 97', 566)):
        u = unit(A(tip(z+40)-tip(z), 0, 40))
        text.append(letters(word, frame(A(tip(z)+22.6, 759.9, z)+n*.8, u, np.cross(n, u)), 3, .3))
    return {RUBBER: [out, *text], BLACK: knobs}


def rim(x):
    """Marginea de sus a aripii interioare 65/70, măsurată în model."""
    return np.interp(x, [-1760, -1640, -1400, -1220], [765, 781, 812, 835])


def on_rim():
    """Profil în U care prinde tabla marginii, cu tub gol deasupra. u merge spre motor, v în sus."""
    metal = ribbon([(-.1, -.9), (18, -7.4)], 1.7)
    grip = (metal.offset(2)-metal.offset(.12)) ^ poly([(-1.1, -30), (11.5, -30), (11.5, 30), (-1.1, 30)])
    return grip+ring2(6.6, 5, 5.4, 32)-ring2(6.6, 5, 3.7, 28)


def wings():
    out = []
    for side, length in ((1, 485), (-1, 460)):
        s = swept(on_rim(), [(x, rim(x), 690) for x in np.linspace(-1745, -1745+length, 30)], step=12)
        out.append(s if side == 1 else flip(s))
    return {RUBBER: out}


def buffers():
    metal = ribbon([(-.1, -.9), (18, -7.4)], 1.7).offset(.12)
    c = poly([(-1.1, -8), (13, -14), (15, -2), (13, 9), (2, 11), (-1.1, 8)], 1.4)-metal
    s = swept(c, [(x, rim(x), 690) for x in (-1244, -1218)], step=6)
    return both({RUBBER: [s]})


def parts():
    return {ID['garn_far']: both(above_lamp()), ID['garn_aripi']: wings(), ID['tampoane']: buffers()}
