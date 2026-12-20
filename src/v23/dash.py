"""Planșă de bord, capacul torpedoului și lamelele de orientare a aerului."""
import numpy as np
from solid import cylinder, CrossSection, loft
from shapes import panel, add


def update(atlas):
    parts = atlas.parts(203)
    for k in (0,1):
        p = parts[k]
        v,n,f,color,_ = atlas.data_of(p)
        x,y,z = v.T
        # Aceeași transformare pe ambele fețe ale îmbinării. Păstrează baza parbrizului.
        arch = np.maximum(0,1-((z-370)/322)**2)**2
        t = arch*np.clip((y-916)/23,0,1)*np.clip((x+840)/185,0,1)
        v[:,1] += 15*t
        v[:,0] += 10*t
        # Normale ponderate după arie pe vârfurile originale, cu muchiile separate.
        a,b,c = v[f].transpose(1,0,2)
        normals = np.zeros_like(v)
        for col in f.T:
            np.add.at(normals,col,np.cross(b-a,c-a))
        size = np.linalg.norm(normals,axis=1)
        mask = (t>0)&(size>1e-6)
        n[mask] = normals[mask]/size[mask,None]
        parts[k] = atlas.primitive(p['material'],v,n,f,color)
    v,n,f,_,_ = atlas.data_of(parts[2])
    parts[2] = atlas.keep(parts[2],v[f,2].mean(1)>0)
    # Fețele de capăt V22 aveau normale întoarse între triunghiuri coplanare.
    # Plăci subțiri după contururile diferite ale bordului stânga/dreapta.
    for sign in (-1,1):
        outline = [(-964,609),(-903,609),(-781,653),(-679,695),(-652,721),
                   (-641,740),(-632,762),(-641,779)]
        outline += ([(-638,850),(-652,863),(-702,869),(-852,869)] if sign<0 else
                    [(-633,910),(-642,927),(-746,912),(-848,877)])
        outline += [(-870,865),(-955,849),(-968,804)]
        cap = CrossSection([outline]).extrude(3).translate((0,0,718 if sign>0 else -721))
        # Întoarcerea ornamentului sub muchia de la baza parbrizului.
        # Altitudinea descrește atât spre capătul bordului cât și spre motor.
        rings = []
        for x,y in [(-967,804),(-955,849),(-910,857.5),(-870,865),(-855,867 if sign<0 else 874)]:
            rings.append([[x,y-16,sign*690],[x,y+3,sign*690],[x,y+3,sign*711],
                          [x,y+1,sign*716],[x,y-2,sign*720],[x,y-16,sign*720]])
        add(atlas,203,43,cap,loft(rings))
    # Torpedou cu rost negru, locaș de tragere și butuc de închidere.
    add(atlas,203,30,panel(-641,810,-379,6,69,423,5))
    lid = panel(-636,810,-379,10,64,417,4)
    recess = panel(-634,809,-213,14,48,66,4)
    add(atlas,203,43,lid-recess,panel(-633,821,-213,12,17,60,3))
    add(atlas,203,29,panel(-635,809,-213,2,46,64,3))
    add(atlas,203,32,cylinder((-629,811,-270),(-623,811,-270),11))
    add(atlas,203,30,cylinder((-624,811,-270),(-622,811,-270),8))
    add(atlas,203,45,panel(-622.5,811,-270,1.2,10,2,.8))
    for i in (211,493):
        vanes = []
        for side in (-1,1):
            dy = 18 if i==211 and side==1 else 0
            center = 655 if i==211 else 88
            for dz in ([-30,-14,2,18,34] if i==211 else [-39,-23,-7,9,25,41]):
                vanes.append(panel(-657-dy*.2,808+dy,side*(center+dz),18,49,2.1,.8))
        add(atlas,i,30,*vanes)
    return {203:'Cozoroc arcuit și capac de torpedou cu mâner încastrat și încuietoare',
            211:'Duze laterale cu lamele verticale de ghidare în spatele celor orizontale',
            493:'Duze centrale cu două rânduri de deflectoare încrucișate'}
