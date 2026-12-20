"""Spatele scaunelor față. Coordonate glTF în mm, cu Z relativ la axa scaunului."""
import numpy as np
from upholstery import height, DROP, RATIO
from solid import circle, cylinder, loft, merge, mesh, sweep

DETAILS = {
    1020: 'Panou profilat după spătar, cu umeri îngustați, margine întoarsă și nervuri laterale',
    1021: 'Buzunar cu plasă hexagonală, cordon elastic curbat, cadru în U și prinderi îngropate',
    1023: 'Tije cromate cu bucșe tubulare, gulere evazate și buze de ghidare',
    1025: 'Manetă cu mâner striat, scut conic, braț cotit și pivot pe suportul șinei',
    1026: 'Capace asimetrice de articulație cu rebord, distanțiere și umăr pentru rozetă',
    1027: 'Rozetă lobată cu butuc, degajare inelară și capac bombat',
}
LABELS = {i+k: label for k in (0,12) for i,label in DETAILS.items()}


def rear(y):
    # Secțiunile de pe dosul spătarului V22.
    return np.interp(y, [396,402,417,446,490,545,610,675,740,810,874,932,987,1020],
                     [145,176,196,210,224,241,261,282,302,323,343,361,376,380])


def panel():
    rings = []
    # Înălțime, semilățime, grosime vizibilă. Rebordul se pierde în colțurile rotunjite.
    for y,w,h in [(435,171,1),(438,184,5),(444,195,8),(455,204,9),(475,211,9),
                  (500,214,9),(545,215,9),(610,215,9),(675,214,9),(740,212,9),
                  (810,209,9),(874,205,9),(932,200,9),(965,196,9),(981,190,9),
                  (991,180,8),(997,167,5),(999,154,1)]:
        w -= np.interp(y,[435,500,700,999],[14,2,4,9])
        u = np.linspace(-1,1,81)
        edge = np.abs(u)
        depth = h*(1-.38*edge**6+.23*np.exp(-((edge-.925)/.019)**2))
        front = np.c_[rear(y)+depth, y+0*u, w*u]
        back = np.c_[rear(y)-4-6*edge**8, y+0*u, w*u]
        rings.append(np.vstack([front,[rear(y)-1,y,w+1],back[::-1],[rear(y)-1,y,-w-1]]))
    return {43: mesh(loft(rings),55)}


def pocket():
    # Bordul liber coboară ușor în centru. Firul se depărtează de panou spre gură.
    def point(z,t):
        bow = 1-(z/165)**2
        y = 505+t*(188-7*bow)
        return [rear(y)+14+bow*(2+10*t),y,z]

    def cord(path,r,n=8):
        return mesh(sweep(path,circle(r,n),up=(1,0,0)),65)

    # Fiecare pereche împarte segmentele scurte ale ochiurilor cu perechea vecină.
    strands = []
    for j in range(15):
        for side in (-1,1):
            path = []
            for k in range(10):
                spread = 10.25 if k%2 else .75
                for d in (-.15,.15):
                    path.append(point(22*(j-7)+side*spread,np.clip((k+d)/9,0,1)))
            strands.append(cord(path,1.04))
    strands.append(cord([point(z,1) for z in np.linspace(-165,165,61)],2.9,16))
    frame = [cord([point(z,0) for z in np.linspace(-165,165,41)],4.7,16)]
    screws = []
    for side in (-1,1):
        frame.append(cord([point(side*165,t) for t in np.linspace(0,1,33)],4.8,16))
        for t in (0,1):
            p = np.array(point(side*165,t))
            def stud(a,b,r,s):
                return cylinder(p+[a,0,0],p+[b,0,0],r,s,32)
            frame.append(mesh(stud(-8,3,7,6.6)+stud(3,5,6.6,5.2)-stud(3.4,6,4.4,4.4)))
            head = stud(3.35,4.7,4,3.3)
            for axis in ([0,1,0],[0,0,1]):
                d = 2.45*np.array(axis)
                head -= cylinder(p+[4.8,0,0]-d,p+[4.8,0,0]+d,.63,n=10)
            screws.append(mesh(head))
    return {149:merge(*strands),20:merge(*frame),32:merge(*screws)}


def guides():
    rods, sleeves = [], []
    for z in (-73,73):
        def axis(y):
            return np.array([332+.294*(y-1058),y,z])
        rods.append(mesh(cylinder(axis(984),axis(1142),6,n=48)))
        # Profil tubular de revoluție în jurul axei înclinate.
        profile = [(1012,6.2),(1012,8),(1054,8),(1056,12),(1059,13),(1065,13),
                   (1067,12.5),(1068,10),(1068,8.5),(1069,8),(1069,6.6),(1068,6.2)]
        u = np.array([1,-.294,0])/np.hypot(1,.294)
        sleeves.append(mesh(loft([axis(y)+a[:,0:1]*u+a[:,1:2]*[0,0,1]
                                  for y,r in profile for a in [circle(r,48)]],closed=True)))
    return {32:merge(*rods),35:merge(*sleeves)}


def wheel():
    def turn(profile):
        t = np.linspace(0,2*np.pi,160,endpoint=False)
        rings = []
        for z,r,lobes in profile:
            radius = r+lobes*np.cos(10*t)
            rings.append(np.c_[130+radius*np.cos(t),420+radius*np.sin(t),z+0*t])
        return mesh(loft(rings),48)
    body = turn([(269,12,0),(273,12,0),(274,26,1),(276,31,2),(279,33,2.4),
                 (289,33,2.4),(292,32,2),(294,29,1),(294.5,26,0),(293,24,0),
                 (291,23,0),(290,21,0),(290,16,0),(291,15,0),(291,2,0)])
    cap = turn([(290.5,13,0),(294,13,0),(295,12,0),(296,9,0),(296.6,4,0)])
    return {35:body,43:cap}


def cover(points, center, start, end):
    """Înveliș cu racord progresiv și retragere pe fața vizibilă."""
    p = np.array(points,float)
    for _ in range(3):
        q = np.roll(p,-1,axis=0)
        p = np.stack([.75*p+.25*q,.25*p+.75*q],axis=1).reshape(-1,2)
    rings = []
    for depth,scale in [(0,.96),(.12,1),(.62,1),(.81,.985),(.94,.947),
                        (1,.9),(1,.85),(.96,.82),(.94,.79),(.95,.62),(.97,.3)]:
        xy = center+(p-center)*scale
        rings.append(np.c_[xy,np.full(len(p),start+(end-start)*depth)])
    return loft(rings)


def hinges():
    outer = [(21,336),(36,366),(88,390),(101,440),(119,461),(155,461),
             (181,438),(196,389),(167,342),(135,332)]
    inner = [(32,375),(53,403),(99,417),(125,454),(147,464),(187,463),
             (190,445),(162,388),(150,377)]
    shells = [cover(outer,[130,397],246,272),cover(inner,[122,411],-245,-272)]
    # Fusta apărătorii coboară în fața șinei și urcă în jurul pivotului.
    from manifold3d import CrossSection
    outline = [(-320,269),(81,269),(173,390),(151,419),(115,409),(35,345),
               (-62,322),(-284,312),(-320,301)]
    skirt = CrossSection([outline]).offset(8).extrude(12).translate([0,0,241])
    skirt -= cylinder([-313,297,235],[-313,297,260],9)
    shells += [skirt,cylinder([57,291,166],[57,291,248],10)]
    # Două distanțiere fixează capacele de spătar. Umărul exterior primește rozeta.
    for sign in (-1,1):
        shells.append(cylinder([130,420,sign*155],[130,420,sign*249],25,25))
    shells.append(cylinder([130,420,268],[130,420,274],29,27))
    return {35:merge(*(mesh(s,48) for s in shells))}


def lever():
    shield = cover([(-242,283),(-230,311),(-113,333),(-98,326),(-103,281)],
                   [-168,302],258,280)
    handle = cover([(-311,282),(-311,316),(-294,322),(-214,314),(-205,306),
                    (-211,287),(-249,286)],[-260,302],281,294)
    # Brațul ajunge la suportul frontal al șinei, sub șezut.
    parts = [shield,handle,cylinder([-313,297,164],[-313,297,273],7),
             cylinder([-313,297,273],[-219,301,273],7),
             cylinder([-221,301,271],[-221,301,284],8),
             cylinder([-313,297,258],[-313,297,278],11,10)]
    for x in range(-294,-244,7):
        parts.append(cylinder([x,294,293],[x,310,293],1.45,n=12))
    return {35:merge(*(mesh(s,48) for s in parts))}


def update(atlas):
    for i,make in [(1020,panel),(1021,pocket),(1023,guides),(1025,lever),(1026,hinges),(1027,wheel)]:
        geometry = make()
        for side,k in [(-1,0),(1,12)]:
            parts = atlas.parts(i+k)
            assert set(geometry)=={p['material'] for p in parts}
            parts.clear()
            for mat,(v,n,f) in geometry.items():
                v,n = v.copy(),n.copy()
                if i in (1020,1021):
                    v[:,1] = height(v[:,1])
                    n[:,1] /= RATIO
                    n /= np.linalg.norm(n,axis=1)[:,None]
                if i == 1023:
                    v[:,1] -= DROP
                scale = [1,1,side]
                parts.append(atlas.primitive(mat,v*scale+[0,0,side*375],n*scale,f[:,::side]))
    return LABELS
