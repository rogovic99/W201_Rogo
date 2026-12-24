"""Înclinarea motorului cu 15° spre dreapta mașinii și legăturile lui cu caroseria.

Manualul de reparații, 18.10-005: „Because of the installation position tilted 15° to the right”. Piesele prinse rigid de motor se rotesc
în jurul axei arborelui cotit. Furtunurile și cablurile care ajung la caroserie se curbează numai la capătul dinspre motor.
Înclinarea în lungul mașinii nu este documentată în sursele găsite, deci nu este modelată.
"""
from bay import *
from engine import CRANK, PUMP, PUMP_OLD, TURN, body
from head import replace

RIGID = (0, 1, 2, 3, 4, 286, 793, 794, *range(796, 800), 801, 802, *range(803, 818), 819, 821, 822, 824, 825, 826, 827, 828, 967, 985, 986,
         *range(1238, 1354), 1411)
LAMP = (621, 622, 623, 627, 628, 629, 637, 638, 639, 643, 644, 645)
BULB = {624: 11, 625: 2, 626: 20, 640: 11, 641: 2, 642: 20}               # becurile rămân în soclurile lor
EXHAUST = np.array([0, 0, 11.])                          # flanșa galeriei noi, față de cea veche
D = np.r_[0, PUMP-PUMP_OLD]


def ease(a, b, x):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def flex(atlas, i, weight, target=body):
    """Fiecare vârf merge spre `target` cu ponderea dată: 0 la caroserie, 1 la motor."""
    def f(v):
        w = weight(v)[:, None]
        return v*(1-w)+target(v)*w
    replace(atlas, i, f)


def lower_hose(atlas):
    """976: furtunul de jos al radiatorului, de la carcasa termostatului la racordul vechi al radiatorului."""
    from drive import water_pump
    _, house, way, out = water_pump()
    a, d = body(out-way*22), TURN@way
    keep = [p for p in atlas.parts(976) if p['material'] != RUBBER]
    path = [a, a+d*22, a+d*44, a+d*66+[-14, -18, 0], (-1838, 400, -292), (-1862, 352, -305), (-1884, 340, -305), (-1909, 340, -305)]
    q = a+d*12
    clamp = turned([(-5, 20.5), (-5, 21.8), (5, 21.8), (5, 20.5)], q, d, 48)+rbox(q+[-6, 20, -4], q+[6, 28, 8], 1.5)
    return {RUBBER: [pipe(path, 21, 40, 32, 5)], GALV: [clamp]}, keep


def update(atlas):
    for i in RIGID:
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = [atlas.move(p, TURN, CRANK-TURN@CRANK) for p in atlas.parts(i)]
    group, keep = lower_hose(atlas)
    put(atlas, 976, group, keep)
    pump = lambda v: body(v+D)
    flex(atlas, 1139, lambda v: ease(690, 570, v[:, 1]), pump)
    rise = np.array([24., -10., -15])
    replace(atlas, 1139, lambda v: v+rise*ease(570, 690, v[:, 1])[:, None])
    flex(atlas, 470, lambda v: ease(380, 520, v[:, 1])*ease(-1380, -1520, v[:, 0]), pump)
    flex(atlas, 468, lambda v: ease(395, 450, v[:, 1])*ease(-1400, -1520, v[:, 0]), pump)
    flex(atlas, 290, lambda v: ease(-330, -140, v[:, 2]))
    flex(atlas, 287, lambda v: ease(690, 480, v[:, 1]))
    flex(atlas, 670, lambda v: ease(-1100, -1180, v[:, 0]))
    replace(atlas, 658, lambda v: np.c_[v[:, :2], np.where(v[:, 0] < -1600, np.maximum(v[:, 2], 164), v[:, 2])])      # suportul din față al filtrului se oprește lângă pompă
    replace(atlas, 637, lambda v: np.c_[v[:, :2], np.where(v[:, 0] > -2015, np.maximum(v[:, 2], 394), v[:, 2])])      # carcasa farului lasă loc racordului radiatorului
    # Farul vechi era prea adânc: partea din spate, sub muchia de sus, se scurtează ca să treacă tubul de admisie triangulat.
    short = lambda v: np.c_[np.where(v[:, 0] > -1990, v[:, 0]-(v[:, 0]+1990)*.34*ease(728, 700, v[:, 1]), v[:, 0]), v[:, 1:]]
    for i in LAMP:
        replace(atlas, i, short)
    for i, d in BULB.items():
        replace(atlas, i, lambda v: v-[d, 0, 0])
    replace(atlas, 1171, lambda v: np.c_[np.where((abs(v[:, 2]) > 318) & (abs(v[:, 2]) < 348), np.minimum(v[:, 0], -1988), v[:, 0]), v[:, 1:]])      # montantul stă în fața racordului 1358
    down = lambda v: body(v+EXHAUST)
    flex(atlas, 1230, lambda v: ease(330, 500, v[:, 1])*(v[:, 0] < -1100), down)
    replace(atlas, 1231, down)
    # Buza chiulasei dintre injectoare trecea prin capetele furtunurilor de retur.
    replace(atlas, 797, lambda v: np.c_[v[:, 0], np.where((v[:, 0] < -1255) & (v[:, 2] > -60) & (v[:, 2] < -12) & (v[:, 1] > 712.3) & (v[:, 1] < 727), 712.3, v[:, 1]), v[:, 2]])
    # Ventilatorul coborât odată cu pompa de apă ajungea în bară; mijlocul ei coboară pe sub carcasă.
    replace(atlas, 155, lambda v: v-np.c_[0*v[:, 0], 34*ease(255, 120, abs(v[:, 2]))*(v[:, 0] < -1840), 0*v[:, 0]])
    moved = 'Piesă prinsă de motor, înclinată cu 15° spre dreapta odată cu el, ca în manualul de reparații'
    return {155: 'Mijlocul coboară pe sub carcasa ventilatorului; cota este estimată', **{i: moved for i in RIGID},
            976: 'Furtun de la carcasa termostatului, în dreapta motorului, la racordul de jos al radiatorului; colierul radiatorului este cel vechi',
            1139: 'Tija veche, cu capătul de jos dus la pârghia pompei înclinate',
            470: 'Traseul vechi, cu capătul de sus dus la pompa înclinată', 468: 'Traseul vechi, cu capătul dus la pompa de alimentare înclinată',
            658: 'Suporturile vechi; cel din față este scurtat până lângă pompa de injecție', **{i: 'Forma veche, cu partea din spate mai scurtă; adâncimea este estimată' for i in LAMP}, **{i: 'Becul vechi, mutat odată cu reflectorul' for i in BULB},
            290: 'Cablul vechi, cu capătul dus la blocul înclinat', 287: 'Coboară din trunchi în spatele galeriei; capătul de jos urmează motorul înclinat',
            670: 'Furtunul vechi, cu capătul din față dus la motorul înclinat',
            1230: 'Țeava veche, cu flanșa dusă la galeria motorului înclinat', 1231: 'Prinderile vechi, duse la galeria motorului înclinat'}
