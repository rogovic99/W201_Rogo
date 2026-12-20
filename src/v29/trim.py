"""Tapițeria banchetei. X spre spate, Y în sus, Z spre stânga, în mm."""
import numpy as np

# Stație, față, dos, semilățime, vipușcă, sprijin lateral (estimări în docs/V29.md).
CUSHION = [
    (502,583,583,481,583,0),(502.4,586,573,487,583,1),(505,599,539,508,582,2),
    (512,612,489,533,582,5),(523,620,451,554,581,9),
    (542,625,443,578,580,13),(566,627,459,602,579,16),
    (596,626,476,625,576,18),(635,621,478,642,569,21),
    (680,611,479,650,561,23),(726,600,480,648,552,26),
    (770,590,481,639,545,28),(810,581,486,619,540,28),
    (843,576,492,599,539,26),(865,574,499,590,541,24),
    (895,572,512,584,546,20),(916,573,527,578,552,15),
    (931,576,543,571,560,11),(945,579,553,562,566,7),
    (957,581,563,549,573,3),(966,578,578,533,578,0)]
BACK = [
    (567,960,960,525,960,0),(572,944,971,535,954,4),
    (585,935,986,550,950,10),(606,935,1015,569,954,14),
    (632,949,1065,583,972,18),(670,970,1115,593,994,24),
    (716,993,1147,603,1012,28),(768,1018,1172,606,1035,30),
    (825,1048,1200,606,1064,29),(885,1081,1230,604,1097,24),
    (944,1116,1257,601,1135,18),(986,1141,1276,597,1163,12),
    (1012,1158,1287,594,1179,8),(1020,1164,1291,592,1186,6),
    (1023,1166,1292,591,1188,5),(1026,1167,1294,590,1190,5),
    (1035,1173,1298,586,1197,4),(1052,1183,1306,580,1207,3),
    (1070,1196,1310,572,1221,2),(1084,1208,1308,563,1237,1),
    (1095,1225,1299,552,1250,0),(1101,1243,1284,541,1257,0),
    (1103,1263,1263,527,1263,0)]

# Patru canale în fiecare inserție plus cusătura de lângă centrul neted.
LINES = np.array([.153,.305,.455,.605,.755])


def surface(backrest):
    station,face,back,width,seam,wing = np.array(BACK if backrest else CUSHION,float).T[:,:,None]
    samples = np.r_[np.linspace(0,.96,121),.965,.97,.975,.98,.985,.989,.995,.998,1]
    for g in LINES:
        samples = np.r_[samples[abs(samples-g)>.029],g+np.array([-.028,-.016,-.009,-.004,-.002,0,.002,.004,.009,.016,.028])]
    u = np.unique(np.r_[-samples,samples])[None,:]
    r = abs(u)
    t = (station-station[0])/(station[-1]-station[0])
    fade = np.clip(abs(face-back)/65,0,1)
    ditch = sum(np.exp(-((r-g)/.009)**2) for g in LINES)
    crown = np.where((r>.153)&(r<.755),5*np.sin(np.pi*(r-.155)/.15)**2,0)
    outer = np.exp(-((r-.873)/.119)**2)
    inner = np.exp(-((r-.214)/.086)**2)
    z = width*u
    if backrest:
        # La umeri, linia de închidere se arcuiește spre montanți.
        bend = (8-25*((np.maximum(r,.153)-.48)/.48)**2-39*r**12)*np.exp(-((station-1023)/45)**2)
        axis = station+bend+(1-2*t)*r**8*12
        shift = .52*bend
        channel = np.clip((1024-station)/19,0,1)
        welt = np.exp(-((station-1023)/4)**2)
        relief = wing*(.56*outer+.68*inner)+fade*((crown-10*ditch)*channel-3*welt)
        # Joc la chingile laterale și la închizătoarele din mijloc.
        relief -= fade*(19*outer*np.exp(-((station-733)/125)**2)
                        +11*np.exp(-((abs(z)-126)/66)**4)*np.clip((695-station)/65,0,1))
        top = seam+shift+np.sqrt(1-r**16)*(face-seam-relief)
        bottom = seam+shift+np.sqrt(1-r**22)*(back-seam)
        # Nervurile negative din spuma turnată se opresc sub traversa superioară.
        ribs = sum(np.exp(-((r-g)/.024)**4) for g in (.235,.45,.72))
        bottom -= (11*ribs+5*np.exp(-((r-.895)/.029)**2))*np.clip((station-670)/75,0,1)*np.clip((1035-station)/63,0,1)
        bottom += 3*np.exp(-((station-1052)/12)**2)*np.clip((.97-r)/.08,0,1)
        # Baza se retrage în jurul trecerilor de centură, inclusiv sub catarame.
        tuck = np.clip((694-station)/63,0,1)*(
            51*np.exp(-(abs(z)/193)**10)+36*np.exp(-((abs(z)-570)/56)**4))
        top += tuck
        bottom += tuck
        # Podeaua 1113 urcă peste punte. Marginea inferioară o urmărește.
        def above_floor(x):
            floor = np.interp(x,[925,944,957,975,1000,1050,1100,1150],[516,542,554,570,588,612,623,630])
            return 6*np.logaddexp(axis/6,(floor+3+.34*(axis-567))/6)
        v = np.stack([top,above_floor(top),z],axis=-1)
        other = np.stack([bottom,above_floor(bottom),z],axis=-1)
    else:
        # Colțurile frontale fug spre uși. Degajările posterioare primesc cataramele.
        notch = np.exp(-((abs(z)-125)/60)**6)
        axis = station+(21*r**3+19*np.exp(-(r/.215)**2))*(1-t)**3-27*notch*t**7
        tongue = np.exp(-(abs(z)/72)**10)*t**10
        axis += 27*tongue
        crown += 7*np.exp(-(r/.14)**4)
        relief = wing*(outer+.63*inner)+fade*(crown-10*ditch)
        top = seam+np.sqrt(1-r**14)*(face-seam+relief)
        bottom = seam+np.sqrt(1-r**12)*(back-seam)
        bottom += np.sqrt(1-r**12)*fade*np.maximum(0,491-back)*np.exp(-(r/.232)**8)
        top += 16*tongue
        bottom += 16*tongue
        v = np.stack([axis,top,z],axis=-1)
        other = np.stack([axis,bottom,z*(1-.035*fade*np.sqrt(1-r**8))],axis=-1)
    return skins(v,other,u,station,backrest)


def skins(v,other,u,station,backrest):
    """Închidere pe contur comun, cu normale continue peste limitele materialelor."""
    rows,cols = v.shape[:2]
    grid = np.arange(rows*cols).reshape(rows,cols)
    reverse = grid.copy()
    reverse[1:-1,1:-1] = grid.size+np.arange((rows-2)*(cols-2)).reshape(rows-2,cols-2)
    points = np.vstack([v.reshape(-1,3),other[1:-1,1:-1].reshape(-1,3)])
    faces,materials = [],[]
    for skin in (grid,reverse):
        a,b,c,d = [x.ravel() for x in (skin[:-1,:-1],skin[:-1,1:],skin[1:,1:],skin[1:,:-1])]
        flip = np.zeros(len(a),bool)
        flip[[cols-2,-(cols-1)]] = True
        triangles = np.vstack([np.where(flip[:,None],np.c_[a,b,d],np.c_[a,b,c]),
                               np.where(flip[:,None],np.c_[b,c,d],np.c_[c,d,a])])
        faces.append(triangles if skin is grid else triangles[:,::-1])
        mid = abs((u[0,1:]+u[0,:-1])/2)
        mat = np.full((rows-1,cols-1),192)
        if skin is grid:
            mat[:,mid>.153] = 220
            for g in LINES:
                mat[:,abs(mid-g)<.002] = 192
            mat[:,mid>.998] = 193
            if backrest:
                mat[station[:-1,0]>=1023] = 192
                mat[station[:-1,0]==1020] = 193
            else:
                mat[0] = 193
        elif backrest:
            mat[(station[:-1]>=632)&(station[:-1]<1035)&(mid<.94)] = 222
            mat[(station[:-1]>=1035)&(station[:-1]<1070)&(mid<.96)] = 21
        else:
            mat[(station[:-1]>=566)&(station[:-1]<865)&(mid<.887)] = 222
        materials.append(np.tile(mat.ravel(),2))
    faces = np.vstack(faces)
    a,b,c = points[faces].transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    assert (normal*a).sum()>0
    normals = np.zeros_like(points)
    for indices in faces.T:
        np.add.at(normals,indices,normal/np.linalg.norm(normal,axis=1)[:,None])
    normals /= np.linalg.norm(normals,axis=1)[:,None]
    def arc(profile):
        return np.r_[0,np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))]
    length = arc(v[:,cols//2])
    across = np.array([arc(row) for row in v])
    across -= across[:,cols//2,None]
    mapped = np.stack([.5+across/1480,.9-np.broadcast_to(length[:,None],(rows,cols))/1480],axis=2)
    uv = np.vstack([mapped.reshape(-1,2),mapped[1:-1,1:-1].reshape(-1,2)])
    return points,normals,faces,np.concatenate(materials),uv
