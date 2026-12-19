"""Ramele ușilor 1200–1203, chederele 314–320 și 698–707 și montanții de geam 1409/1410.

În V16, 13 mm din tabla ramei erau atribuiți greșit nodurilor „Ghidaj și garnituri geam”: ușa izolată avea găuri.
Triunghiurile se întorc neschimbate la ușă. Chederele se refac pe conturul real al deschiderii, măsurat pe ușă,
în jgheabul de 8–14 mm dintre tablă și geam. Montantul geamului fix apare la X 777 mm în desenul cotat
references/1990_Mercedes-Benz-190_W201-012.gif și în fotografiile 11, 15 și 16 din galeria 190 D 1992.
Secțiunile de cauciuc și lățimea montantului sunt estimări.
"""
import numpy as np
from PIL import Image, ImageDraw

from solid import box, loft, merge, mesh, ray_depth, shade

RUBBER, SATIN = 14, 185
# ușă: (geam, garnituri, canal), centrul razelor, montant nou
DOORS = {1200: (697, 698, 314, (-180, 1040), None), 1201: (700, 701, 316, (-180, 1040), None),
         1202: (703, 704, 318, (650, 1050), 1409), 1203: (706, 707, 320, (650, 1050), 1410)}
BAR_X, BAR = 777., 15.
SCALE = 4                            # pixeli pe mm la măsurarea conturului
OUTER = [(.3, .0), (.3, 1.), (1.2, .85), (4.6, .72), (7.6, .5), (9.2, .26), (9.2, .04), (8.6, .0)]   # (spre geam mm, 0 geam … 1 tablă)


def triangles(atlas, i, materials=None):
    return np.concatenate([atlas.mesh(p)[0][atlas.mesh(p)[1]].astype(float)*1000 for p in atlas.parts(i)
                           if materials is None or p['material'] in materials])


def contour(t, center):
    """Conturul deschiderii geamului în plan (X, Y), în sens trigonometric, la pas de circa 4 mm."""
    x0, y0, x1, y1 = -950, 820, 1260, 1360
    im = Image.new('1', ((x1-x0)*SCALE, (y1-y0)*SCALE))
    draw = ImageDraw.Draw(im)
    for q in t:
        draw.polygon([((x-x0)*SCALE, (y-y0)*SCALE) for x, y in q[:, :2]], fill=1, outline=1)
    solid = np.array(im)
    out = []
    for th in np.linspace(0, 2*np.pi, 2880, endpoint=False):
        r = np.arange(0, 900, .25)
        px = ((center[0]+r*np.cos(th)-x0)*SCALE).astype(int)
        py = ((center[1]+r*np.sin(th)-y0)*SCALE).astype(int)
        ok = (px >= 0) & (py >= 0) & (px < im.size[0]) & (py < im.size[1])
        hit = np.where(solid[py[ok], px[ok]])[0]
        out.append(r[ok][hit[0]] if len(hit) else np.nan)
    r = np.array(out)
    k = np.isnan(r)
    r[k] = np.interp(np.where(k)[0], np.where(~k)[0], r[~k])
    # razele trecute prin crăpături de sub 1 mm se elimină cu un filtru median
    r = np.median([np.roll(r, s) for s in range(-7, 8)], axis=0)
    th = np.linspace(0, 2*np.pi, 2880, endpoint=False)
    p = np.c_[center[0]+r*np.cos(th), center[1]+r*np.sin(th)]
    p = resample(p, .5)
    k = np.exp(-.5*(np.arange(-24, 25)*.5/4)**2)
    k /= k.sum()
    p = np.c_[[np.convolve(np.r_[p[-24:, j], p[:, j], p[:24, j]], k, 'valid') for j in (0, 1)]].T
    return resample(p, 4)


def resample(p, step):
    q = np.vstack([p, p[:1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    k = np.linspace(0, s[-1], max(int(s[-1]/step), 3), endpoint=False)
    return np.c_[np.interp(k, s, q[:, 0]), np.interp(k, s, q[:, 1])]


def fit(points, degree=3):
    """Suprafață polinomială z(x, y) prin puncte, cu respingerea valorilor izolate."""
    c, s = points[:, :2].mean(0), points[:, :2].std(0)+1
    def basis(q):
        x, y = ((q-c)/s).T
        return np.c_[[x**i*y**j for i in range(degree+1) for j in range(degree+1-i)]].T
    keep = np.ones(len(points), bool)
    for _ in range(6):
        k, *_r = np.linalg.lstsq(basis(points[keep, :2]), points[keep, 2], rcond=None)
        e = np.abs(basis(points[:, :2])@k-points[:, 2])
        keep = e < max(1.2, 3*np.median(e[keep]))
    return lambda q: basis(np.atleast_2d(q))@k


def inward(p):
    t = np.roll(p, -1, 0)-np.roll(p, 1, 0)
    t /= np.hypot(*t.T)[:, None]
    return np.c_[-t[:, 1], t[:, 0]]      # sens trigonometric: interiorul e la stânga


def strip(p, m, skin, glass, profile, side):
    """Bandă închisă pe un segment al conturului. Profilul merge de la geam (0) spre tablă (1)."""
    rings = []
    for q, k in zip(p, m):
        ring = []
        z1 = skin(q)[0]-1.1
        for u, w in profile:
            xy = q+k*u
            g = glass(xy)[0]+.35
            ring.append((*xy, side*(g+(max(z1, g+3)-g)*w if w >= 0 else g+w)))
        rings.append(ring)
    return loft(rings)


def blend(atlas, i, fragments):
    """Fragmentele revin la ușă pe aceleași vârfuri. Normala și umbrirea se iau de la vârful comun al ușii,
    altfel rămân pete mai deschise lângă mânere."""
    own = [atlas.data_of(p) for p in atlas.parts(i) if p['material'] == 15 and 'COLOR_0' in p['attributes']]
    v, n, color = (np.vstack([d[k] for d in own]) for k in (0, 1, 3))
    out = []
    for p in fragments:
        fv, fn, ff, fc, _ = atlas.data_of(p)
        for a in range(len(fv)):
            near = np.where(np.abs(v-fv[a]).max(1) < .06)[0]
            if len(near):
                k = near[np.argmax(n[near]@fn[a])]
                if n[k]@fn[a] > .8:
                    fn[a], fc[a] = n[k], color[k]
        out.append(atlas.primitive(15, fv, fn, ff, fc))
    return out


def door(atlas, i):
    glass_id, seal_id, channel_id, center, bar_id = DOORS[i]
    side = 1 if i % 2 else -1
    fragments = [p for p in atlas.parts(seal_id) if p['material'] == 15]
    assert len(fragments) == len(atlas.parts(seal_id))
    atlas.parts(i).extend(blend(atlas, i, fragments))
    skin_t = triangles(atlas, i, (15, 22))
    skin_t = skin_t[skin_t[:, :, 1].max(1) > 840]
    outer = skin_t*[1, 1, side]
    glass_t = triangles(atlas, glass_id)*[1, 1, side]
    p = contour(skin_t, center)
    m = inward(p)
    samples = []
    paint = triangles(atlas, i, (15,))*[1, 1, side]
    paint = paint[paint[:, :, 1].max(1) > 840]
    for q, k in zip(p, m):
        z = ray_depth(paint, 2, *(q-k*1.5), 1)
        if np.isfinite(z):
            samples.append((*q, z))
    skin = fit(np.array(samples))
    g = glass_t.reshape(-1, 3)
    glass = fit(np.unique(g.round(2), axis=0))
    low = p[:, 1].min()
    floor = fit_line = np.polyfit(*p[p[:, 1] < low+45].T, 1)
    bottom = p[:, 1] < np.polyval(floor, p[:, 0])+7
    start = np.where(~bottom & np.roll(bottom, 1))[0]
    start = start[0]
    p, m, bottom = (np.roll(a, -start, 0) for a in (p, m, bottom))
    n = np.where(~bottom)[0].max()+1
    inner = [(.4, -.75), (.4, -7.5), (2.4, -7.5), (2.4, -3.2), (7.2, -2.6), (7.6, -1.6), (7.2, -.75)]
    frame = [strip(p[:n+1], m[:n+1], skin, glass, OUTER, side), strip(p[:n+1], m[:n+1], skin, glass, inner, side)]
    waist = [strip(np.vstack([p[n:], p[:1]]), np.vstack([m[n:], m[:1]]), skin, glass, OUTER, side)]
    atlas.parts(channel_id)[:] = [atlas.primitive(RUBBER, *merge(*map(mesh, frame)))]
    atlas.parts(seal_id)[:] = [atlas.primitive(RUBBER, *merge(*map(mesh, waist)))]
    out = {i: 'Rama completă: tabla atribuită greșit geamului a revenit la ușă',
           channel_id: 'Cheder continuu pe conturul măsurat al ramei, cu buză exterioară și canal interior',
           seal_id: 'Cheder de prag al geamului, pe marginea de jos a deschiderii'}
    if bar_id:
        k = np.abs(p[:, 0]-BAR_X) < 60
        hi, lo = p[k & (p[:, 1] > center[1])], p[k & (p[:, 1] < center[1])]
        top = np.interp(BAR_X, *hi[np.argsort(hi[:, 0])].T)-1
        bot = np.interp(BAR_X, *lo[np.argsort(lo[:, 0])].T)+1
        def column(profile, trim=0.):
            rings = []
            for y in np.linspace(bot+trim, top-trim, 40):
                gz = glass((BAR_X, y))[0]
                rings.append([(BAR_X+u, y, side*(gz+w)) for u, w in profile])
            return mesh(loft(rings))
        h = BAR/2
        metal = [(-h, .5), (-h, 4.6), (-h+1, 5.6), (h-1, 5.6), (h, 4.6), (h, .5)]
        back = [(-h, -.5), (h, -.5), (h, -9), (-h, -9)]
        lips = [[(s*h, .45), (s*h, 3.6), (s*(h+4.5), 2.4), (s*(h+6.2), .9), (s*(h+6.2), .45)] for s in (-1, 1)]
        atlas.parts(bar_id)[:] = [atlas.primitive(SATIN, *merge(column(metal), column(back, 10))),
                                  atlas.primitive(RUBBER, *merge(*map(column, lips)))]
        out[bar_id] = 'Montant vertical între geamul mobil și geamul fix, cu două chedere'
    return out


def update(atlas):
    out = {}
    for i in DOORS:
        out.update(door(atlas, i))
    return out
