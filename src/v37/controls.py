"""Comenzile de la bord: lumini, contact, coloană, încălzire, scrumieră și martorii plafonierei. Estimări în mm glTF.

Formele urmează un 190 D 1992 cu interior albastru, un 190 E suedez și un Evolution I (docs/V37.md).
Reperul fiecărui panou: u spre dreapta șoferului (−Z), v în sus, w spre șofer.
"""
import numpy as np
from manifold3d import CrossSection
from doors import curve, poly, slab2, smooth
from marks import FONT
import roof
from roof import cut, pillow, place, union
from solid import box, circle, cylinder, hull, loft, merge, mesh, rounded

BLACK, VINYL, MATT, EDGE, STEEL, SATIN, DARK = 30, 43, 35, 217, 21, 219, 29
RED, AMBER, INK, BLUE, WHITE = 38, 39, 216, 201, 46

LABELS = {
    203: 'Planșă de bord cu locașuri decupate pentru comutatorul de lumini și contact',
    206: 'Panou negru dreptunghiular cu simboluri, locaș rotund și rotiță de reglaj al farurilor',
    207: 'Buton cu mâner plat, săgeată și martor portocaliu pentru ceață',
    209: 'Rozetă neagră în pâlnie, cu inel satinat',
    359: 'Jumătate superioară rotunjită, cu trecere pentru manetă',
    360: 'Jumătate inferioară rotunjită, cu trecere pentru manetă',
    438: 'Fața în culoarea consolei, cu praguri rotunjite în jurul inelelor',
    439: 'Butoane de temperatură cu mâner neted și vârf roșu',
    440: 'Selector de distribuție cu mâner neted și vârf alb',
    441: 'Cursor vertical îngust cu treptele I, II, III și max',
    442: 'Inele negre îngropate, cu segmente roșii, punct albastru și săgeți de distribuție',
    492: 'Grile laterale cu lamele orizontale, în culoarea consolei',
    495: 'Capac înclinat pe toată lățimea, cu buză de deschidere',
    496: 'Brichetă completă în spatele capacului scrumierei',
    906: 'Plafonieră neagră cu dispersor, lampă de citit, cursor și trei martori roșii',
    1218: 'Butuc pe axa rozetei, cu față metalică retrasă și fantă pentru cheie',
}
RIGHT = np.array([0, 0, -1.])


def frame(x, y, z, slope):
    """Reper pe o față înclinată: slope = dx/dy."""
    v = np.array([slope, 1, 0])/np.hypot(slope, 1)
    return np.array([x, y, z], float), RIGHT, v, np.cross(RIGHT, v)


LIGHTS = frame(-641.5, 723, 645, .156)        # mijlocul panoului de lumini
LOCK = frame(-640.6, 729, 250, .156)          # centrul rozetei contactului
HEAT = frame(-613.8, 703, 0, 0)               # fața panoului de încălzire
FAN = frame(-616, 750, 0, 0)


# Litere mici în grila lui FONT.
SMALL = {'m': '0004 03142320 23344340', 'a': '4440 4334140301103041', 'x': '0044 0440'}


# --- serigrafie ---------------------------------------------------------------------------------------
class Ink:
    """Linii și litere reunite, extrudate foarte puțin peste fața panoului."""
    def __init__(self):
        self.shapes = []

    def line(self, path, width=.5):
        for p, q in zip(path, path[1:]):
            p, q = np.array(p, float), np.array(q, float)
            d = (q-p)/max(np.linalg.norm(q-p), 1e-9)*width/2
            h = np.array([-d[1], d[0]])
            self.shapes.append([p-d-h, q+d-h, q+d+h, p-d+h])
        return self

    def area(self, points):
        p = np.array(points, float)
        area = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])
        self.shapes.append(p if area > 0 else p[::-1])
        return self

    def ring(self, u, v, r, width=.5, a=0, b=360, n=20):
        t = np.radians(np.linspace(a, b, n))
        return self.line(np.c_[u+r*np.cos(t), v+r*np.sin(t)], width)

    def arc(self, u, v, r0, r1, a, b):
        """Segment de coroană cu capete radiale."""
        t = np.radians(np.linspace(a, b, max(3, int(abs(b-a)/3)+2)))[:, None]
        d = np.c_[np.cos(t), np.sin(t)]
        return self.area(np.vstack([r0*d, r1*d[::-1]])+[u, v])

    def dot(self, u, v, r):
        return self.area(circle(r, 24)+[u, v])

    def text(self, u, v, text, h, pitch=.8):
        w = h*pitch
        for k, ch in enumerate(text):
            for stroke in SMALL.get(ch, FONT.get(ch, '')).split():
                self.line([(u+(k-(len(text)-1)/2)*w+(int(a)-2)*w*.16, v+(int(b)-3)*h/6) for a, b in zip(stroke[::2], stroke[1::2])], h*.13)
        return self

    def solid(self, w, thick=.12):
        shape = CrossSection([np.asarray(s).tolist() for s in self.shapes]).simplify(.004)
        return shape.extrude(thick).translate([0, 0, w])


def headlamp(ink, u, v, s=1., rays=4, slant=0):
    """Farul din simboluri: D și raze spre stânga."""
    ink.line([(u, v-1.9*s), (u, v+1.9*s)], .45)
    ink.ring(u, v, 1.9*s, .45, -90, 90, 12)
    for y in np.linspace(-1.6, 1.6, rays)*s:
        ink.line([(u-.9*s, y+v), (u-3.2*s, y+v-slant)], .4)


def fog(ink, u, v, back):
    """Proiector de ceață: D și raze tăiate de o linie."""
    side = 1 if back else -1
    ink.line([(u, v-1.4), (u, v+1.4)], .4)
    ink.ring(u, v, 1.4, .4, *((90, 270) if back else (-90, 90)), 10)
    for y in (-1, 0, 1):
        ink.line([(u+side*.7, v+y), (u+side*2.8, v+y)], .35)
    ink.line([(u+side*1.8, v-1.7), (u+side*1.5, v-.5), (u+side*2.1, v+.5), (u+side*1.8, v+1.7)], .35)


# --- lumini și contact ----------------------------------------------------------------------------------
KNOB = (-20., -3.)                    # centrul butonului rotativ pe panou


def light_switch():
    plate = poly([(-52, -31), (52, -31), (52, 31), (-52, 31)], 6)
    face = slab2(plate, -9, 1.6, 1.1)
    at = lambda s: s.translate([KNOB[0], KNOB[1], 0])
    face -= at(cylinder([0, 0, -7], [0, 0, 9], 24.4, n=72))
    face -= at(cylinder([0, 0, .5], [0, 0, 2.6], 24.4, 26, n=72))
    # Fereastra rotiței pentru înălțimea farurilor.
    slot = poly([(20, -12), (35, -12), (35, 12), (20, 12)], 2)
    face += slab2(slot.offset(1.4), 0, 2.2, .5)
    face -= slab2(slot, -7, 9)
    wheel = cylinder([22.5, 0, -8], [32.5, 0, -8], 11.4, n=60)
    wheel -= union(box([22, y-.45, z-.45], [33, y+.45, z+.45]) for t in np.linspace(0, 2*np.pi, 30, endpoint=False)
                   for y, z in [(11.4*np.sin(t), -8+11.4*np.cos(t))])
    ink = Ink()
    k = np.array(KNOB)
    ring = lambda deg, r: k+r*np.array([np.sin(np.radians(deg)), np.cos(np.radians(deg))])
    # 0, lumini de poziție, faza scurtă, parcare stânga și dreapta.
    ink.ring(*ring(0, 28.3), 1.9, .55)
    u, v = ring(24, 30.6)
    for s in (1, -1):
        ink.ring(u+s*1.6, v, 1.1, .4, *((-90, 90) if s < 0 else (90, 270)), 9)
        ink.line([(u+s*1.6, v-1.1), (u+s*1.6, v+1.1)], .4)
        for y in (-1.4, 0, 1.4):
            ink.line([(u+s*2.5, v+y*.7), (u+s*4, v+y*1.15)], .35)
    headlamp(ink, *(ring(49, 32)+[1, 0]), .95)
    for u, v, side in ((-41.5, 18.6, -1), (-31, 25, 1)):
        ink.line([(u-side*2.6, v), (u+side*1.2, v)], .5).area([(u+side*1, v-1.3), (u+side*3.4, v), (u+side*1, v+1.3)])
    ink.text(-39, 23, 'P', 4.4)
    for y in (-1.2, 0, 1.2):
        ink.line([(-36.4, 23+y*.6), (-34.6, 23+y*1.3)], .35)
    # Tragerea butonului: ceață față, apoi ceață spate.
    for v, n, back in ((-17, 1, False), (-23.5, 2, True)):
        for j in range(n):
            ink.line([(8+j*1.5, v-2.4), (8+j*1.5, v+2.4)], .5)
        ink.area([(7.8+n*1.5, v-2), (10.8+n*1.5, v), (7.8+n*1.5, v+2)])
        fog(ink, 16.6 if back else 18.2, v, back)
    # Simbolul lămpii din colț, pe fond deschis.
    lamp = Ink().area([(-49, -28), (-39.6, -28), (-39.6, -20.8), (-49, -20.8)])
    dark = Ink().ring(-44.3, -24.2, 1.5, .45)
    for t in np.radians(np.arange(0, 360, 45)):
        dark.line([(-44.3+2.3*np.cos(t), -24.2+2.3*np.sin(t)), (-44.3+3.1*np.cos(t), -24.2+3.1*np.sin(t))], .4)
    # Scara 0–3 a rotiței.
    headlamp(ink, 28, 19.5, .8, 4, .8)
    for j, y in enumerate((8, 2.7, -2.7, -8)):
        ink.text(39.8, y, str(j), 3)
    put = lambda s: place(s, *LIGHTS)
    return {BLACK: [put(face)], 215: [put(wheel)], INK: [put(ink.solid(1.52)), put(lamp.solid(1.5))], DARK: [put(dark.solid(1.58))]}


def light_knob():
    u, v = KNOB
    disc = cylinder([u, v, -7], [u, v, -.6], 23.6, 23.2, 72)
    grip = pillow(poly([(-7, -23), (7, -23), (7, 23), (-7, 23)], 2.6), 15, 1.8).translate([u, v, 5])
    # Aripa care urcă spre mâner pe stânga.
    wing = hull([(u-6, v-15, w) for w in (-1, 9)]+[(u-6, v+10, w) for w in (-1, 9)]+[(u-15, v-8, -1), (u-15, v+4, -1)])
    arrow = Ink().area([(u-3.1, v+4), (u+3.1, v+4), (u, v+18)])
    mark = Ink()
    fog(mark, u, v-12.5, True)
    lamp = cylinder([u, v-2.4, 11], [u, v-2.4, 12.9], 3.6, 3.3, 28)
    put = lambda s: place(s, *LIGHTS)
    return {BLACK: [put(disc+grip+wing)], INK: [put(arrow.solid(12.42)), put(mark.solid(12.42))], AMBER: [put(lamp)]}


def turned(profile, n=72):
    """Corp de rotație din (r, w)."""
    return loft([np.c_[circle(r, n), np.full(n, w)] for r, w in profile], closed=True)


def rosette():
    """Pâlnie neagră cu inel lucios, după 190 E Bilweb: inelul are aproximativ 47 mm la pasul de 75 mm al butoanelor."""
    bowl = turned([(30, -5), (30, 1.2), (29, 3.2), (27.2, 4), (25.4, 3.6), (23.4, 1), (23.4, -5)])
    bowl += turned([(21.8, -5), (21.8, 0), (20.6, .2), (15.4, -5), (15, -9), (13.9, -9), (13.9, -12), (21.8, -12)])
    trim = turned([(23.5, -5), (23.5, 2), (23, 2.7), (22.3, 2.6), (21.7, 1.6), (21.7, -5)])
    return {BLACK: [place(bowl, *LOCK)], SATIN: [place(trim, *LOCK)]}


def lock_barrel():
    o, u, v, n = LOCK
    tube = cylinder(o-n*26, o-n*7.4, 13.3, n=56)
    front = turned([(13.2, -8), (13.2, -5.6), (12.4, -4.8), (.01, -4.6), (.01, -8)], 56)-box([-1.3, -7, -6], [1.3, 7, 0])
    slot = box([-1.3, -7, -6.6], [1.3, 7, -5.9])
    return {BLACK: [tube], SATIN: [place(front, *LOCK)], DARK: [place(slot, *LOCK)]}


# --- carcasa coloanei -------------------------------------------------------------------------------------
def shroud(upper):
    """Tambur rotunjit în jurul axei coloanei, despicat sub axă. Raza de sus lasă loc blocului de instrumente."""
    o = np.array([-694.85, 739.85, 370])
    d = np.array([275.9, 183.3, 0])/np.hypot(275.9, 183.3)
    up = np.array([-d[1], d[0], 0])
    side = np.array([0, 0, 1.])
    split = np.radians(-4.6)
    gap = .006
    low, high = lambda s: curve(s, [22, 60, 108, 128, 138], [56.6, 55.6, 54, 52.4, 49]), lambda s: curve(s, [22, 89, 110, 130, 138], [47, 47, 47, 45, 42.5])
    turn = np.linspace(split+gap, np.pi-split-gap, 61) if upper else np.linspace(np.pi-split+gap, 2*np.pi+split-gap, 61)
    outer = np.r_[89. if upper else 22., np.arange(92 if upper else 30, 132, 8.), 132, 135, 137, 138]
    rings = []
    for t in turn:
        w = smooth(np.array((np.sin(t)+.35)/.9))
        r = (1-w)*np.array([low(s) for s in outer])+w*np.array([high(s) for s in outer])
        tip = np.array([(138.4, r[-1]-1.6), (138, r[-1]-3), (136.6, r[-1]-3.2)])
        loop = np.vstack([np.c_[outer, r], tip, np.c_[outer[-4::-1], r[-4::-1]-2.4]])
        rings.append(o+loop[:, :1]*d+loop[:, 1:]*(np.sin(t)*up+np.cos(t)*side))
    s = loft(rings)
    # Trecerea manetei combinate, tăiată în ambele jumătăți.
    return s-cylinder([-595, 801, 396], [-595, 801, 440], 16.5, n=40)


# --- încălzire --------------------------------------------------------------------------------------------
def heater():
    out = {438: {}, 439: {}, 440: {}, 441: {}, 442: {}}
    add = lambda i, m, *s: out[i].setdefault(m, []).extend(s)
    put = lambda s: place(s, *HEAT)
    # Suprafața dintre butoane continuă consola, cu un prag rotunjit în jurul fiecărui inel.
    plate = poly([(-124, -40), (124, -40), (124, 37), (-124, 37)], 2)
    face = slab2(plate, -6, 0, 1.8)
    for u in (-75, 0, 75):
        face -= cylinder([u, 0, -9], [u, 0, 9], 31.4, n=96)
        face -= union(cylinder([u, 0, -d], [u, 0, .2], 31.4, 31.4+w, 96) for d, w in ((2.2, 1), (1.2, 1.9), (.5, 2.8)))
    add(438, VINYL, put(face))
    red, ink, dots = Ink(), Ink(), Ink()
    for u in (-75, 0, 75):
        ring = turned([(31.3, -9), (31.3, -.9), (30.6, -.2), (30, 0), (24, 0), (23, -.5), (22.4, -1.6), (22.2, -11.5), (0.01, -11.5), (.01, -13), (31.3, -13)], 96)
        add(442, EDGE, put(ring.translate([u, 0, 0])))
        i = 439 if u else 440
        # Buton: disc bombat în locaș și mâner neted, plat, pe tot diametrul.
        disc = turned([(21.4, -11), (21.4, -2.4), (20.4, -.6), (14, .8), (.01, 1.4), (.01, -11)], 72)
        bar = pillow(poly([(-6.6, -21.2), (6.6, -21.2), (6.6, 21.2), (-6.6, 21.2)], 2.4), 16, 1.8)
        bar = bar.translate([0, 0, 6])
        tip = Ink().area([(-3.2, -6.4), (3.2, -6.4), (0, -19)]).solid(13.92)
        if not u:
            bar, tip = bar.rotate([0, 0, 90]), tip.rotate([0, 0, 90])
        add(i, BLACK, put((disc+bar).translate([u, 0, 0])))
        add(i, RED if u else INK, put(tip.translate([u, 0, 0])))
        if u:
            # Segmente pe stânga: scurte lângă punctul albastru, tot mai lungi spre cald.
            at = 261.
            for length in (1.5, 3.6, 5, 6.5, 8, 11, 16, 23, 30, 31):
                red.arc(u, 0, 25.6, 29.2, at-length, at)
                at -= length+3
            red.dot(u, 27.4, 1.6)
            dots.dot(u, -27.4, 1.7)
    house = lambda u, v, s, k=1: ink.area([(u-2.9*k, v), (u+2.9*k, v), (u, v+s*2.8*k)]).area([(u-1.6*k, v-s*2.4*k), (u+1.6*k, v-s*2.4*k), (u+1.6*k, v), (u-1.6*k, v)])
    house(0, 27, 1)
    house(0, -27, -1)
    ink.line([(-29.6, -1.5), (-24.8, -1.5), (-24.8, 1.5), (-29.6, 1.5), (-29.6, -1.5)], .8).line([(-27.2, -1.5), (-27.2, 1.5)], .8)
    for s in (1, -1):
        house(27.2, s*2.3, s, .72)
    add(442, RED, put(red.solid(-.04)))
    add(442, INK, put(ink.solid(-.04)))
    add(442, BLUE, put(dots.solid(-.04)))

    put = lambda s: place(s, *FAN)
    strip = slab2(poly([(-100.5, -9.5), (100.5, -9.5), (100.5, 9.5), (-100.5, 9.5)], 1.6), -3, 0, .3)
    slot = poly([(-72, -1.6), (38, -1.6), (38, 1.6), (-72, 1.6)], 1)
    strip -= slab2(slot, -1.6, 9)
    # Cursorul este o lamelă verticală, cu o dungă albă, aflată la capătul oprit.
    lever = pillow(poly([(-4, -7.8), (4, -7.8), (4, 7.8), (-4, 7.8)], 2.4), 14, 1.6).translate([-64, 0, 6.5])
    ink = Ink()
    for u, text in ((-36, 'I'), (-13, 'II'), (10, 'III'), (33.5, 'max')):
        ink.text(u, -5.8, text, 3.1, .8 if text == 'max' else .5)
    for t in np.arange(5)*2*np.pi/5+.3:
        ink.line([(-86+r*np.cos(t+a), r*np.sin(t+a)) for r, a in ((1.2, 0), (2.6, .2), (3.9, .5), (4.6, .95), (3.9, 1.3), (2.4, 1.2), (1.2, 0))], .45)
    ink.dot(-86, 0, .9)
    # Parbriz cu trei jeturi și trei ventilatoare, pentru treapta max.
    ink.area([(47, -1.5), (51, 0), (47, 1.5)])
    ink.line([(60.6, .9), (59, 5.8), (61.4, 6.9), (64, 7.3), (66.6, 6.9), (69, 5.8), (67.4, .9), (65.6, 1.6), (62.4, 1.6), (60.6, .9)], .5)
    for u in (62, 64, 66):
        ink.line([(u, 2.6), (u-.6, 3.6), (u+.6, 4.7), (u, 5.8)], .42)
    for u in (58, 64, 70):
        ink.ring(u, -4.6, 2.1, .45).area([(u-.9, -5.6), (u+.9, -5.6), (u, -3.4)])
    add(441, BLACK, put(strip), put(lever))
    add(441, DARK, put(slab2(slot, -1.7, -1.4)))
    add(441, INK, put(ink.solid(-.06)), put(box([-64.5, -4.6, 13.4], [-63.5, 4.6, 13.58])))
    return out


# --- scrumieră ---------------------------------------------------------------------------------------------
def ashtray():
    """Capac înclinat pe toată lățimea. Buza de jos ascunde golul pentru degete."""
    outline = [(-632, 606.4), (-617.4, 606.4), (-615.6, 604.6), (-607.4, 577), (-602.6, 570.6), (-602.2, 568.6), (-604, 567.4), (-611, 568.6),
               (-616, 573), (-624, 573), (-624, 563.4), (-632, 563.4)]
    ends = []
    center = np.array([-622., 585])
    for z, k in ((-94.6, .9), (-93.6, .97), (-92, 1), (92, 1), (93.6, .97), (94.6, .9)):
        q = center+(np.array(outline)-center)*k
        ends.append(np.c_[q, np.full(len(q), z)])
    lid = loft(ends)
    # Canalul subțire de sub muchia de sus, văzut la Evolution I.
    lid -= box([-615.2, 598.4, -90], [-600, 599.6, 90])
    back = box([-631, 563.6, -90], [-624.4, 573, 90])
    return {VINYL: [lid], EDGE: [back]}


def lighter():
    """Bricheta este ascunsă sub capac. Rămâne centrată la Y 580, Z −65."""
    c = lambda x0, x1, r, r2=None: cylinder([x0, 580, -65], [x1, 580, -65], r, r2, 40)
    sleeve = c(-684, -636, 12)-c(-680, -630, 10.6)
    ring = c(-637, -634.6, 13.6)-c(-640, -630, 10.6)
    knob = c(-672, -636, 9.8)+c(-636.5, -633.6, 9.8, 8.6)
    return {STEEL: [sleeve], SATIN: [ring], BLACK: [knob]}


def side_grilles():
    """Lamele orizontale pe laturile consolei, aplecate în jos, după fotografia laterală a Evolution I."""
    out = {VINYL: [], DARK: []}
    for s in (1, -1):
        out[DARK].append(box([-682, 566, min(s*131, s*137.9)], [-638, 604, max(s*131, s*137.9)]))
        # Capetele lamelelor intră într-un cadru teșit.
        for x in (-683.5, -636.5):
            out[VINYL].append(hull([(x+u, y, s*z) for u, z, e in ((-3.5, 136.5, 0), (3.5, 136.5, 0), (-2, 140.8, 1.5), (2, 140.8, 1.5)) for y in (564+e, 606-e)]))
        for k in range(5):
            y = 567.4+k*7.6
            shape = np.array([(136.5, y+5.6), (139.4, y+3.8), (140.6, y+1.2), (140.4, y), (136.5, y+1.6)])
            out[VINYL].append(loft([np.c_[np.full(5, x), shape[:, 1], s*(shape[:, 0]-d)] for x, d in ((-683, 0), (-637, 0))]))
    return out


# --- plafoniera ---------------------------------------------------------------------------------------------
def roof_lamp(liner):
    groups = {m: list(s) for m, s in roof.front_lamp(liner).items()}
    o, a, b, n = roof.lamp_frame(liner)
    put = lambda s: place(s, o, b, a, n)
    # Martorii: un geam lung între două mici, pe fundul benzii întunecate.
    windows = [(13, 31), (34, 109), (112, 130)]
    lens = [poly([(u-85, -36.6), (w-85, -36.6), (w-85, -27.4), (u-85, -27.4)], .8) for u, w in windows]
    groups[RED] = [put(slab2(s, -6.6, -5.9, .25)) for s in lens]
    rim = poly([(11-85, -37.4), (132-85, -37.4), (132-85, -26.6), (11-85, -26.6)], 1)
    for s in lens:
        rim -= s
    groups[BLACK].append(put(slab2(rim, -6.7, -5.3)))
    return groups


# --- bord ----------------------------------------------------------------------------------------------------
def punch(atlas, i, planes):
    """Scoate din piesă ce se află în regiunea convexă dată de plane (normală, distanță): n·p < d."""
    count = 0
    for k, p in enumerate(atlas.parts(i)):
        v, n, f, c, uv = atlas.data_of(p)
        assert c is None and uv is None
        rows = np.c_[v, n].astype(float)[f]
        touched = np.ones(len(rows), bool)
        for normal, d in planes:
            touched &= ((rows[:, :, :3]@normal).min(1) < d)
        if not touched.any():
            continue
        kept, rest = [], rows[touched]
        for normal, d in planes:
            a, rest = cut(rest, np.asarray(normal, float), d)
            kept += a
        if not rest:
            continue
        count += 1
        part = np.vstack([rows[~touched], np.array(kept).reshape(-1, 3, 6)])
        area = np.linalg.norm(np.cross(part[:, 1, :3]-part[:, 0, :3], part[:, 2, :3]-part[:, 0, :3]), axis=1)
        data, index = np.unique(part[area > 1e-4].reshape(-1, 6).round(4), axis=0, return_inverse=True)
        normals = data[:, 3:]/np.linalg.norm(data[:, 3:], axis=1)[:, None]
        atlas.parts(i)[k] = atlas.primitive(p['material'], data[:, :3], normals, index.reshape(-1, 3))
    return count


def region(frame, outline, lo, hi):
    """Planele prismei peste un contur convex, în reperul unui panou."""
    o, a, b, n = frame
    p = np.asarray(outline, float)
    planes = [(n, o@n+hi), (-n, -(o@n)-lo)]
    for q, r in zip(p, np.roll(p, -1, 0)):
        t = (r-q)/np.linalg.norm(r-q)
        m = np.array([t[1], -t[0]])
        m *= np.sign(m@(q-p.mean(0)))
        world = m[0]*a+m[1]*b
        planes.append((world, world@o+m@q))
    return planes


def update(atlas, liner):
    def put(i, groups, keep=()):
        kept = [p for p in atlas.parts(i) if p['material'] in keep]
        atlas.parts(i)[:] = kept+[atlas.primitive(m, *merge(*[mesh(s, 30) for s in items])) for m, items in groups.items()]
    assert punch(atlas, 203, region(LIGHTS, rounded(101, 59, 5, 5), -12, 6)) == 1
    assert punch(atlas, 203, region(LOCK, circle(26.5, 40), -12, 6)) == 1
    put(206, light_switch())
    put(207, light_knob(), keep=(41, STEEL))
    put(209, rosette())
    put(1218, lock_barrel())
    put(359, {VINYL: [shroud(True)]})
    put(360, {VINYL: [shroud(False)]}, keep=(STEEL,))
    for i, groups in heater().items():
        put(i, groups)
    put(492, side_grilles())
    put(495, ashtray())
    put(496, lighter())
    put(906, roof_lamp(liner))
    return LABELS
