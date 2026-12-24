"""806 Ventilator, 823 Jojă, 972 Carcasa ventilatorului.

Joja, carcasa și furtunul prins de ea se văd în fotografiile proprietarului. Ventilatorul urmează piesa 25391 (602 200 04 23), de pe
un 190 D: nouă pale la unghiuri inegale, pe un inel din nailon gălbui. Cotele sunt estimate.
"""
from bay import *

TEAL = dict(name='Plastic turcoaz jojă', pbrMetallicRoughness=dict(baseColorFactor=[.30, .47, .45, 1], metallicFactor=0, roughnessFactor=.5))
Y0, Z0 = 509.6, -71.8                                      # axul ventilatorului, în reperul caroseriei (13.10-342/6)
FAN = 585.                                                 # axa veche, pe care se desenează ventilatorul; îl mută drive.py
RIM = 208.
TOP = 705.                                                 # marginea plăcii pe radiator, sub placa de aluminiu triangulată


def crest(z):
    """Muchia din spate a carcasei, triangulată: aproape dreaptă spre dreapta mașinii, cade abrupt peste pompa de apă."""
    t = np.asarray(z, float)
    return np.mean([np.interp(t+d, [-284, -232, -204, -150, -110, -88, -58, -32, -11, 7, 24, 41, 56, 71, 90], [748, 765, 771, 777, 778, 775, 770, 765, 756, 747, 735, 719, 698, 673, 640]) for d in (-6, -3, 0, 3, 6)], axis=0)


def shroud(vent):
    """Placă dreptunghiulară pe radiator, inel în jurul palelor și o punte arcuită cu nervuri, de care se prinde furtunul 1207."""
    disc = CrossSection.circle(RIM, 160).translate([Z0, Y0])
    plate = area([(-284, 366), (284, 366), (284, TOP), (-284, TOP)]).offset(-8).offset(8)-disc
    body = across(plate, -1928, -1925.4)
    edge = plate-area([(-281.4, 368.6), (281.4, 368.6), (281.4, TOP-2.6), (-281.4, TOP-2.6)])
    body += across(edge ^ area([(-290, 400), (290, 400), (290, 640), (-290, 640)]), -1928, -1914)
    body += across(CrossSection.circle(RIM+2.6, 160).translate([Z0, Y0])-disc, -1927, -1874)
    body += across(CrossSection.circle(RIM+6, 160).translate([Z0, Y0])-disc, -1878, -1874)
    z = np.linspace(-280, 84, 45)
    y = crest(z)
    inner = CrossSection.circle(RIM+.6, 160).translate([Z0, Y0])
    # Fața de sus coboară înclinat de la creastă la placa de pe radiator; furtunul de aerisire trece prin fața ei.
    slope = loft([np.array([[-1915.5, h, s], [-1928, TOP-1, s], [-1928, TOP-4, s], [-1915.5, h-3, s]]) for s, h in zip(z, y)])
    body += slope
    # Dincolo de cădere, marginea de sus continuă ca un tub lipit de radiator, până la agrafa din stânga.
    body += pipe([(-1920, 690, 60), (-1921, 699, 100), (-1921, 700, 150), (-1921, 699, 214)], 6.5, 24, 16, 6)
    for s in np.arange(-264, 70, 22):                               # nervuri mici pe muchia din spate a punții
        h = float(min(crest(s-1), crest(s+1)))
        body += box((-1900, h-1, s-1), (-1885, h+2.6, s+1))
    top = area([*zip(z, y), *zip(z[::-1], y[::-1]-2.8)])
    body += across(top, -1915.5, -1884)
    body += across(area([*zip(z, y+3), *zip(z[::-1], y[::-1]-2.8)]), -1887, -1884)
    for s in np.arange(-275, 80, 22):                              # nervurile dintre punte și inel
        h = crest(s)
        low = max(Y0+np.sqrt(max((RIM+1)**2-(s-Z0)**2, 0)), h-20)
        if h-low > 1:
            body += box((-1912, low, s-1), (-1884, float(min(crest(s-1), crest(s+1)))-1, s+1))
    for a in np.radians([214, 326, 340, 15]):  # nervuri radiale pe placă
        d, w = np.array([0, np.sin(a), np.cos(a)]), np.array([0, np.cos(a), -np.sin(a)])
        o = np.array([0, Y0, Z0])
        body += hull([o+[x, 0, 0]+d*r+w*t for x, r in ((-1926, RIM+1), (-1902, RIM+1), (-1926, RIM+38)) for t in (-1.1, 1.1)])
    clips = []
    for s in (-118,):                                                   # clema furtunului de aerisire, triangulată
        k = np.argmin(abs(vent[:, 2]-s)+100*(vent[:, 0] > -1900))
        q, h = vent[k], float(crest(s))
        clips.append(turned([(-6, 8.8), (-6, 10.6), (6, 10.6), (6, 8.8)], q, vent[k+1]-vent[k-1], 32))
        clips.append(hull([(x, y, z_) for z_ in (s-5, s+5) for x, y in ((q[0]+8, q[1]-4), (q[0]+10.4, q[1]-4), (-1908, h-2), (-1904, h-2))]))
    h = float(crest(-110))                                            # șina cu fantă și piesa pătrată care alunecă pe ea
    for x in (-1909, -1902.5):
        clips.append(box((x-1, h-3, -148), (x+1, min(h, float(crest(-70)))+3.4, -70)))
    clips.append(rbox((-1913, h+.5, -118), (-1899, h+13, -102), 1.5)-box((-1909, h+4, -126), (-1903, h+9, -96)))
    return {SATIN: [body], PLASTIC: [union(clips)]}


def fan(atlas, wax):
    """Nouă pale răsucite, inelul lor și urechile de oțel de pe cuplaj; șuruburile sunt cele vechi."""
    c = np.array([-1893., FAN, 0])
    ax = np.array([1., 0, 0])
    ring = turned([(-13, 77), (-13, 84), (-9, 86), (9, 86), (13, 84), (13, 77), (4, 75), (-4, 75), (-13, 77)][:-1]+[(-13, 77)], c, ax, 90)
    out = [ring]
    for deg in (88, 45, 12, -27, -70, -108, -150, 175, 128):
        a = np.radians(deg)
        d = np.array([0, np.sin(a), np.cos(a)])
        w = np.cross(ax, d)
        rows = []
        for r, half, pitch in ((80, 15, 44), (92, 17, 42), (110, 25, 38), (145, 27, 32), (180, 26, 27), (194, 21, 25), (200, 13, 25), (201.5, 6, 25)):
            p = np.radians(pitch)
            u = w*np.cos(p)+ax*np.sin(p)
            n = np.cross(d, u)
            t = np.linspace(0, 2*np.pi, 25)[:-1]
            lim = 12.6/np.sin(p)                                      # pala rămâne în grosimea inelului
            b = min(half, lim+3)
            rows.append(c+d*r+np.cos(t)[:, None]*u*b+(np.sin(t)*1.5+2.2*(1-np.cos(t)**2)*0)[:, None]*n)
        out.append(loft(rows))
    tabs = []
    for y, z in ((533, -30), (585, 60), (637, -30)):
        d = np.array([y-FAN, z])/60
        tabs.append(across(CrossSection.batch_hull([CrossSection.circle(8, 24).translate([z, y]), CrossSection.circle(9, 24).translate([d[1]*76, FAN+d[0]*76])]), -1893, -1891))
    bolts = [p for p in atlas.parts(806) if p['material'] == STEEL]
    return bolts, {wax: [union(out)], GALV: tabs}


def dipstick():
    """Mâner turcoaz în buclă, guler, etichetă și țeava care coboară pe lângă alternator."""
    o, d = np.array([-1826., 716, -212]), np.array([-.12, .97, -.2])
    d /= np.linalg.norm(d)
    x = np.cross([0, 0, 1.], d)
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    loop = [(0, 14), (-9, 19), (-17, 31), (-15, 38), (0, 40), (15, 38), (17, 31), (9, 19)]
    tip = d*.8-x*.6
    tip /= np.linalg.norm(tip)
    pts = np.array([o+y*a+tip*b for a, b in loop])
    t = np.arange(len(pts)*10)/10
    k = t.astype(int)
    u = (t-k)[:, None]
    P = lambda j: pts[(k+j) % len(pts)]
    curve = .5*(2*P(0)+(P(1)-P(-1))*u+(2*P(-1)-5*P(0)+4*P(1)-P(2))*u**2+(3*P(0)-P(-1)-3*P(1)+P(2))*u**3)
    tangents = np.roll(curve, -1, 0)-np.roll(curve, 1, 0)
    ringed = []
    for a, b in zip(curve, np.roll(curve, -1, 0)):
        ringed.append(cylinder(a, b+(b-a)*.05, 3.6, n=12))
    handle = union(ringed+[turned([(0, 5), (0, 11), (3, 12), (7, 12), (9, 10), (12, 6.5), (18, 5), (18, .5)], o, d, 32)])
    pipe_ = pipe([o+d*1, o-d*22, (-1812, 664, -206), (-1795, 620, -196), (-1772, 590, -182), (-1758, 560, -164)], 5, 20, 16, 5)
    cup = turned([(-12, 7), (0, 7.5), (0, 5), (-12, 5)], o, d, 24)
    tag = Manifold.batch_hull([box((-1842, 712, -141), (-1841, 733, -127)), box((-1842, 736, -137), (-1841, 739, -131))])
    tag = (tag+box((-1842, 734, -136), (-1829, 736, -132))).translate([-2, -26, -72])
    return {'teal': [handle], STEEL: [union([pipe_, cup])], WHITE: [tag]}


def update(atlas):
    import tanks
    names = [m['name'] for m in atlas.g['materials']]
    atlas.g['materials'].append(TEAL)
    wax = names.index('Plastic spălător îngălbenit')
    keep, group = fan(atlas, wax)
    put(atlas, 806, group, keep)
    put(atlas, 972, shroud(tanks.VENT_PATH), [])
    put(atlas, 823, {len(names) if m == 'teal' else m: s for m, s in dipstick().items()}, [])
    return {
        806: 'Nouă pale la unghiuri inegale, pe un inel din nailon gălbui, după piesa 602 200 04 23; șuruburile sunt cele vechi',
        823: 'Mutată în față, lângă pompa ASD, cu mâner turcoaz și etichetă',
        972: 'Placă dreptunghiulară cu inel, punte arcuită cu nervuri și cleme pentru furtunul vasului de expansiune',
    }
