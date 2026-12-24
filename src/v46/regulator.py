"""Macaralele electrice ale geamurilor, pe partea stângă. Dreapta este oglindirea.

Față: 54166 (190 E 2.0, 1989) și motorul Bosch 0 130 821 071 (54140). Spate: 53971 (Brose 774.30009/02).
Contururile sunt citite în pixeli din fotografiile făcute aproape perpendicular; scara vine din șina de 202 mm.
Sunt modelate cu geamul închis. Unghiul carcasei și înălțimile sunt estimate, limitate de belt și de baza ușii.
"""
import numpy as np
from shop import *
from materials import AGED, BLUE_ROLL, GREEN_WIRE, ORANGE

HUB, TURN, LIFT = np.array([-380., 601.]), -45.5, 32.
SHEET_IN = 757.                                            # fața dinspre stradă a tablei interioare
PLATE, SECTOR, ARM_A, ARM_B = 789., 796., 803.5, 807.5      # cotele Z ale planurilor
LEAN = .15                                                 # brațele se apleacă spre habitaclu, după geam


def cab(points):
    """Fotografia 6 din 54166: văzută din habitaclu."""
    return plane(points, 2.06, (490, 487), TURN, True, HUB)


# Locul în ușă, din găurile filetate ale tablei interioare (inner.py): prinderile A, O și C din 38749 în față, cele cinci șuruburi din 42972 în spate.
# Piesele se construiesc la scara fotografiei lor și se aduc aici: centru vechi, centru nou, scară, rotire.
SEAT = {True: (HUB, np.array([-345., 606.]), .821, 0.), False: (np.array([569.75, 491.66]), np.array([456.4, 467.4]), .9145, -4.)}


def seated(p, front, back=False):
    """Punct din reperul de lucru → ușă (sau invers)."""
    a, b, k, t = SEAT[front]
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
    m = np.array([[c, s], [-s, c]])*k
    p = np.asarray(p, float)
    return (p-b)@np.linalg.inv(m)+a if back else (p-a)@m+b


def seat(groups, front):
    a, b, k, t = SEAT[front]
    c, s = np.cos(np.radians(t))*k, np.sin(np.radians(t))*k
    m = np.array([[c, -s, 0, b[0]-c*a[0]+s*a[1]], [s, c, 0, b[1]-s*a[0]-c*a[1]], [0, 0, 1, 0]])
    return {i: [q.transform(m) for q in items] for i, items in groups.items()}


RAIL = np.array([[-142.2, 569.1], [.7, 542.2]])                # gaura J și fanta de reglaj din tablă: între ele stă șina de jos


def on_rail(x):
    """Înălțimea axei șinei, în reperul de lucru."""
    a, b = (seated(p, True, True) for p in RAIL)
    return a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])


def polar(r, a, c=HUB):
    a = np.radians(a)
    return np.c_[np.cos(a), np.sin(a)]*r+c


def arm_points():
    """Foarfeca: brațe egale două câte două (212 și 271 la scara fotografiei), altfel geamul s-ar înclina la coborâre.

    În fotografie piesa stă rezemată, cu partea de jos culcată pe podea, deci capetele de jos apar scurtate.
    Piciorul stă pe șina dintre gaura J și fanta din tablă; el se află sub butuc, așa că și cornierul prinde geamul mai sus decât patina.
    """
    d = np.array([np.cos(np.radians(LIFT)), np.sin(np.radians(LIFT))])
    x, s1 = HUB+212*d, HUB+(212+271)*d
    foot = x+[0, -200]
    for _ in range(40):                                     # piciorul: pe linia șinei, la 212 de încrucișare
        y = on_rail(foot[0])
        foot = np.array([x[0]+np.sqrt(212**2-(x[1]-y)**2), y])
    e = (x-foot)/212
    return x, s1, x+271*e, foot


CROSS, SLIDE, BRACKET, FOOT = arm_points()
PINION = cab((175, 570))[0]
MOUNTS = [cab(p)[0] for p in ((440, 360), (375, 1057), (842, 668))]


def lean(s):
    return bend(s, lambda x, y: -LEAN*np.clip(y-HUB[1], 0, None))


def carrier():
    spine = [cab((490, 487))[0], cab((845, 672))[0]]
    leg = cab([(490, 487), (438, 720), (375, 1057)])
    side = cab([(375, 1057), (238, 838), (150, 700), (115, 640)])
    blade = shape(cab([(195, 484), (225, 494), (322, 562), (440, 505), (478, 560), (436, 700), (418, 672), (330, 640), (300, 664), (275, 652), (222, 660), (182, 716), (150, 712), (75, 645), (108, 560), (112, 528)]), 4)
    cross = cab([(425, 806), (560, 700), (690, 590)])
    spar = bar(*spine, 19, 15)
    body = joined([spar, blade, bar(leg[0], leg[1], 13, 11), bar(leg[1], leg[2], 11, 13), trail(side, 9.5), trail(cross, 7),
                   bar(HUB, MOUNTS[0], 17, 11), disc(HUB, 30), disc(MOUNTS[1], 15), disc(MOUNTS[2], 17),
                   shape(cab([(300, 890), (375, 1057), (405, 860), (360, 900)]), 3), shape(cab([(870, 640), (905, 632), (880, 612), (830, 625)]), 2)])
    holes = [disc(cab(p)[0], r, 40) for p, r in (((175, 570), 16.5), ((195, 510), 6), ((172, 632), 5.6), ((143, 690), 9.2), ((300, 650), 5.8), ((202, 780), 4.4), ((248, 843), 4.4))]
    holes += [shape(cab([(372, 578), (400, 560), (446, 580), (446, 632), (425, 640)]), 4), shape(cab([(232, 548), (292, 590), (216, 632)]), 2.5),
              shape(cab([(560, 555), (610, 590), (625, 610), (600, 610), (545, 572)]), 2)]
    plate = up(body-joined(holes), PLATE, PLATE+3.2)
    # Nervurile: marginile turnăturii și diagonalele, spre habitaclu.
    ribs = [trail(cab(p), 1.5, 8) for p in (
        [(470, 520), (842, 700)], [(520, 470), (842, 636)], [(470, 540), (425, 720), (358, 1040)], [(510, 545), (452, 720), (392, 1040)],
        [(358, 1048), (226, 846), (138, 706)], [(388, 1040), (252, 830), (166, 712)], [(420, 798), (680, 584)], [(435, 812), (700, 600)],
        [(118, 556), (195, 484), (322, 562), (470, 495)], [(268, 616), (440, 540)], [(232, 545), (296, 590), (214, 634), (232, 545)], [(428, 372), (462, 470)], [(455, 366), (515, 470)])]
    ribs += [disc(cab(p)[0], r+2.4, 32)-disc(cab(p)[0], r, 32) for p, r in (((175, 570), 16.5), ((195, 510), 6), ((172, 632), 5.6), ((143, 690), 9.2), ((300, 650), 5.8))]
    rib = up(joined(ribs)-joined(holes), PLATE-6, PLATE+.5)
    # Pe fața dinspre geam: crucea de nervuri din fotografia 3.
    outer = up(joined([trail(cab(p), 1.6, 8) for p in ([(455, 700), (330, 620), (215, 480)], [(500, 520), (300, 610), (135, 690)], [(445, 735), (320, 640), (205, 500)])])^body.offset(-1)-joined(holes), PLATE+3, PLATE+5.8)
    legs = []
    for p, r in zip(MOUNTS, (10.5, 12, 12)):
        legs.append(turned([(0, r+2), (4, r), (PLATE-SHEET_IN-13, r-2.4), (PLATE-SHEET_IN-12.5, r-1), (PLATE-SHEET_IN-9, r-1)], [*p, PLATE+1], [0, 0, -1], 32))
    fingers = []
    for q, d in (((520, 740), (22, 26)), ((560, 705), (22, 26)), ((625, 660), (24, 28)), ((475, 790), (18, 26))):
        a, b = cab([q, np.add(q, d)])
        fingers += [up(bar(a, b, 3.4), PLATE-4, PLATE+3), pin(b, PLATE-9, PLATE+3, 3.6)]
    end = cab([(780, 640), (795, 700), (825, 712)])
    stops = [up(bar(end[0], end[1], 3), PLATE-12, PLATE+1), up(bar(end[1], end[2], 3), PLATE-8, PLATE+1), pin(HUB, PLATE-9, PLATE+4, 17, 48)]
    solid = union([plate, rib, *legs, *fingers, *stops, outer])
    return solid-union([pin(p, PLATE-20, PLATE+8, 6.4) for p in ()] or [pin(PINION, PLATE-20, PLATE+8, 16.5, 40)])


def studs():
    """Suporții elastici: cauciuc, placă octogonală, prezon cu guler."""
    rubber, steel, brown, nuts = [], [], [], []
    for p, a in zip(MOUNTS, (0, 25, 20)):
        o = np.array([*p, SHEET_IN+1.2])
        plate = CrossSection([rounded(27, 21, 5, 3)]).rotate(a+TURN).translate(p.tolist())
        steel.append(up(plate, SHEET_IN, SHEET_IN+2.4)-pin(p, SHEET_IN-1, SHEET_IN+3, 3))
        rubber.append(up(plate.offset(-1.5), SHEET_IN+2.4, SHEET_IN+9)-pin(p, SHEET_IN, SHEET_IN+10, 4))
        brown.append(up(plate.offset(1), SHEET_IN+4.2, SHEET_IN+5.6)-pin(p, SHEET_IN, SHEET_IN+10, 9))
        steel += [cylinder(o+[0, 0, -9], o+[0, 0, 12], 3, n=20)]
        nuts.append(bolt(o+[0, 0, -1.4], [0, 0, -1], 10, 6, washer=8))
    return steel, rubber, brown, nuts


def teeth(center, r, a0, a1, pitch, h, z0, z1, inward):
    """Dinți trapezoidali pe un arc, spre centru sau spre exterior."""
    n, step = int(round(np.radians(a1-a0)*r/pitch)), pitch/r
    out, s = [], -1 if inward else 1
    for k in range(n):
        a = np.radians(a0)+(k+.5)*step
        pts = [(r-s*1.2, a-step*.27), (r-s*1.2, a+step*.27), (r+s*h, a+step*.12), (r+s*h, a-step*.12)]
        out.append(shape([(center[0]+q*np.cos(b), center[1]+q*np.sin(b)) for q, b in pts]))
    return up(joined(out), z0, z1)


def sector():
    a0, a1 = LIFT-125., LIFT-12.
    arc = lambda r, u=a0, v=a1: polar(r, np.linspace(u, v, 60))
    rim = shape([*arc(188), *arc(171)[::-1]])
    lip = shape([*arc(191), *arc(186)[::-1]])
    lines = joined([shape([*arc(r+.8), *arc(r-.8)[::-1]]) for r in (183.5, 177.5)])
    hub = disc(HUB, 23, 48)
    one = shape([*polar(20, [a0+80, a0-60]), *polar(186, [a0, a0+13])], 0)
    two = shape([*polar(19, [a1-75, a1+55]), *polar(172, [a1-3.5, a1-14])], 0)
    arm = bar(HUB, HUB+(CROSS-HUB)*.80, 20, 13)
    window = shape([*polar(52, [a0+18]), *polar(158, [a0+8.5, a0+4.5]), *polar(60, [a0+4])], 1.5)
    web = joined([bar(polar(171, a0+13)[0], polar(150, a0+7)[0], 9)])
    body = joined([rim, hub, one-window, two, arm, web])
    nose = up(bar(polar(184, a0-1)[0], polar(198, a0-2.5)[0], 4.2), SECTOR, SECTOR+7)
    solid = union([up(body, SECTOR, SECTOR+4.2), up(rim, SECTOR-3.5, SECTOR+4.2), up(lip, SECTOR-3.5, SECTOR+7), up(lines, SECTOR+4, SECTOR+5), nose,
                   up(joined([trail([polar(24, a0+30)[0], polar(166, a0+1)[0]], 1.4, 8), trail([polar(24, a0+20)[0], polar(166, a0+12)[0]], 1.4, 8),
                              trail([polar(24, a1-20)[0], polar(166, a1-4)[0]], 1.4, 8), trail([polar(24, a1-50)[0], polar(166, a1-13)[0]], 1.4, 8)]), SECTOR-2.4, SECTOR+.5),
                   pin(HUB, SECTOR-4, SECTOR+6.4, 11.5, 40)])
    solid += teeth(HUB, 171, a0+5, a1-12, 8.2, 5.4, SECTOR-3.5, SECTOR+3.6, True)
    return solid-pin(HUB, SECTOR+3, SECTOR+9, 6)


def clock_spring():
    """Arcul spiral plat, cinci spire, cu capătul agățat de turnătură."""
    n = 5.2
    t = np.linspace(0, n*2*np.pi, int(n*40))
    r = 13.5+(28.5-13.5)*t/t[-1]
    pts = np.c_[HUB[0]+r*np.cos(t), HUB[1]+r*np.sin(t)]
    hook = cab([(465, 555), (372, 560)])
    path = [*pts, *hook]
    return [up(joined([bar(a, b, .95, n=8) for a, b in zip(path, path[1:])]), PLATE-14, PLATE-5)], [pin(HUB, PLATE-15, PLATE+3, 11.5, 40), *(pin(HUB+[k, 0], PLATE-16.2, PLATE-14, 3.4) for k in (-4.3, 4.3))]


def holes_on(a, b, count, r, s0, s1):
    t = np.linspace(s0, s1, count)[:, None]
    q = a+(b-a)*t
    radius = np.linspace(*r, count)
    return joined([disc(p, k, 24) for p, k in zip(q, radius)])


def arms():
    black, zinc, sleeve, plastic = [], [], [], []
    d = (SLIDE-HUB)/np.linalg.norm(SLIDE-HUB)
    start = HUB+d*70
    first = bar(start, SLIDE, 14.5, 12)-holes_on(CROSS, SLIDE, 11, (4.2, 6.2), .1, .9)-joined([disc(HUB+d*q, 5.2) for q in (106, 124)])-disc(CROSS, 3)
    black.append(lean(up(first, ARM_A, ARM_A+2.6)))
    for q in (88, 170):
        p = HUB+d*q
        zinc.append(lean(dome([*p, ARM_A+2.4], [0, 0, 1], 5, 1.6)+pin(p, SECTOR+2, ARM_A+3, 3.2)))
    e = (BRACKET-CROSS)/np.linalg.norm(BRACKET-CROSS)
    second = bar(CROSS-e*18, FOOT, 14, 12.5)-holes_on(CROSS, FOOT, 7, (4.2, 6.4), .2, .86)
    black.append(lean(up(second, ARM_B-1, ARM_B+1.6)))
    # Partea de sus trece într-un plan apropiat și se nituiește de cea de jos.
    top = bar(CROSS-e*14, BRACKET, 14, 12.5)
    black.append(lean(up(top, ARM_B+1.6, ARM_B+4.0)))
    zinc.append(lean(dome([*(CROSS+e*54), ARM_B+3.8], [0, 0, 1], 5.4, 1.6)))
    black.append(lean(up(bar(CROSS-e*10, CROSS+e*60, 14), ARM_B-1, ARM_B+1.6)))
    black.append(lean((pin(CROSS, ARM_A-1.2, ARM_B+5.2, 5.4)-pin(CROSS, ARM_A-3, ARM_B+7, 3.1))))
    cover = lambda k: bar(CROSS+e*82, BRACKET-e*17, 14.6+k, 13.2+k)
    sleeve.append(lean(up(cover(1.2), ARM_B-.4, ARM_B+6)-up(cover(-.4), ARM_B+.8, ARM_B+4.6)))
    return black, zinc, sleeve


def slider(p, z, turn=0.):
    """Patină pătrată de plastic, cu buton de oțel și două fante."""
    o = [float(p[0]), float(p[1])]
    base = CrossSection([rounded(30, 38, 3.5, 4)]).rotate(turn)
    inner = CrossSection([rounded(23, 27, 2, 3)]).rotate(turn)
    s = up(base.translate(o), z, z+8)-up(inner.translate(o), z-1, z+4)
    for k in (-1, 1):
        s -= up(CrossSection.square([1.6, 20], True).translate([k*12.6, 0]).rotate(turn).translate(o), z-1, z+9)
        s -= up(CrossSection.square([6, 3], True).translate([0, k*15.6]).rotate(turn).translate(o), z-1, z+9)
    return s, dome([*p, z+3.6], [0, 0, -1], 7.4, 2.4)+pin(p, z+3, z+13, 4)


def rail_profile(depth=13., half=17., t=2.):
    """Secțiunea C a șinei de aluminiu: fund, două borduri și buze întoarse. (w, z), deschisă spre +z."""
    pts = [(-half, 0), (half, 0), (half, depth), (half-6, depth), (half-6, depth-t), (half-t-1, depth-t), (half-t-1, t+1), (half-7, t+1), (half-8, t),
           (-half+8, t), (-half+7, t+1), (-half+t+1, t+1), (-half+t+1, depth-t), (-half+6, depth-t), (-half+6, depth), (-half, depth)]
    return shape(pts)


def front_rail():
    z = 767.
    a, b = (seated(p, True, True) for p in RAIL)
    u = (b-a)/np.linalg.norm(b-a)
    lo, hi = a-u*15, b+u*15
    c = rail_profile().extrude(np.linalg.norm(hi-lo)).transform(np.array([[-u[1], 0, u[0], lo[0]], [u[0], 0, u[1], lo[1]], [0, 1, 0, z]]))
    zinc = [bolt([*p, z+2], [0, 0, 1], 11, 3.2, 14, 3)+pin(p, z-4, z, 4.2) for p in (a, b)]
    return c-union([pin(p, z-2, z+5, 3.4) for p in (a, b)]), zinc


def front():
    """Întoarce grupele de materiale pentru corp, șină, șuruburi, motor și cablu."""
    steel, rubber, brown, nuts = studs()
    spring, post = clock_spring()
    black, zinc, sleeve = arms()
    foot_z = 772.
    s1, knob1 = slider(SLIDE, 0.)
    top_z = ARM_A-LEAN*(SLIDE[1]-HUB[1])
    s1, knob1 = s1.translate([0, 0, top_z-1.6]), knob1.translate([0, 0, top_z-1.6])
    s2, knob2 = slider((0, 0), 0., 0)
    s2 = s2.scale([1, .7, 1]).rotate([0, 0, float(np.degrees(np.arctan2(*(RAIL[1]-RAIL[0])[::-1])))]).translate([*FOOT, foot_z-2.4])
    link = pin(FOOT, foot_z+2, ARM_B-LEAN*(FOOT[1]-HUB[1])+2.6, 4)+dome([*FOOT, ARM_B-LEAN*(FOOT[1]-HUB[1])+1.6], [0, 0, 1], 5.6, 1.8)
    zb = ARM_B+1-LEAN*(BRACKET[1]-HUB[1])
    x, y = BRACKET
    # Cornierul galben: ureche rotundă ambutisată la braț, talpă cu gaură ovală prinsă de șina geamului.
    ear = up(CrossSection.batch_hull([disc((x, y), 13.5), CrossSection.square([27, 10], True).translate([x, y+13])]), zb-4.4, zb-2)
    ear = ear+turned([(0, 10.5), (3, 8.6), (3.1, 0.01)], [x, y, zb-4.4], [0, 0, -1], 32)
    foot = up(shape([(x-13.5, y+12), (x+13.5, y+12), (x+15, y+42), (x-15, y+42)], 2), zb+1, zb+3.2)
    step = box([x-13.5, y+11, zb-4.4], [x+13.5, y+13.4, zb+3.2])
    oval = up(CrossSection.batch_hull([disc((x, y+24), 4), disc((x, y+31), 4)]), zb-14, zb+2)
    corner = union([ear, foot, step])-oval
    zinc = zinc+[link, knob1, knob2.translate([*FOOT, foot_z-2.4]), dome([x, y, zb+3], [0, 0, 1], 5, 1.4)+pin([x, y], zb-6, zb+3.4, 3.6)]
    rail, screws = front_rail()
    clip = cab([(92, 612), (118, 608), (132, 642), (112, 664), (92, 652)])
    clip_z = PLATE+3
    red = [up(shape(clip, 2.5).offset(3), clip_z, clip_z+9)]
    red_screw = [screw([*clip.mean(0), clip_z+9], [0, 0, 1], 4, 2, 4, 2)]
    body = {CAST_ALU: [carrier(), sector()], STEEL: [*steel, *post], RUBBER: rubber, YELLOW: [*brown, corner, *red_screw, *nuts], DARKGALV: zinc,
            BLACKST: [*black, *spring], BLACKPL: [*sleeve, s1, s2], ORANGE: red}
    return seat(body, True), seat({ALU: [rail]}, True), seat({YELLOW: screws}, True), *motor()


def motor():
    """Bosch 0 130 821 071. Fotografiile 0–3 din 54140; pinionul privește spre geam."""
    s, turn = 3.4, 81+TURN
    axis, k = seated(PINION, True), SEAT[True][2]
    out = lambda p: plane(p, s, (757, 440), turn, False, axis)
    z0, z1 = 757., PLATE-1.2
    c, r = out((740, 442))[0], 41.
    c = out((742, 445))[0]
    gear = up(disc(c, r, 72), z0, z1)-up(disc(c, r-3, 72), z1-3.4, z1+1)
    rings = joined([disc(c, q+1, 60)-disc(c, q-1, 60) for q in (34, 27, 20)]+[trail([c+polar(12, a, 0)[0], c+polar(r-2, a, 0)[0]], .9, 6) for a in range(0, 360, 20)])
    gear += up(rings, z1-3.8, z1-.6)
    lid = up(disc(c, r-9, 60), z0-1.2, z0+1)
    notch = union([up(disc(c+polar(r-8.6, a, 0)[0], 1.6, 10), z0-2, z0+1.2) for a in range(15, 360, 60)])
    worm = [out(p)[0] for p in ((500, 330), (830, 250))]
    zm = (z0+z1)/2
    d = (worm[1]-worm[0])/np.linalg.norm(worm[1]-worm[0])
    tube = turned([(0, 13), (40, 13), (72, 10.5), (99, 10), (99.1, 8.4), (104, 8.4)], [*worm[0], zm], [*d, 0], 40)
    flange = shape(out([(455, 262), (492, 250), (605, 505), (570, 520)]), 1)
    block = up(flange, z0+1, z1-1)+up(shape(out([(490, 262), (520, 305), (600, 330), (660, 330), (610, 500), (590, 505)]), 2), z0+5, z1-6)
    ears = [out(p)[0] for p in ((575, 292), (649, 474), (827, 390))]
    house = union([gear, lid, tube, block, *(pin(p, z0+4, z1+.6, 8.5) for p in ears), up(bar(ears[0], worm[0]+d*20, 5), zm-4, zm+6)])-notch-union([pin(p, z0, z1+2, 5.6) for p in ears])
    can_a, can_b = out([(520, 392), (258, 487)])
    u = (can_b-can_a)/np.linalg.norm(can_b-can_a)
    w = np.array([-u[1], u[0]])
    m = np.array([[w[0], 0, u[0], can_a[0]], [w[1], 0, u[1], can_a[1]], [0, 1, 0, zm]], float)
    w0, h0 = 51., min(38., 2*(zm-z0)-.6)
    ring = lambda a, b, r: CrossSection([rounded(a, b, r, 6)])
    can = ring(w0, h0, 9).extrude(66).transform(m)
    hood = Manifold.batch_hull([ring(w0-2*q, h0-2*q, 8).extrude(.4).translate([0, 0, h]).transform(m) for h, q in ((65.6, 0), (70, 1.6), (73, 5))])
    nose = turned([(0, 15), (4, 14), (4.2, 12), (9, 11.4), (9.2, 9.6), (14, 8.4), (16, 5)], [*(can_a+u*72.5), zm], [*u, 0], 40)
    rim = ring(w0+3, h0+1.4, 9).extrude(1.6).translate([0, 0, -1.6]).transform(m)
    ear = out((553, 507))[0]
    screws = [bolt([*(ear+u*1), zm+k], [*u, 0], 7, 4.4, 6, 2) for k in (0,)]
    steel = [pin(p, z0+4, z1+1.4, 5.5)-pin(p, z0, z1+3, 2.9) for p in ears]
    # Pinionul trece prin gaura mare a turnăturii până în planul sectorului.
    top = SECTOR+4
    gearwheel = pin(axis, SECTOR-3, top, 11.6*k, 40)+teeth(axis, 11.6*k, 0, 360, 2*np.pi*11.6*k/10, 4.6*k, SECTOR-3, top, False)
    pinion = [gearwheel, pin(axis, z1-4, SECTOR-2, 13*k, 40), dome([*axis, top], [0, 0, 1], 9*k, 1.6)]
    plug = out([(378, 322), (470, 298), (482, 316), (386, 356)])
    white = [up(shape(plug, 1.5), zm-8, zm+9), up(shape(out([(388, 262), (430, 254), (442, 300), (392, 316)]), 2), zm-6, zm+7)]
    head = out((388, 285))[0]
    # Cablul urcă de la mufă pe marginea din față a ușii, spre stâlp.
    route = [[*head, zm], [*(head+np.array([-22, 14])), zm+2], [-520, 470, 782], [-585, 540, 778], [-640, 610, 772], [-735, 645, 772], [-812, 648, 782]]
    cable = pipe(route, 4.6, 30)
    wires = [pipe([route[0], route[0]+np.array([6*k, -10, 4]), [*out((400, 300))[0], zm+k*3]], 1.4, 5, 8, 2) for k in (-1, 1)]
    return ({BLACKPL: [house], GALV: [can+hood+nose+rim, *screws], STEEL: steel, PINION_STEEL: pinion, AGED: white}, {CABLE: [cable, wires[0]], GREEN_WIRE: [wires[1]]})


PINION_STEEL = 76


# ---------------------------------------------------------------- spate

AXIS, LOW, HIGH = 640., 344., 852.                          # rolele, pe X și Y
REAR_IN = 757.


def bow(y):
    """Șina este curbată ca geamul: departe de habitaclu la mijloc, aproape la belt."""
    t = (np.asarray(y, float)-LOW)/(HIGH-LOW)
    return 786+(-14)*t+4*22*t*(1-t)*.55


def back(points):
    """Fotografia 5 din 53971, privită din habitaclu, rotită cu 90°: jos = coada spre rola de jos."""
    q = np.atleast_2d(np.asarray(points, float))
    k = (HIGH-LOW)/739.
    return np.c_[AXIS-(578-q[:, 1])*k, LOW+(857-q[:, 0])*k]


def roller(p, z):
    """Rolă de plastic cu șanț pentru cablu, butuc alămit și opt spițe."""
    p = np.array([*p, z])
    s = turned([(0, 19), (1.6, 19.4), (4, 17.2), (6.4, 19.4), (8, 19)], p, [0, 0, 1], 56)
    s -= cylinder(p+[0, 0, 6], p+[0, 0, 10], 15, n=48)
    s += union([cylinder(p, p+[0, 0, 7.6], 10.5, n=40), *(box([-.8, 9, 3], [.8, 15.4, 7.4]).rotate([0, 0, a]).translate(p) for a in range(0, 360, 45))])
    return s-cylinder(p+[0, 0, -1], p+[0, 0, 10], 8.4, n=36), turned([(-2, 8.2), (8.4, 8.2), (9.2, 7.4), (9.3, 5.4), (8.9, 5.2), (9, 3), (9.4, 2.6)], p, [0, 0, 1], 40)


def rear():
    ys = np.linspace(LOW+24, HIGH-28, 26)
    half, depth, t = 13., 10., 1.6
    c = [(-half, 0), (-7, 0), (-5, 4), (5, 4), (7, 0), (half, 0), (half, depth), (half-5, depth), (half-5, depth-t), (half-t, depth-t), (half-t, t), (7.8, t), (5.8, 4+t), (-5.8, 4+t), (-7.8, t), (-half+t, t), (-half+t, depth-t), (-half+5, depth-t), (-half+5, depth), (-half, depth)]
    rings = [[(AXIS+u, y, float(bow(y))+w) for u, w in c] for y in ys]
    rail = loft_open(rings)-cylinder([AXIS, HIGH-100, 740], [AXIS, HIGH-100, 830], 3, n=20)
    zl, zh = float(bow(LOW)), float(bow(HIGH))
    r1, b1 = roller(back((857, 578))[0], zl)
    r2, b2 = roller(back((118, 575))[0], zh)
    low, high = back((857, 578))[0], back((118, 575))[0]
    # Placa de jos: consolă triunghiulară până la carcasa tamburului.
    z = zl-4
    plate = shape(back([(757, 345), (800, 330), (808, 350), (862, 545), (880, 560), (884, 600), (862, 628), (770, 628), (757, 600)]), 3)
    window = joined([shape(back([(778, 470), (800, 440), (815, 470), (838, 545), (812, 560), (778, 560)]), 5), shape(back([(774, 368), (794, 356), (806, 425), (774, 428)]), 3)])
    brace = union([up(plate-window, z-1.8, z), up((plate-plate.offset(-1.8)), z-6, z), up(disc(low, 14)-disc(low, 11), z-3.4, z-1)])
    for p in ((765, 612), (782, 608), (802, 610)):
        brace += dome([*back(p)[0], z-1.8], [0, 0, -1], 3.4, 1)
    square = CrossSection.square([15, 15], True).translate(back((810, 583))[0].tolist())
    brace += up(square, z-3.4, z)
    top = shape(back([(96, 540), (128, 528), (160, 540), (148, 556), (188, 570), (190, 612), (130, 612), (100, 592)]), 3)
    head = union([up(top, zh-5.8, zh-4), up(top-top.offset(-1.8), zh-10, zh-4), up(CrossSection.square([15, 15], True).translate(back((140, 545))[0].tolist()), zh-7.4, zh-4), up(disc(high, 14)-disc(high, 11), zh-7.4, zh-5)])
    wing = up(shape(back([(118, 522), (160, 515), (162, 520), (120, 528)])), zh-2, zh+8)
    # Tamburul: turnătură cu nervuri radiale spre habitaclu, capac octogonal spre stradă.
    drum = back((732, 420))[0]
    # din fotografia 7: carcasa cu raza de 36 mm, urechi, axul la mijloc
    zd0, zd1 = z+4, z+34
    ears = [drum+polar(38+q, a, 0)[0] for a, q in ((52, 6), (118, 3), (172, 6), (232, 3), (290, 6), (352, 4))]
    shell = joined([disc(drum, 35, 64), *(bar(drum, e, 9, 6.5) for e in ears)])
    web = joined([disc(drum, 8, 8), *(trail([drum, e], 2, 8) for e in ears), disc(drum, 35, 64)-disc(drum, 32.4, 64)])
    case = up(shell, zd0+4, zd1-2)+up(web, zd0, zd0+5)-union([pin(e, zd0-1, zd0+9, 3.1) for e in ears])
    cover = up(joined([shape(drum+polar(36, np.arange(0, 360, 60)+22, 0), 6), *(bar(drum, e, 12, 6) for e in ears)]), zd1-2, zd1)
    heads = [turned([(0, 4.6), (2, 4.4), (2.3, 3.6)], [*e, zd1], [0, 0, 1], 24)-cylinder([*e, zd1+1], [*e, zd1+4], 2.2, n=6) for e in ears]+[pin(drum, zd1-1, zd1+1.6, 4)]
    guide = shape([drum+[20, -33], drum+[33, -26], drum+[41, -41], drum+[29, -45]], 2)
    guide = up(guide, zd1-11, zd1-1)-up(guide.offset(-2), zd1-13, zd1-3)
    # Motorul: carcasă zincată cu colțuri rotunjite și nas în două trepte.
    m0, m1 = back([(738, 372), (680, 248)])
    u = (m1-m0)/np.linalg.norm(m1-m0)
    w = np.array([-u[1], u[0]])
    zm = (zd0+zd1)/2
    m = np.array([[w[0], 0, u[0], m0[0]], [w[1], 0, u[1], m0[1]], [0, 1, 0, zm]], float)
    ring = lambda a, b, r: CrossSection([rounded(a, b, r, 6)])
    can = ring(50, 34, 9).extrude(72).translate([0, 0, 6]).transform(m)+Manifold.batch_hull([ring(50-2*q, 34-2*q, 7).extrude(.4).translate([0, 0, h]).transform(m) for h, q in ((77.6, 0), (81, 1.5), (84, 5))])
    can += turned([(0, 12), (5, 11), (5.2, 9), (12, 8), (14, 5)], [*(m0+u*83.6), zm], [*u, 0], 40)
    neck = ring(46, 30, 5).extrude(16).translate([0, 0, -9]).transform(m)
    case += ring(48, 32, 4).extrude(7).translate([0, 0, -2]).transform(m)+up(bar(m0-u*2, drum, 20, 24), zd0+4.4, zd1-2.4)
    seam = ring(52, 35.4, 8).extrude(1.4).translate([0, 0, 5]).transform(m)
    side = w if w[1] > 0 else -w
    plug = m0+u*7+side*29
    mould = [up(CrossSection([rounded(13, 17, 2.5, 4)]).rotate(np.degrees(np.arctan2(u[1], u[0]))).translate(plug.tolist()), zm-7, zm+7), guide]
    route = [[*plug, zm], [*(plug+side*15), zm], [plug[0]-22, plug[1]+34, zm+2], *([*seated(q, False, True), z_] for *q, z_ in ((256, 530, 795), (238, 556, 795), (217, 562, 790)))]
    cable = pipe(route, 4.4, 24)
    mounts, brown, caps = [], [], []
    for p, a in ((back((676, 453))[0], 0), (back((788, 342))[0], 20), (back((797, 456))[0], 0)):
        o = np.array([*p, REAR_IN])
        caps.append(nut(o+[0, 0, 3], o+[0, 0, 9.5], 19)-cylinder(o+[0, 0, -1], o+[0, 0, 12], 3, n=16))
        brown.append(cylinder(o+[0, 0, .4], o+[0, 0, 3.2], 8, n=36)-union([box([-.4, 3.6, -1], [.4, 9, 1]).rotate([0, 0, 15*k]).translate(o) for k in range(24)]))
        mounts.append(cylinder(o+[0, 0, -2], o+[0, 0, max(zd0-REAR_IN, 8)+4], 3, n=20))
    # Cablul: tambur → rola de sus → șină → rola de jos → tambur.
    q, rr = np.array, 17.4
    zc = lambda y: float(bow(y))+4
    a_top = [[*(drum+[26, 26]), zd1-6], [high[0]-rr*.92, high[1]-rr*.4, zh+4]]
    over = [[*(high+polar(rr, a, 0)[0]), zh+4] for a in np.linspace(195, 0, 14)]
    down = [[AXIS+rr*(1-min(1, (HIGH-y)/60))+2.2*min(1, (HIGH-y)/60), y, zc(y)+2.4*np.sin(np.pi*(y-LOW)/(HIGH-LOW))+3*np.sin(np.pi*(y-LOW)/(HIGH-LOW))] for y in np.linspace(HIGH-22, LOW+22, 22)]
    under = [[*(low+polar(rr, a, 0)[0]), zl+4] for a in np.linspace(0, -150, 12)]
    end = [[*(drum+[4, -36]), zd1-6]]
    rope = [sweep(np.array([*a_top, *over, *down, *under, *end]), circle(.9, 8))]
    rail_body = {GALV: [rail, brace, head+wing], BLUE_ROLL: [r1, r2], YELLOW: [b1, b2, *brown], ROPE: rope, BLACKPL: [up(shape(back([(868, 612), (884, 612), (884, 640), (868, 640)]), 1), zl-3, zl+8)]}
    # Patina albă, aproape de capătul de sus, și etrierul care ține geamul.
    ys0 = 800.
    zs = float(bow(ys0))+10
    slab = CrossSection([rounded(40, 46, 4, 5)]).translate([AXIS, ys0])
    white = up(slab, zs, zs+8)-up(slab.offset(-3), zs+6.4, zs+9)-box([AXIS+13, ys0-13, zs-1], [AXIS+14.4, ys0+13, zs+9])
    white += up(CrossSection([rounded(16, 40, 2, 3)]).translate([AXIS, ys0]), zs-4, zs+1)
    button = dome([AXIS, ys0, zs+6.4], [0, 0, 1], 6.4, 1.8)
    lug = [box([AXIS-13, ys0+20, zs+1], [AXIS+13, ys0+22, zs+6.2]), bend(box([AXIS-13, ys0+21, zs+4.2], [AXIS+13, 992, zs+6.2]).refine(12), lambda x, y: -(zs+4.2-735)*np.clip((y-ys0-24)/(980-ys0-24), 0, 1)**1.6)]
    drive = {CAST_ALU: [case], SHEET: [cover, can+seam], DARKGALV: [*heads, *mounts], BLACKPL: [neck, *caps], AGED: mould}
    return tuple(seat(g, False) for g in (rail_body, {AGED: [white], DARKGALV: [button, *lug]}, drive, {GREEN_WIRE: [cable]}))


def loft_open(rings):
    """Profil neconvex purtat pe traseu, cu capete triangulate."""
    from manifold3d import Mesh, triangulate
    rings = np.asarray(rings, float)
    m, k = rings.shape[:2]
    v, f = rings.reshape(-1, 3), []
    for i in range(m-1):
        for j in range(k):
            a, b, c, d = i*k+j, i*k+(j+1) % k, (i+1)*k+j, (i+1)*k+(j+1) % k
            f += [(a, b, c), (b, d, c)]
    flat2 = np.c_[rings[0][:, 0], rings[0][:, 2]]
    area2 = np.sum(flat2[:, 0]*np.roll(flat2[:, 1], -1)-np.roll(flat2[:, 0], -1)*flat2[:, 1])
    cap = np.asarray(triangulate([flat2 if area2 > 0 else flat2[::-1]])).astype(int)
    if area2 <= 0:
        cap = k-1-cap[:, ::-1]
        cap = cap[:, ::-1]
    for q in cap:
        f += [(q[2], q[1], q[0]), tuple((m-1)*k+np.array(q))]
    for flipit in (0, 1):
        g = np.array(f)
        body, caps = g[:2*(m-1)*k].copy(), g[2*(m-1)*k:].copy()
        if flipit:
            caps = caps[:, ::-1]
        for whole in (0, 1):
            h = np.vstack([body, caps])
            h = h[:, ::-1] if whole else h
            try:
                s = Manifold(Mesh(np.asarray(v, 'f4'), h.astype('u4')))
            except Exception:                              # capetele au orientarea inversă
                continue
            if s.status().name == 'NoError' and s.volume() > 0:
                return s
    raise AssertionError('profilul nu se închide')


def front_mounts():
    """(găuri de șurub, locuri plane: punct, rază, cotă față de tablă). Șina stă pe două adâncituri."""
    rail = [*RAIL]
    three = [seated(m, True) for m in MOUNTS]
    return [*three, *rail], [*((p, 15., 0.) for p in three), *((p, 11., 8.6) for p in rail)]


def rear_mounts():
    bolts = [seated(back(p)[0], False) for p in ((676, 453), (788, 342), (797, 456))]+[seated(back(p)[0], False) for p in ((810, 583), (140, 545))]
    return bolts, [*((p, 13., None) for p in bolts[:3]), *((p, 9., 0.) for p in bolts[3:])]


def rear_buffers():
    """Cele două tampoane de pe șina din spate: cauciuc pe talpă de tablă, la capetele cursei."""
    out = []
    for y in (LOW+44, HIGH-128):
        z = float(bow(y))
        out += [rbox([AXIS-26, y-7, z-1], [AXIS-13, y+7, z+9], 2.5, 2), turned([(0, 5), (4, 5), (6, 3)], [AXIS-19.5, y, z+8.6], [0, 0, 1], 24)]
    return seat({RUBBER: out}, False)
