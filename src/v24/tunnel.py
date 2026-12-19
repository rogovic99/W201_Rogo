"""Placa schimbătorului, vedere de sus. X spre frâna de mână, Z spre șofer."""
import numpy as np
from solid import cylinder, mesh, rounded, loft, sweep, circle, merge
from shapes import add
from console import slab

# Centre, lungimi și lățimi după fotografiile rectificate prin raportul laturilor.
CUTS = [(-465,z,104,21,3) for z in (-65,65)]+[
    (-493,39,45,21,3),(-493,0,45,45,5),(-493,-39,45,20,3),(-388,0,136,88,17)]


def plate(a):
    s = slab(-415,0,222,178,557,5,7)
    for x,z,l,w,r in CUTS:
        s -= slab(x,z,l,w,552,20,r)
    v,n,f = mesh(s,18)
    v[:,2] *= 1-.055*(v[:,0]+526)/222*np.clip((abs(v[:,2])-78)/9,0,1)
    uv = np.c_[.5-v[:,2]/180,(v[:,0]+528)/226]
    a.parts(481).append(a.primitive(221,v,n,f,uv=uv))
    rim = slab(-415,0,235,192,551,14,10)-slab(-415,0,221,177,547,24,7)
    v,n,f = mesh(rim)
    v[:,2] *= 1-.055*(v[:,0]+526)/222
    a.parts(481).append(a.primitive(35,v,n,f))
    # Joystick în locaș central, cu burduf pătrat și punct de reper.
    add(a,481,30,slab(-493,0,47,47,557,7,5)-slab(-493,0,37,37,560,12,5),
        slab(-493,0,36,36,558,4,5))
    add(a,481,215,loft([np.c_[u-493,np.full(len(u),h),v]
                         for h,w,r in [(561,31,6),(564,29,6),(568,20,5),(571,14,4)]
                         for u,v in [rounded(w,w,r).T]]))
    add(a,481,30,slab(-493,0,13,13,569,14,4))
    add(a,481,46,cylinder((-493,582.7,0),(-493,583.4,0),1.6,n=16))


def outline(a,i,x,z,points,h=571.6,r=.43):
    path = [(x+u,h,z+w) for u,w in points]
    add(a,i,46,*(cylinder(p,q,r,n=8) for p,q in zip(path,path[1:])))


def switches(a):
    for i in [494,497,979]:
        a.parts(i).clear()
    for z in (65,-65):
        add(a,497,30,slab(-465,z,106,22,555,10,3))
        add(a,497,215,slab(-465,z,17,17,564,3,2))
        for x in (-491,-439):
            add(a,497,30,slab(x,z,34,20,563,8.6,3))
            outline(a,497,x,z,[(5,-5),(5,5),(-1,5),(-5,1),(-5,-5),(5,-5)])
            outline(a,497,x,z,[(1,-5),(1,5)])
            for side in (-1,1):
                arrow=[(9,-2),(11,-2),(11,-4),(14,0),(11,4),(11,2),(9,2),(9,-2)]
                outline(a,497,x,z,[(side*u,w) for u,w in arrow])
    add(a,494,30,slab(-493,39,46,22,550,15,3))
    add(a,494,38,slab(-493,39,34,20,564,8,3))
    outline(a,494,-493,39,[(-11,0),(-2,6),(-2,-6),(-11,0)],572,.64)
    # Rola faderului stă îngropată între cele două pictograme de difuzor.
    add(a,979,30,slab(-493,-39,46,21,555,9,3))
    add(a,979,215,cylinder((-493,558,-45),(-493,558,-33),12,n=40))
    add(a,979,29,*(cylinder((-493+12*np.sin(t),558+12*np.cos(t),-45),
                           (-493+12*np.sin(t),558+12*np.cos(t),-33),.47,n=10)
                     for t in np.linspace(-1,1,17)))
    for side in (-1,1):
        outline(a,979,-493,-39,[(side*u,w) for u,w in [(14,-5),(17,-2),(19,-2),(19,2),(17,2),(14,5),(14,-5)]],564)
    add(a,979,216,slab(-493,-39,2,11,569.6,1,.4))


def boot(a):
    # La baza manșonului pielea se întoarce înăuntru, apoi urcă strâns pe tijă.
    rings = []
    for y,x,l,w,r,fold in [(557,-388,133,86,16,0),(563,-388,136,89,17,0),
                            (568,-388,133,87,18,1),(573,-388,125,81,18,2),
                            (574,-389,115,74,19,3),(569,-390,102,65,21,4),
                            (566,-392,89,56,22,4),(571,-395,73,50,21,5),
                            (581,-399,61,46,18,4),(599,-404,50,42,16,2),
                            (622,-402,43,38,13,1),(645,-399,37,34,12,0),
                            (651,-397,35,32,12,0)]:
        u,v = rounded(l,w,r,16).T
        phi = np.arctan2(v,u)
        d = fold*np.cos(4*phi+.8)
        rings.append(np.c_[x+u+d*np.cos(phi),y+fold*np.sin(3*phi+.6),v+d*np.sin(phi)])
    add(a,481,68,loft(rings))
    add(a,481,30,slab(-388,0,140,92,556,8,18)-slab(-388,0,132,84,550,20,15))
    for j in (7,23,39,55):
        path = np.array([r[j] for r in rings[1:]])
        add(a,481,218,sweep(path,circle(.57,8),up=(0,0,1)))


def update(a):
    a.parts(481)[:] = a.parts(481)[:1]
    plate(a)
    switches(a)
    boot(a)
    # Racorduri laterale dintr-o singură bucată, tavă față și despărțitor longitudinal.
    for sign in (-1,1):
        add(a,481,35,loft([np.c_[np.full(len(u),x),y+u,sign*z+v]
                           for x,y,z,h in [(-640,575,113,80),(-605,575,110,66),(-555,566,103,40),
                                           (-527,557,98,24),(-405,555,94,20),(-307,554,89,22),
                                           (-247,544,83,42),(-196,538,78,54)]
                           for u,v in [rounded(h,12,5).T]]))
    for i in (483,484):
        a.parts(i).clear()
    for i,x,z,l,w in [(483,-573,0,81,192),(484,-249,0,96,145)]:
        v,n,f = mesh(slab(x,z,l,w,557,4,4))
        a.parts(i).append(a.primitive(69,v,n,f,uv=np.c_[.025+v[:,2]/23000,.02+(v[:,0]-x)/23000]))
    add(a,481,35,slab(-249,0,102,156,520,39,8),
        slab(-249,0,109,158,553,16,9)-slab(-249,0,98,147,550,25,5),
        slab(-249,-32,102,6,558,15,2))
    return {481:'Placă alungită cu șase locașuri, comandă centrală oglindă și manșon cu fald întors',
            483:'Tavă mochetată sub scrumieră',484:'Căptușeală sub frâna de mână',
            497:'Două blocuri longitudinale a câte două taste cu săgeți și geam',
            494:'Basculă roșie la stânga joystickului',979:'Rolă striată la dreapta joystickului'}
