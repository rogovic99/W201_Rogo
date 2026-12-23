"""Partea din față a pasajelor, 64 și 69: peretele stă mai spre aripă la nivelul unității ABS.

În fotografiile proprietarului, capătul capacului ABS este la circa z 629, iar peretele pasajului se vede dincolo de el. În V44 peretele
era la z 595-608. Linia nouă o continuă pe cea a pasajelor 65 și 70. Cote estimate.
"""
from bay import *
from towers import step

WALL = 656.


def update(atlas):
    for i in (64, 69):
        out = []
        for p in atlas.parts(i):
            if p['material'] == 15:
                v = atlas.data_of(p)[0].copy()
                low = 588+9*step(-1735, -1705, v[:, 0])                  # lângă îmbinarea cu 65 rămâne loc pentru carcasa roții
                t = step(0, 1, (v[:, 1]-low)/16)*step(772, 752, v[:, 1])
                z = np.abs(v[:, 2])
                v[:, 2] += np.sign(v[:, 2])*np.maximum(WALL-z, 0)*.92*t
                p = atlas.place(p, v)
            out.append(p)
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out
