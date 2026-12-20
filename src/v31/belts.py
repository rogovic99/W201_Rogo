"""Centuri față W201. Coordonate glTF în mm, poziții estimate pe V30."""
import numpy as np
from solid import loft, rounded
from profiles import rim, pose, cylinder, packed
from hardware import retractor, guide, anchor, pin
from latch import latch


LABELS = {}
for offset,side in [(0,'stânga'),(8,'dreapta')]:
    LABELS.update({
        403+offset:f'Retractor {side} cu tambur, colivie, capace și cilindru lateral',
        404+offset:f'Chingă {side} cu retur, limbă perforată, opritor și pliu cusut',
        405+offset:f'Ghidaj {side} cu rolă, capac, pivot și șină perforată',
        406+offset:f'Ancoră {side} cu fantă, calotă și șurub de prag',
        407+offset:f'Închizătoare {side} cu buton gravat, tijă și glisieră'+(' și cablaj' if not offset else ''),
    })


def web(path):
    p = np.array(path,float)
    for _ in range(2):
        a,b = p[:-1],p[1:]
        p = np.vstack([p[0],np.stack([.75*a+.25*b,.25*a+.75*b],axis=1).reshape(-1,3),p[-1]])
    # Lizieră țesută, cu câte un cordon discret pe ambele margini.
    edge = rounded(46,1.58,.44,4)
    ribs = np.array([[22,.79],[21.5,.91],[21,.79],[20,.79],[19.4,.89],[19,.79]])
    top = np.vstack([ribs,ribs[::-1]*[-1,1]])
    profile = np.vstack([edge[:4],top,edge[4:12],-top,edge[12:]])
    rings = []
    for k,(q,t) in enumerate(zip(p,np.gradient(p,axis=0))):
        t /= np.linalg.norm(t)
        x = np.array([1.,0,0])-t*t[0]
        x /= np.linalg.norm(x)
        depth = profile[:,1:]
        if k in (0,len(p)-1):
            depth = depth.clip(-.79,.79)
        rings.append(q+profile[:,:1]*x+depth*np.cross(t,x))
    return loft(rings)


def shoulder():
    # Retur în montant, întoarcere pe rolă și coborâre pe lângă spătar.
    path = [[219,499,762.6],[219,531,762],[219,620,749],[221,664,727],
            [221,775,699],[219,840,683],[214,907,650],[214,980,619],
            [218,1023,593],[218,1036,566],[217,1040,550],[216,1040,543],
            [216,1039,539],[216,1036,536],[216,1028,535],[212,1005,545],[196,974,560],
            [167,924,579],[154,856,610],[151,791,638],[150,755,652.5],
            [150,743,653],[150,740,652.5],[150,739,649],[150,739,644],
            [150,738,641],[150,735,639.6],[150,732,641],[150,731,644],
            [150,731,650],[150,729,653],[150,725,655],[150,716,659],[151,640,669],[150,542,674],
            [146,453,683],[142,370,698],[140,319,713],[140,294,715],
            [140,285,716],[140,281,717],[140,280,720],[140,281,723],
            [140,286,724],[140,294,723],[140,319,716],[142,362,703.6]]
    # Cusăturile scurte urmăresc curbura.
    stitches = []
    for j in range(5):
        h = 326+5*j
        for k in range(9):
            x = 122+k*4.4+.046*(h-319)
            z = 710.23-.323*(h-326)+.001*(h-326)**2
            stitches.append(cylinder([x,h,z],[x+3.1,h,z],.41,n=8))
    def tongue(s):
        return pose(s,[150,735,648],[1,0,0],[0,0,-1])
    # Axa locală Y arată în jos. Carcasa se strânge în jurul gâtului limbii.
    tip = rim(20,46,7,3).translate([0,24,0])-rim(10,20,3,7).translate([0,32,0])
    plate = rim(60,27,6,3)-rim(49,12,3,8)
    grip = rim(63,30,6,6)-rim(50,13,3,12)
    root = rim(34,13,5,5).translate([0,16,0])
    bar = cylinder([-27,0,3.8],[27,0,3.8],3.4)
    label = pose(rim(40,38,2,1.4),[144,386,693.9],[1,0,0],[0,.18,1])
    return {63:[web(path)],
            32:[tongue(tip+plate)],
            20:[tongue(grip+root),tongue(bar),label],
            30:[pin(150,719,655,662,4.4),pin(150,719,654,656,5),*stitches]}


def update(atlas):
    for i,make in enumerate((retractor,shoulder,guide,anchor,latch),403):
        parts = packed(make())
        for sign,k in [(1,0),(-1,8)]:
            if k and i==407:
                parts = packed(latch(driver=False))
            scale = [1,1,sign]
            atlas.parts(i+k)[:] = [atlas.primitive(mat,v*scale,n*scale,f[:,::sign])
                                   for mat,(v,n,f) in parts.items()]
    return LABELS
