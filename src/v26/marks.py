"""Serigrafie vectorială în planul YZ. Coordonate locale spre dreapta și în sus."""
import numpy as np
from manifold3d import CrossSection, triangulate
from solid import loft, circle

# Trasee pe o grilă 4 × 6, cu segmente separate prin spații.
FONT = {
'0':'103041453616050110','1':'042620 1030','2':'04163645440040',
'3':'063645443323334241301001','4':'30360242','5':'460603334241301001',
'6':'453616050110304142331303','7':'064610','8':'133344453616050413 133342413010010213',
'9':'011030414536160504133344','A':'002640 1131','B':'000636454433033342413000',
'C':'4536160501103041','D':'00062645413000','E':'46060040 0333','F':'460600 0333',
'G':'45361605011030414323','H':'0006 4046 0343','I':'0646 2620 0040','J':'4641301001',
'K':'0006 0246 1340','L':'060040','M':'0006234640','N':'00064046','O':'103041453616050110',
'P':'00063645443303','Q':'103041453616050110 2240','R':'00063645443303 2340',
'S':'453616050413334241301001','T':'0646 2620','U':'060110304146','V':'062046',
'W':'0610233046','X':'0640 0046','Y':'062346 2320','Z':'06460040','/':'0046',
'-':'0343','.':'2021',':':'2122 2425','+':'0343 2125','>':'064300','<':'460340'}


class Ink:
    def __init__(self):
        self.items=[]

    def line(self,x,y,z,path,width=.4):
        for p,q in zip(path,path[1:]):
            u,v=np.subtract(q,p)
            length=np.hypot(u,v)
            if length<1.e-6:
                continue
            d=np.array([u,v])*width/(2*length)
            h=np.array([-d[1],d[0]])
            self.items.extend([[x,y+b,z-a] for a,b in (p-d-h,q+d-h,q+d+h,p-d+h)])

    def label(self,x,y,z,text,h,w=None):
        pitch=h*.94 if w is None else w
        for j,ch in enumerate(str(text)):
            for stroke in FONT.get(ch,'').split():
                path=[((int(u)-2)*pitch*.146,(int(v)-3)*h/6) for u,v in zip(stroke[::2],stroke[1::2])]
                self.line(x,y,z+((len(str(text))-1)/2-j)*pitch,path,h*.105)

    def apply(self,a,i,mat=216):
        # Reunim traseele coplanare înainte de triangulare, inclusiv colțurile literelor.
        strokes=np.asarray(self.items)
        for x in np.unique(strokes[:,0]):
            flat=strokes[strokes[:,0]==x,1:].reshape(-1,4,2)
            outlines=CrossSection(list(flat)).simplify(.004).to_polygons()
            yz=np.vstack(outlines)
            v=np.c_[np.full(len(yz),x),yz]
            f=triangulate(outlines)
            a.parts(i).append(a.primitive(mat,v,np.tile([1.,0.,0.],(len(v),1)),f))


def turn(y,z,profile):
    return loft([np.c_[np.full(72,x),circle(r,72)+[y,z]] for x,r in profile],closed=True)
