"""Unitatea de încălzire 362–365 și 367–381, după 53893 (190 E 1989) și planșa 83/045.

Carcasa are gura dinspre motor octogonală, două guri de dezaburire în lateral sus, gura duzelor centrale în
spate, ieșiri laterale pentru conducte și două picioare peste tunel. Cotele sunt estimate din raportul cu
rotorul de 150 mm (cotă de catalog) și din locul liber din model.
"""
import numpy as np
from ducting import *

FRONT, SEAM, REAR = -966., -868., -828.
MOUTH = (0, 797, 836)                          # gura duzelor centrale
SOCKET = (700, 62)                             # locașurile pârghiilor de comandă, Y și Z
PORT, PORT_SIZE = (-926, 694), (36, 64)        # ieșirea laterală, X și Y; gol mai înalt decât lat, ca în 53893
LOW, HIGH = (-888, 651), (-888, 746)           # flanșele radiatorului: stânga jos, dreapta sus


def pair(make):
    s = make()
    return [s, flip(s)]


def horn(d):
    """Pâlnia de dezaburire din stânga, micșorată cu d."""
    top = [(x, 837+(4 if d else 0), z) for x in (-943+d, -874-d) for z in (110+d, 253-d)]
    step = [(x, 818, z) for x in (-943+d, -874-d) for z in (110+d, 250-d)]
    side = [(x, y, z) for x in (-943+d, -878-d) for y in (726+d*2, 790) for z in (118, 183-d)]
    return hull(top+step+side)


def leg(d):
    a = [(x, 634, z) for x in (-948+d, -874-d) for z in (82+d, 178-d)]
    b = [(x, 609-(3 if d else 0), z) for x in (-948+d, -874-d) for z in (84+d, 190-d)]
    return hull(a+b)


def flap_window(z0, z1):
    return along_x(rect(z0, z1, 658, 744, 10), -930, -900)


def front_half():
    outer = ring_hull((octagon(190, 632, 792, 44, 16), FRONT+4), (rect(-177, 177, 622, 800, 10), SEAM))
    cavity = ring_hull((octagon(187, 635, 789, 43, 15), FRONT-4), (rect(-174, 174, 625, 797, 8), SEAM-3))
    body = union([outer, *pair(lambda: horn(0)), *pair(lambda: leg(0))])
    body -= union([cavity, *pair(lambda: horn(3)), *pair(lambda: leg(3)), along_x(rect(-146, 146, 626, 796, 6), SEAM-10, SEAM+5)])
    rim = along_x(octagon(190, 632, 792, 44, 16, 7)-octagon(190, 632, 792, 44, 16, -3), FRONT, FRONT+7)
    groove = along_x(octagon(190, 632, 792, 44, 16, 4.6)-octagon(190, 632, 792, 44, 16, 1), FRONT-1, FRONT+3)
    body += rim-groove
    # Rebordul gurilor de dezaburire.
    for s in (1, -1):
        m = collar((-908.5, 829, s*181.5), (0, 1, 0), (1, 0, 0), 69, 143, 6, 8, 4, 3)
        body += m
    # Ieșirile laterale și locurile de trecere ale radiatorului.
    w, h = PORT_SIZE
    for s in (1, -1):
        m = lambda q: [[1, 0, 0, PORT[0]], [0, 1, 0, PORT[1]], [0, 0, 1, q]]
        block = CrossSection([section(w+6, h+6, 9)]).extrude(24).transform(m(170 if s > 0 else -194))
        body += block-ring_hull((rect(-174, 174, 625, 797, 8), -970), (rect(-172, 172, 625, 797, 8), -862))
        body -= CrossSection([section(w, h, 7)]).extrude(50).transform(m(150 if s > 0 else -200))
    body -= box((-903, LOW[1]-13, 150), (-873, LOW[1]+13, 200))
    body -= box((-903, HIGH[1]-13, -200), (-873, HIGH[1]+13, -150))
    # Peretele din fața radiatorului, cu două ferestre, V-ul din mijloc și axele clapetelor.
    wall = along_x(rect(-176, 176, 626, 752, 4), -913, -910)-flap_window(52, 132)-flap_window(-132, -52)
    wall += along_x(poly([(-34, 640, 3), (34, 640, 3), (13, 752, 3), (-13, 752, 3)], 3)-poly([(-26, 645, 3), (26, 645, 3), (9, 746, 3), (-9, 746, 3)], 3), -924, -910)
    wall = wall ^ ring_hull((octagon(188, 634, 790, 43, 15), FRONT), (rect(-175, 175, 624, 798, 8), SEAM))
    posts = []
    for z in (44, -44):
        posts += [cylinder((-926, 633, z), (-926, 762, z), 5.5, n=20), cylinder((-926, 752, z), (-926, 766, z), 8.5, n=20),
                  Manifold.batch_hull([cylinder((-926, 700, z), (-926, 707, z), 7, n=16), cylinder((-938, 700, z*1.5), (-938, 705, z*1.5), 4, n=16)])]
    ribs = []
    for s in (1, -1):                           # nervurile razante din colțurile de jos
        for a, b in (((58, 657), (92, 636)), ((130, 656), (172, 640)), ((140, 700), (181, 700)), ((134, 742), (172, 764))):
            ribs.append(hull([(x, y+q, s*z) for (z, y), x in ((a, -915), (b, -912), (b, -936)) for q in (-1, 1)]))
    body += union([wall, *posts, *ribs])
    # Placa zincată din mijlocul marginii de sus și rebordul îmbinării cu jumătatea din spate.
    body += along_x(rect(-180, 180, 618, 803, 10)-rect(-174, 174, 625, 797, 8), SEAM-3, SEAM)
    flaps = []
    for s in (1, -1):
        p = np.array([[-926, 662], [-926, 740]])
        flaps.append(hull([(x+dx, y, s*z) for (x, z), dx in (((-922, 50), 0), ((-917.5, 50), 0), ((-917, 134), 0), ((-913.5, 134), 0)) for y in p[:, 1]]))
    return {BOX: [body], TAN: flaps}


def rear_half():
    outer = ring_hull((rect(-154, 154, 606, 800, 10), SEAM), (rect(-140, 140, 614, 790, 12), REAR))
    cavity = ring_hull((rect(-151, 151, 609, 797, 8), SEAM-3), (rect(-137, 137, 617, 787, 10), REAR-3))
    lip = lambda d, x: along_x(rect(-125+d, 125-d, MOUTH[1]+d, MOUTH[2]-d, 17-d), x, -786 if not d else -780)
    neck = hull([(x, y, z) for x, y in ((-867, 784), (-867, 806), (-846, 836), (-834, 836), (-834, 784)) for z in (-127, 127)])
    hole = hull([(x, y, z) for x, y in ((-870, 780), (-864, 806), (-846, 833), (-837, 833), (-837, 780)) for z in (-124, 124)])
    body = union([outer, neck, lip(0, -846)])-union([cavity, hole, lip(3, -850)])
    # Buza lată a gurii, despărțitura din mijloc și lamelele.
    body += along_x(rect(-129, 129, MOUTH[1]-3, MOUTH[2]+3, 19)-rect(-122, 122, MOUTH[1]+3, MOUTH[2]-3, 14), -794, -786)
    body += box((-836, 799, -1.5), (-789, 834, 1.5))
    body += union([box((-830, 799, z-1), (-812, 834, z+1)) for z in (-84, -42, 42, 84)])
    body += along_x(rect(-158, 158, 602, 803, 11)-rect(-151, 151, 609, 797, 8), SEAM, SEAM+3)
    # Relieful peretelui din spate și locașurile pătrate pentru pârghii.
    for s in (1, -1):
        y, z = SOCKET[0], s*SOCKET[1]
        body += cylinder((REAR-2, y, z), (REAR+4, y, z), 15, 13, 32)+cylinder((REAR+3, y, z), (REAR+9, y, z), 9.5, n=28)
        body -= box((REAR-12, y-5, z-5), (REAR+12, y+5, z+5))
        body += hull([(x, y, s*q) for x, y, q in ((REAR-1, 612, 132), (REAR+2.6, 618, 130), (REAR+2.6, 640, 126), (REAR-1, 652, 124), (REAR-1, 612, 84), (REAR+2.6, 618, 88), (REAR+2.6, 632, 92), (REAR-1, 652, 96))])
        for q in (30, 104):
            body += cylinder((-852, 836, s*q), (-852, 838.4, s*q), 7, n=24)
    body += box((REAR-1, 606, -60), (REAR+3, 611, 60))
    return {BOX: [body]}


CHUTE = (-911, 562, 144)                       # gura de jos spre conducta podelei, din stânga


def feet():
    """Piciorul din stânga: cutie teșită, gură dreaptă în jos spre conducta podelei și gură laterală spre picioare."""
    def shape(d):
        main = hull([(x, y, z) for x in (-948+d, -874-d) for y, z in ((611+d, 82+d), (611+d, 190-d), (600+d, 82+d), (586+d, 108+d), (578+d, 190-d))])
        chute = hull([(x, y, z) for x in (-945+d, -877-d) for y in (562-d, 600) for z in (114+d, 174-d)])
        side = hull([(x, y, z) for x in (-938+d, -884-d) for y in (579+d, 607-d) for z in (170, 199+d)])
        return main+chute+side
    body = shape(0)-shape(2.4)
    rim = hull([(x, y, z) for x in (-951, -871) for y in (607, 611) for z in (79, 193)])-hull([(x, y, z) for x in (-945.6, -876.4) for y in (600, 613) for z in (84.4, 187.6)])
    boss = cylinder((-951, 596, 176), (-946, 596, 176), 7, n=24)-cylinder((-953, 596, 176), (-948, 596, 176), 3.4, n=16)
    vane = box((-912, 566, 117), (-910, 606, 171))
    bead = hull([(x, y, z) for x in (-946.4, -875.6) for y in (572, 574) for z in (112.6, 175.4)])-hull([(x, y, z) for x in (-944, -878) for y in (570, 576) for z in (115, 173)])
    clip = box((-880, 588, 190), (-877, 600, 203))
    return {BOX: [union([body, rim, boss, vane, bead, clip])]}


def core():
    fins = [box((-903, 642, z-.35), (-875, 770, z+.35)) for z in np.arange(-138, 138.5, 4)]
    tubes = [box((-902, y-1.6, -141), (-876, y+1.6, 141)) for y in np.linspace(650, 762, 9)]
    frame_ = [box((-904, 638, -142), (-874, 642, 142)), box((-904, 770, -142), (-874, 774, 142))]
    tanks = [soft_box((-906, 636, 140), (-872, 776, 160), 5), soft_box((-906, 636, -160), (-872, 776, -140), 5)]
    necks = [cylinder((*LOW, 158), (*LOW, 179), 11, n=32), cylinder((*HIGH, -158), (*HIGH, -179), 11, n=32)]
    pads = [flange_plate(LOW, 178, 1), flange_plate(HIGH, -178, -1)]
    return {137: fins+tubes, 132: frame_+necks+pads, GOLD: tanks,
            FOAM: [box((-907, 774.5, -150), (-871, 780, 150)), box((-907, 631, -150), (-871, 635.5, 150))]}


def soft_box(lo, hi, r):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    return beads([(x, y, z) for x in (lo[0]+r, hi[0]-r) for y in (lo[1]+r, hi[1]-r) for z in (lo[2]+r, hi[2]-r)], r)


def flange_plate(at, z, s, t=3.):
    """Flanșă în romb cu două găuri, pe normala Z."""
    x, y = at
    lobes = [cylinder((x, y, z), (x, y, z+s*t), 14, n=36), cylinder((x, y+20, z), (x, y+20, z+s*t), 5.5, n=20), cylinder((x, y-20, z), (x, y-20, z+s*t), 5.5, n=20)]
    return Manifold.batch_hull(lobes)


LEFT_PIPE = [(-888, 651, 184), (-888, 651, 208), (-932, 645, 208), (-962, 618, 208), (-999, 618, 208)]
RIGHT_PIPE = [(-888, 746, -184), (-888, 746, -209), (-961, 744, -209), (-962, 681, -220), (-999, 680, -220)]


def pipes():
    metal, seals, bolts = [], [], []
    for path, at, s in ((LEFT_PIPE, LOW, 1), (RIGHT_PIPE, HIGH, -1)):
        full = smooth_path(path, 4, 17)
        body = sweep(full, circle(9, 24))-sweep(smooth_path([np.add(path[0], (0, 0, -s*3)), *path[1:-1], np.add(path[-1], (-3, 0, 0))], 4, 17), circle(7.6, 20))
        end = np.asarray(path[-1], float)
        body += cylinder(end+[1.5, 0, 0], end+[5, 0, 0], 10, n=28)-cylinder(end+[0, 0, 0], end+[8, 0, 0], 8, n=20)
        metal.append(body)
        z = s*181.6
        metal.append(flange_plate(at, z, s, 3.4)-cylinder((*at, z-s*2), (*at, z+s*6), 7.6, n=20))
        seals.append(flange_plate(at, s*181, s, .7)-cylinder((*at, s*179), (*at, s*184), 8, n=20))
        for d in (20, -20):
            q = np.array([at[0], at[1]+d, z+s*3.4])
            bolts.append(nut(q, q+[0, 0, s*4], 8)+cylinder(q-[0, 0, s*9], q, 2.4, n=12))
    return {ALU: metal, 14: seals, STEEL: bolts}


def clamps():
    """Cleme C pe țevi, lângă plăcile zincate."""
    out = []
    for p, d in (((-950, 629.5, 208), (.74, .67, 0)), ((-925, 745, -209), (1, .03, 0))):
        p, d = np.asarray(p, float), np.asarray(d, float)/np.linalg.norm(d)
        s = np.sign(p[2])
        c = cylinder(p-d*4, p+d*4, 11, n=32)-cylinder(p-d*6, p+d*6, 9.4, n=28)
        out.append(c)
        out.append(box(*np.sort([(p[0]-4, p[1]-1.2, s*189), (p[0]+4, p[1]+1.2, s*198.5)], axis=0)))
    return {STEEL: out}


def sleeves():
    out = []
    for at, s in ((LOW, 1), (HIGH, -1)):
        a = along_z(section(36, 60, 6)+np.array(at), s*172.5, s*177.5)
        out.append(a-cylinder((*at, s*160), (*at, s*190), 11.5, n=28))
    return {14: out}


def along_z(points, z0, z1):
    a, b = sorted((z0, z1))
    return CrossSection([points]).extrude(b-a).translate([0, 0, a])


def gasket():
    a = octagon(190, 632, 792, 44, 16, 6.5)-octagon(190, 632, 792, 44, 16, -2)
    return {TAN: [along_x(a, FRONT-5.6, FRONT-.2)]}


def studs():
    """Urechile de sus, plăcile cu furcă de jos și piulițele lor."""
    steel, nuts = [], []
    for s in (1, -1):
        z = s*56
        tab = box(*np.sort([(-957.5, 796, z-17), (-955.5, 816, z+17)], axis=0))-cylinder((-960, 808, z-4), (-950, 808, z-4), 3.6, n=20)-cylinder((-960, 808, z+4), (-950, 808, z+4), 3.6, n=20)-box((-960, 804.4, z-4), (-950, 811.6, z+4))
        foot = box(*np.sort([(-957.5, 800, z-17), (-930, 802, z+17)], axis=0))
        steel += [tab, foot]
        nuts += [nut((-955.3, 808, z), (-950, 808, z), 10), cylinder((-955.5, 808, z), (-954.6, 808, z), 9, n=28), cylinder((-972, 808, z), (-947, 808, z), 2.9, n=16)]
        fork = box(*np.sort([(-950.5, 598, s*140), (-948.6, 640, s*195)], axis=0))
        fork -= box(*np.sort([(-960, 596, s*182), (-940, 612, s*192)], axis=0))
        fork -= cylinder((-960, 612, s*187), (-940, 612, s*187), 5, n=20)
        steel.append(fork)
        nuts += [cylinder((-951.6, y, s*q), (-948, y, s*q), 3.4, n=16) for y, q in ((632, 150), (606, 150), (632, 172))]
        nuts += [nut((-948.4, 612, s*187), (-943, 612, s*187), 10), cylinder((-974, 612, s*187), (-941, 612, s*187), 2.9, n=16)]
    return {18: steel, STEEL: nuts}


def foot_levers():
    """Tija de legătură dintre clapetele de picioare și pârghiile ei, în stânga."""
    rod_ = cylinder((-932, 592, -100), (-932, 598, 100), 2.2, n=12)
    ends = [cylinder((-932, 592+(3+3*s), s*84), (-932, 592+(3+3*s), s*92), 3.6, n=16) for s in (1, -1)]
    arm = Manifold.batch_hull([cylinder((-868, 664, 190), (-868, 664, 194), 7, n=20), cylinder((-868, 698, 190), (-868, 698, 194), 5, n=20)])
    arm += Manifold.batch_hull([cylinder((-868, 664, 190), (-868, 664, 194), 7, n=20), cylinder((-892, 676, 190), (-892, 676, 194), 4.5, n=20)])
    arm -= cylinder((-868, 698, 186), (-868, 698, 198), 1.8, n=14)
    axle = cylinder((-868, 664, 172), (-868, 664, 196), 4, n=20)
    return {GOLD: [rod_], BLACK: [arm, axle, *ends]}


def defrost_levers():
    """Tija din gura carcasei, cu manivele la capete, și pârghia ei exterioară, în dreapta."""
    a, b = (-948, 771, -118), (-948, 777, 104)
    rod_ = cylinder(a, b, 2, n=12)+cylinder(b, (-948, 762, 128), 2, n=12)+Manifold.sphere(2, 12).translate(b)
    clip = [box((-950.5, 773-1, 18), (-945.5, 779, 24)), box((-950.5, 771, -52), (-945.5, 777, -46))]
    crank = [Manifold.batch_hull([cylinder((-946, 762, 128), (-942, 762, 128), 7, n=20), cylinder((-946, 744, 146), (-942, 744, 146), 8, n=20)]),
             Manifold.batch_hull([cylinder((-946, 771, -118), (-942, 771, -118), 7, n=20), cylinder((-946, 756, -146), (-942, 756, -146), 8, n=20)])]
    arm = Manifold.batch_hull([cylinder((-866, 720, -183), (-866, 720, -187), 7, n=20), cylinder((-866, 698, -183), (-866, 698, -187), 4.5, n=20)])
    axle = cylinder((-866, 720, -160), (-866, 720, -189), 4, n=20)
    return {GOLD: [rod_], 18: clip, BLACK: [*crank, arm, axle]}


def covers():
    """Capacele articulației clapetei de picioare, câte unul pe fiecare parte."""
    def one():
        a = hull([(x, y, z) for x, y in ((-944, 604), (-944, 572), (-934, 566), (-934, 604)) for z in (68, 76)])
        b = box((-944, 578, 56), (-941.5, 604, 76))
        return a+b-cylinder((-932, 598, 50), (-932, 598, 100), 6, n=20)-cylinder((-932, 592, 50), (-932, 592, 100), 6, n=20)
    return {BOX: pair(one)}


def clips():
    """Clemele elastice de pe îmbinare, șuruburile gurii și cele două șuruburi din spate."""
    metal, screws = [], []
    def spring(p, n, t):
        p, n, t = (np.asarray(q, float) for q in (p, n, t))
        x = np.array([1., 0, 0])
        c = [hull([p+n*a+x*b+t*w for a, b in seg for w in (-5, 5)]) for seg in
             (((0, -6), (1, -6), (1, 6.5), (0, 6.5)), ((-6, -6), (1, -6), (1, -5), (-6, -5)), ((-6, 5.5), (1, 5.5), (1, 6.5), (-6, 6.5)))]
        return union(c)
    for z in (-138, 138):
        metal.append(spring((SEAM, 804, z), (0, 1, 0), (0, 0, 1)))
    for y in (640, 780):
        metal += [spring((SEAM, y, s*181), (0, 0, s), (0, 1, 0)) for s in (1, -1)]
    for z in (-110, -30, 30, 110):
        metal.append(spring((SEAM, 617, z), (0, -1, 0), (0, 0, 1)))
    for q in (-104, 0, 104):
        screws.append(screw((-852 if q else -826, 838.6 if q else 836.4, q), (0, 1, 0), 4.4, 2.2, 6, 1.8))
    for s in (1, -1):
        screws.append(screw((REAR+.4, 762, s*112), (1, 0, 0), 5, 2.4, 6, 1.8))
    return {18: metal, GOLD: screws}


def seals():
    out = []
    for s in (1, -1):
        out.append(collar((-908.5, 837.2, s*181.5), (0, 1, 0), (1, 0, 0), 69, 143, 7, 3.2, 5, 2))
    # Banda de burete de pe exteriorul rebordului.
    for s in (1, -1):
        out.append(collar((-908.5, 822, s*181.5), (0, 1, 0), (1, 0, 0), 77.4, 151.4, 9, 15, 4.5, 0))
    return {TAN: out}


def brackets():
    """Suporții albi ai unităților de comandă, înșurubați pe peretele din spate."""
    def one():
        z = 98
        base = box((REAR, 692, z-20), (REAR+3, 714, z+16))
        arm = hull([(REAR+x, y, z+q) for x, q in ((3, -20), (3, -17), (15, -29), (12, -31)) for y in (694, 712)])
        hook = box((REAR+3, 688, z+4), (REAR+15, 716, z+7))+box((REAR+3, 688, z+13), (REAR+15, 716, z+16))+box((REAR+3, 713, z+4), (REAR+15, 716, z+16))
        return base+arm+hook
    heads = [screw((REAR+3, 703, s*90), (1, 0, 0), 5, 2.4, 8, 2) for s in (1, -1)]
    return {WHITE: pair(one), GOLD: heads}


def update(atlas):
    put(atlas, 362, front_half())
    put(atlas, 363, rear_half())
    put(atlas, 364, gasket())
    put(atlas, 365, studs())
    put(atlas, 369, core())
    put(atlas, 370, pipes())
    put(atlas, 371, clamps())
    put(atlas, 372, sleeves())
    foot = feet()
    put(atlas, 374, foot)
    put(atlas, 375, {m: [flip(s) for s in items] for m, items in foot.items()})
    put(atlas, 376, foot_levers())
    put(atlas, 377, defrost_levers())
    put(atlas, 378, covers())
    put(atlas, 379, clips())
    put(atlas, 380, seals())
    put(atlas, 381, brackets())
    return {
        362: 'Carcasă goală cu gură octogonală spre motor, două pâlnii de dezaburire, ieșiri laterale și clapete cu burete',
        363: 'Jumătatea din spate cu gura duzelor centrale, despărțitură și două locașuri pătrate pentru pârghii',
        364: 'Garnitură de burete pe conturul gurii octogonale',
        365: 'Două urechi cu gaură ovală sus, plăci cu furcă jos, prezoane și piulițe',
        369: 'Radiator cu lamele, nouă țevi, două bazine laterale și flanșe în romb',
        370: 'Două țevi de aluminiu cu coturi, câte una pe fiecare parte, cu flanșe și garnituri',
        371: 'Cleme în C pe ambele țevi', 372: 'Garnituri de cauciuc la trecerea bazinelor prin carcasă',
        374: 'Cutie teșită cu gură în jos spre conducta podelei și gură laterală spre picioare', 375: 'Cutie teșită cu gură în jos spre conducta podelei și gură laterală spre picioare',
        376: 'Tijă între clapete și pârghie cotită pe partea stângă', 377: 'Tijă cu manivele în gura carcasei și pârghie pe partea dreaptă',
        378: 'Două capace la capetele tijei', 379: 'Zece cleme elastice pe îmbinare și cinci șuruburi',
        380: 'Garnituri și benzi de burete pe gurile de dezaburire', 381: 'Doi suporți albi cu cârlig și șurub pe peretele din spate',
    }
