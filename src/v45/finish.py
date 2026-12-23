"""Finisajele îmbătrânite din fotografiile proprietarului: aluminiu cald și mat, zinc mat, vas de frână îmbrunit.

Culorile sunt estimate din fotografii făcute la umbră. Petele și praful nu sunt modelate.
"""
from bay import ALU, CAST, GALV, ZINC

CREAM_TANK, COVER = 155, 113
ALUMINIUM = dict(name='Aluminiu turnat îmbătrânit', pbrMetallicRoughness=dict(baseColorFactor=[.33, .305, .27, 1], metallicFactor=.55, roughnessFactor=.64))
DULL = dict(name='Oțel zincat mat', pbrMetallicRoughness=dict(baseColorFactor=[.37, .355, .32, 1], metallicFactor=.6, roughnessFactor=.52))
TANK = dict(name='Plastic translucid îmbrunit', pbrMetallicRoughness=dict(baseColorFactor=[.42, .36, .255, 1], metallicFactor=0, roughnessFactor=.45))
LINES = (817, 1310, 1316, 1322, 1328)


def update(atlas):
    names = len(atlas.g['materials'])
    atlas.g['materials'] += [ALUMINIUM, DULL, TANK]
    alu, dull, tank = names, names+1, names+2
    rules = [((798, 801, 820, 651, 824, 803, 1411, 0, 802, 827, 383, 1116, 1117), {COVER: alu, CAST: alu, ALU: alu}),
             ((1, 797, 820, 651, 384, 818, 1134, 1135, 1136, *LINES), {GALV: dull, ZINC: dull}),
             ((1081,), {CREAM_TANK: tank})]
    for ids, swap in rules:
        for i in ids:
            mesh = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
            mesh['primitives'] = [dict(p, material=swap.get(p['material'], p['material'])) for p in mesh['primitives']]
