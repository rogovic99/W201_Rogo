"""Mâner manual cu profil rotunjit și schemă în relief. Cote estimate în mm."""
import numpy as np
from solid import loft, rounded, cylinder
from shapes import add


def update(a):
    a.parts(1044).clear()
    def section(y,x,l,w,r):
        u,v=rounded(l,w,r,14).T
        return np.c_[x+u,np.full(len(u),y),v]
    rows=[(644,-396,26,25,11),(648,-396,27,26,12),(651,-395,27,26,12),
          (652,-395,25,24,11),(654,-395,26,25,11),(660,-394,28,27,12),
          (674,-392,29,28,13),(686,-391,32,31,14),(697,-390,38,35,16),
          (708,-389,49,41,19),(719,-388,57,46,21),(729,-387,59,48,22),
          (737,-386,57,47,21),(743,-385,53,44,19),(747,-384,49,40,16),
          (750,-384,43,35,11),(751,-384,39,32,8)]
    add(a,1044,150,loft([section(*row) for row in rows]))
    add(a,1044,217,loft([section(750.9,-384,39,32,8),section(751.4,-384,38,31,8)]))
    add(a,1044,150,loft([section(751.3,-384,36.8,29.8,7.3),section(751.9,-384,36,29,7),
                         section(752.1,-384,34,27,6)]))
    add(a,1044,217,cylinder((-395,651,0),(-395,653,0),13.3,13.2,n=80))
    # Coordonate locale în planul superior, văzute dinspre scaune.
    marks=[]
    def line(path,r=.33):
        pts=[(-384+y,752.18,-x) for x,y in path]
        marks.extend(cylinder(p,q,r,n=12) for p,q in zip(pts,pts[1:]))
    line([(-10.5,4),(-10.5,0),(10.5,0),(10.5,-4)])
    for x in (-3.5,3.5):
        line([(x,-4),(x,4)])
    digits={
      'R':[(-1.5,2.4),(-1.5,-2.4),(.7,-2.4),(1.5,-1.7),(1.5,-.6),(.7,0),(-1.5,0),(0,0),(1.7,2.4)],
      '1':[(-1.2,-1.1),(0,-2.4),(0,2.4)],
      '2':[(-1.5,-1.5),(-.8,-2.4),(.7,-2.4),(1.5,-1.7),(1.5,-.7),(-1.5,2.4),(1.6,2.4)],
      '3':[(-1.5,-2.4),(1.4,-2.4),(-.5,-.3),(.8,-.3),(1.5,.4),(1.5,1.7),(.8,2.4),(-.8,2.4),(-1.5,1.8)],
      '4':[(.8,2.4),(.8,-2.4),(-1.7,1),(1.8,1)],
      '5':[(1.4,-2.4),(-1.4,-2.4),(-1.4,-.2),(.8,-.2),(1.5,.5),(1.5,1.7),(.8,2.4),(-.8,2.4),(-1.5,1.8)]}
    for i,key in enumerate('R12345'):
        x,y=-10.5+7*((i+1)//2),8.2*(-1 if i%2 else 1)
        line([(x+u,y+v) for u,v in digits[key]],.29)
    add(a,1044,216,*marks)
    return {1044:'Mâner conic, guler, placă rotunjită și schema R plus cinci trepte'}
