"""Punctul 55 din docs/GRESELI.md: tunelul din față (1191) coboară la înălțimea reală, împreună cu cardanul și cu tot ce stă pe el.

Înălțimea vine din fotografiile 3266 și 3267 ale unui 190 E din 1987 fără interior (The MB Market). Camerele au fost reconstituite după traversa
din fața banchetei (V57), un bolț de pe podea și lungimea bateriei H6, iar cele două muchii ale spinării au fost tăiate cu planele z = ±60 mm:
circa 390 mm între X 0 și 200, 410 mm la X −200 și 415–420 mm la schimbător, cu o eroare estimată de ±15 mm. Spinarea are o platformă de circa 120 mm lățime.

Toate piesele de pe tunel trec prin aceeași deformare continuă, deci nu se pot întrepătrunde între ele. Consola și partea vizibilă a
frânei de mână rămân la înălțimea din V46, unde au fost suprapuse peste fotografii de interior; se lungesc numai picioarele ascunse sub consolă.
"""
import numpy as np
from base import module

croi = module('croi', 'v57')
ease, warp = croi.ease, croi.warp

XS = np.array([-500, -450, -400, -350, -300, -250, -200, -150, -100, 0, 100, 150, 200, 250, 300, 350, 400, 445], float)
OLD = np.array([469, 464, 456, 450, 445, 442, 438.5, 438.5, 438.5, 439.5, 439, 439.5, 444.5, 439, 428, 415, 404.5, 393.5], float)
NEW = np.array([469, 453, 439, 429, 421, 416, 412.5, 410, 407, 402, 398, 396.5, 395.5, 395, 394.5, 394, 393.5, 393.5], float)
ZS = np.array([0, 20, 40, 60, 70, 80, 90], float)
RISE = np.array([0, 2, 5, 12, 14, 7, 0], float)              # platforma: umerii rotunzi urcă aproape până la mijloc
FLOOR, TOP = 290., 482.                                      # sub FLOOR nu se schimbă nimic; peste TOP începe ce se vede din consolă
DROP, FLANGE, JOINT, AXLE = 25.7, -653., 447., 956.          # coborârea la crucea cardanică, discul elastic, crucea, flanșa diferențialului

old = lambda x: np.interp(x, XS, OLD)
fall = lambda x: np.interp(x, XS, OLD-NEW)


def share(x, y):
    """Cât din coborâre primește un punct la înălțimea y: 0 la podea, 1 pe spinare, din nou 0 sub capacul consolei."""
    c = old(x)+7
    return np.where(y <= c, np.clip((y-FLOOR)/(c-7-FLOOR), 0, 1), np.clip((TOP-y)/(TOP-c), 0, 1))


def tunnel(p):
    x, y, z = p.T
    s = share(x, y)
    flat = np.interp(np.abs(z), ZS, RISE)*np.clip(fall(x)/38, 0, 1)*ease(.55, .85, s)
    return np.c_[x, y-fall(x)*s+flat, z]


def shaft(p):
    """Cardanul rămâne prins de cutie și de diferențial; lagărul din mijloc și crucea de lângă el coboară."""
    x, y, z = p.T
    return np.c_[x, y-DROP*np.interp(x, [FLANGE, JOINT, AXLE], [0, 1, 0]), z]


def hanger(p):
    """Prinderea lagărului: jos merge cu lagărul, sus cu tunelul."""
    t = ease(364, 384, p[:, 1])[:, None]
    return shaft(p)*(1-t)+tunnel(p)*t


def rods(p):
    """Tijele schimbătorului: urmează suportul lui și ajung neschimbate la cutie."""
    x, y, z = p.T
    s = float(share(-414., 378.))
    return np.c_[x, y-s*np.where(x < -414, fall(-414.)*np.clip((x+830)/416, 0, 1), fall(x)), z]


def buckle(p):
    """Închizătoarea centurii: piciorul merge cu flancul tunelului, capul rămâne la locul lui."""
    x, y, z = p.T
    return np.c_[x, y-fall(x)*share(x, np.minimum(y, 345.))*(1-ease(345, 430, y)), z]


def carpet(p):
    """Mocheta din spate coboară numai până aproape de traversă, ca să nu intre în ea."""
    return p+(tunnel(p)-p)*(1-ease(392, 414, p[:, 0]))[:, None]


BOX = ((-505, 285, -190), (450, 490, 190))
WHOLE = {660: ((-200, 285, 0), (160, 640, 80)), 1464: ((0, 285, -190), (800, 490, 190))}   # împărțirea se oprește în afara piesei
ON_TUNNEL = {1191: 9., 771: 9., 773: 9., 1464: 9., 486: 12., 488: 12., 660: 3., 663: 3., 664: 8., 1041: 6., 1043: 8.}


def parts():
    return {}


def patch(atlas):
    for i, size in ON_TUNNEL.items():
        warp(atlas, i, tunnel, WHOLE.get(i, BOX), size)
    warp(atlas, 772, carpet, BOX, 9.)
    for i in (20, 21, 22, 23, 24, 25, 27):
        warp(atlas, i, shaft)
    warp(atlas, 26, hanger, ((360, 355, -100), (400, 390, 100)), 5.)
    warp(atlas, 1042, rods, ((-990, 270, 30), (-330, 450, 150)), 25.)
    for i in (407, 415):
        warp(atlas, i, buckle, ((-110, 295, -150), (110, 440, 150)), 9.)
