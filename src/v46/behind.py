"""Ce se leagă în spatele bordului și sub consolă: canale de aer, cabluri, conectori, contrafișe, cotiera.

Piesele sunt cele vechi, aduse la capetele noi. Traseele sunt estimate: fotografiile arată bordul montat, nu ce este în spatele lui.
"""
import numpy as np
import clear
import dash
import post
import routes
from console import tilted
from dash import FRONT, affine, carry, ease
from shop import *


def bounds(atlas, i):
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(i)])
    return v.min(0), v.max(0)


def ducts(atlas, text):
    """Canalele laterale urcă la duzele noi și trec pe sub difuzoare; fantele de dezaburire primesc canalul lor."""
    def side(v):
        a = np.abs(v[:, 2])
        far = ease((a-430)/110)
        near = ease((v[:, 0]+748)/58)
        return v+np.c_[-13*far*near, far*(46*near-(1-near)*(8+.4*(v[:, 1]-805))), -np.sign(v[:, 2])*26*far]
    for i in (449, 451, 452):
        clear.warp(atlas, i, side)
        text[i] = 'Capătul urcat la duza nouă, cu trecere pe sub difuzor'

    def defrost(v):
        a = np.abs(v[:, 2])
        dx = np.interp(a, *[q[len(q)//2:] for q in FRONT])+107+906
        far = ease((a-275)/40)
        rise = 17*np.maximum(ease((v[:, 1]-842)/7), far)                 # întâi iese din deschiderea traversei, apoi se întinde spre fante
        return v+np.c_[dx*np.maximum(ease((v[:, 1]+rise-853)/7), far), rise, 0*rise]
    clear.warp(atlas, 448, defrost)
    text[448] = 'Gurile aduse sub fantele arcuite de dezaburire'


def cover(atlas, text):
    """Capacul de sub bord: marginea dinspre scaun urcă la flanșa nouă a bordului."""
    def move(v):
        w = np.clip((v[:, 0]+950)/257, 0, 1)
        return v+np.c_[45*w, 40*w, 0*w]
    clear.warp(atlas, 210, move)
    text[210] = 'Marginea din spate urcată la flanșa bordului'


def struts(atlas, text):
    post.shifted(atlas, 1181, lambda v: v-[0, 0, 26.])
    text[1181] = 'Mutată odată cu coloana'

    def strut(v):                                                    # trece prin interiorul ramei, până la tunelul coborât
        y = np.where(v[:, 1] < 760, 758-(758-v[:, 1])*(758-484)/(758-509), v[:, 1])
        return np.c_[v[:, 0]-15, y, v[:, 2]+48]
    post.shifted(atlas, 1182, strut)
    text[1182] = 'Mutată în interiorul ramei consolei, până la tunelul coborât'


def cables(atlas, text):
    # Antena trece prin fața flancului ramei.
    respan_aerial = [(-872, 670, 269), (-858, 668, 240), (-843.5, 666.5, 222), (-828, 665, 205), (-813, 663.5, 186), (-800, 662, 165), (-792.5, 661, 138), (-788, 660, 110), (-787, 660, 85), (-787, 660, 62)]
    routes.respan(atlas, 1189, routes.material_of(atlas, 1189, 'Cablaj'), respan_aerial,
                  [(-872, 670, 269), (-864, 675, 243), (-850, 686, 213), (-845, 690, 180), (-829, 690, 153), (-814, 685, 129), (-805, 680, 100), (-797, 672, 74), (-787, 660, 62)], 3.1, 9, 16)
    text[1189] = 'Trece prin fața flancului ramei consolei'

    def flaps(v):                                                    # cablurile clapetelor rămân între flancuri
        k = np.where(np.abs(v[:, 2]) > 100, 100+(np.abs(v[:, 2])-100)*.42, np.abs(v[:, 2]))
        return np.c_[v[:, :2], np.sign(v[:, 2])*k]
    post.shifted(atlas, 444, flaps)
    text[444] = 'Adus pe rama nouă; cablurile rămân între flancuri'

    def loom(v):                                                     # cablajul trece prin fața cutiei torpedoului
        w = ease((-120-v[:, 2])/50)*ease((v[:, 2]+385)/45)*ease((v[:, 1]-700)/40)
        return v+np.c_[-62*w, 14*w, 0*w]
    clear.warp(atlas, 270, loom)
    text[270] = 'Ocolește cutia torpedoului'

    def brake(v):
        w = ease((v[:, 1]-400)/100)*ease((180-v[:, 0])/120)
        return v+np.c_[100*w, -70*w, 40*w]
    clear.warp(atlas, 663, brake)
    text[663] = 'Pornește din capătul de jos al manetei mutate'

    # Antrenarea kilometrajului: mai scurtă, ca piulița și cotul cablului să încapă sub tunel.
    def drive(v):
        t = np.clip((-50-v[:, 2])/59, 0, 1)
        return np.c_[v[:, 0], v[:, 1]-9*t, v[:, 2]+23.6*t]
    carry(atlas, 521, drive, np.diag([1, 1, .6]))
    post.shifted(atlas, 81, lambda v: v+[0, -9., 24.5])
    def tail(v):
        w = ease((v[:, 0]+665)/14)
        return v+np.c_[0*w, -9*w, 40*w]
    clear.warp(atlas, 80, tail)
    old = [(-862, 527, 88), (-845, 519, 77), (-820, 511, 56), (-795, 507, 32), (-770, 506, 8), (-745, 505, -22), (-720, 505, -50), (-700, 500, -70), (-670, 488, -97), (-656, 477, -80), (-645, 466, -75)]
    new = [(-862, 527, 88), (-845, 517, 78), (-815, 503, 54), (-770, 491, 22), (-725, 483, -14), (-690, 477, -45), (-665, 473, -65), (-645, 466, -75)]
    parts = [p['material'] for p in atlas.parts(80)]
    routes.respan(atlas, 80, max(set(parts), key=parts.count), old, new, 3.6, 12)
    text[521] = 'Partea din afara cutiei scurtată, ca să încapă sub tunel'
    text[81] = 'Urmează antrenarea'
    text[80] = 'Porțiunea de sub tunel trece peste cutie, pe sub tavanul coborât'


def plugs(atlas, text):
    """Conectorii stau în spatele aparatelor lor."""
    p, = atlas.parts(500)
    v, n, f, c, t = atlas.data_of(p)
    radio = bounds(atlas, 978)
    back, mid = radio[0][0], (radio[0][1]+radio[1][1])/2
    rear = lambda i: (lambda b: np.array([b[0][0], (b[0][1]+b[1][1])/2, (b[0][2]+b[1][2])/2]))(bounds(atlas, i))
    goal = {(-692, 580, -65): rear(496)+[-4, 0, 0], (-659, 867, 119): rear(498)+[-6, 0, 0], (-651, 585, 30): [back-5, mid-6, 52], (-651, 655, 0): [back-5, mid-6, 8],
            (-649, 750, 111): tilted(758)[:, 3]+[-46, 4, 0], (-493, 547, 39): rear(494)*[0, 0, 1]+[(bounds(atlas, 494)[0][0]+bounds(atlas, 494)[1][0])/2, bounds(atlas, 494)[0][1]-5, 0]}
    keys = np.array(list(goal), float)
    who = np.linalg.norm(v[:, None]-keys[None], axis=2).argmin(1)
    out = v+(np.array(list(goal.values()), float)-keys)[who]
    atlas.g['meshes'][atlas.g['nodes'][500]['mesh']]['primitives'] = [atlas.primitive(p['material'], out, n, f, c, t)]
    text[500] = 'Fiecare conector mutat în spatele aparatului lui'
    post.shifted(atlas, 491, lambda v: v-[0, 50., 0])
    text[491] = 'Sub fundul tăvii, pe tunelul coborât'


def armrest(atlas, text):
    move, m = affine(1., (175., 620., 0.), (175., 620., 0.), -7.5)
    carry(atlas, 502, move, m)
    text[502] = 'Ridicată cu 7,5° în jurul articulației de pe spătar, deasupra manetei frânei'


def update(atlas, text):
    ducts(atlas, text)
    cover(atlas, text)
    struts(atlas, text)
    cables(atlas, text)
    plugs(atlas, text)
    armrest(atlas, text)
