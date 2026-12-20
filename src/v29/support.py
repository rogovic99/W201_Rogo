"""Cadru ajurat, arcuri de fixare și console. Cote estimate în docs/V29.md."""
import numpy as np
from manifold3d import CrossSection
from solid import box, circle, cylinder, merge, mesh, rounded, sweep, shade


def frame():
    # Coordonatele desenului sunt Z și X. Decupaj central pentru tunel.
    half = [(0,597),(118,589),(465,564),(513,575),(580,638),
            (606,681),(606,766),(565,784),(528,825),(491,866),
            (219,866),(191,843),(172,799),(88,799),(74,865),(0,865)]
    outline = half+[(-z,x) for z,x in half[-2:0:-1]]
    sheet = CrossSection([outline]).offset(9).offset(-4)
    for side in (-1,1):
        for x,centers in [(671,[53,151,248,430]),(744,[144,236,423]),(818,[257,420])]:
            for z in centers:
                sheet -= CrossSection([rounded(70,49,7)+[side*z,x]])
        for z,x in [(523,665),(556,721),(493,771)]:
            sheet -= CrossSection([circle(21)+[side*z,x]])
    sheet -= CrossSection([rounded(157,93,15)+[0,752]])
    # La traversă crește cota de sprijin. Nervura mediană urcă peste mochetă.
    def place(s):
        return s.transform([[0,1,0,0],[0,.049,1,437],[1,0,0,0]])
    pieces = [place(sheet.extrude(5))]
    for side in (-1,1):
        for z in (322,357):
            pieces.append(place(CrossSection([rounded(14,266,6)+[side*z,718]]).extrude(15)))
        for x in (608,705,782):
            pieces.append(place(CrossSection([rounded(325,10,4)+[side*295,x]]).extrude(12)))
        pieces.append(place(CrossSection([rounded(95,210,12)+[side*339,710]]).extrude(14).translate([0,0,-12])))
        # Ghidajul de sub fanta cataramei se întoarce în jos spre cadru.
        # Forma deschiderii ține cont de închizătoarea dublă din stânga.
        center = side*124
        bezel = CrossSection([rounded(140,72,8)+[center,955]])
        slot = CrossSection([rounded(103 if side>0 else 47,32,5)+[120 if side>0 else -150,956]])
        pieces.append((bezel-slot).extrude(4).transform([[0,1,0,0],[0,.38,1,211],[1,0,0,0]]))
        leg = [[842,479,side*230],[869,487,side*230],[900,536,side*207],[925,564,side*182]]
        pieces.append(sweep(leg,rounded(21,5,2),up=(0,1,0)))
        # Două bride transmit sarcina la traversa de sub marginea din spate.
        z = side*343
        path = [[833,479,z],[865,480,z],[887,481,z],[912,509,z],[934,533,z]]
        pieces.append(sweep(path,rounded(37,6,2),up=(0,1,0)))
        pieces.append(cylinder([934,522,z],[934,539,z],7,n=24))
        for x in (635,794):
            pieces.append(cylinder([x,423+.049*x,z],[x,451+.049*x,z],7,n=24))
    # Ambutisare continuă peste tunel și sub extremitățile rotunjite.
    v,n,f = mesh(pieces[0])
    x,_,z = v.T
    v[:,1] += 13*np.clip((185-abs(z))/44,0,1)+38*np.clip((abs(z)-451)/140,0,1)
    v[:,2] *= .954
    return merge(shade(v,f),*(mesh(s) for s in pieces[1:]))


def catches():
    items = []
    for side in (-1,1):
        z = side*450
        path = [[568,470,z],[574,461,z],[574,435,z],[570,428,z],
                [561,425,z],[548,426,z],[540,432,z],[538,443,z],[542,454,z]]
        items += [sweep(path,rounded(20,3,1),up=(1,0,0)),
                  box([560,462,z-14],[592,468,z+14]),
                  cylinder([577,459,z],[577,479,z],4,n=24),
                  cylinder([577,458,z],[577,462,z],7,n=6)]
    return merge(*(mesh(s) for s in items))


def mounts():
    items = []
    for z in (-400,0,400):
        # Placă pliată peste spumă și ureche cu șurub, după axele din V28.
        plate = box([1222,888,z-17],[1267,893,z+17])+box([1262,889,z-17],[1267,920,z+17])
        plate -= cylinder([1255,910,z],[1275,910,z],5.5)
        items += [plate,cylinder([1232,910,z],[1274,910,z],5),
                  cylinder([1267,910,z],[1269,910,z],11)-cylinder([1266,910,z],[1270,910,z],5.3),
                  cylinder([1269,910,z],[1277,910,z],8.4,n=6)]
    return merge(*(mesh(s) for s in items))
