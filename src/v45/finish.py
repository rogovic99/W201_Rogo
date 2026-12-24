"""Finisajele îmbătrânite din fotografiile proprietarului: aluminiu cald și mat, zinc mat, vas de frână îmbrunit.

Culorile sunt estimate din fotografii făcute la umbră. Compartimentul are vopseaua caroseriei, dar mată, iar peretele din
spatele motorului este negru. Petele nu sunt modelate.
"""
from bay import ALU, CAST, ENAMEL, GALV, RED, STEEL, WHITE, ZINC

CREAM_TANK, COVER = 155, 113
ALUMINIUM = dict(name='Aluminiu turnat îmbătrânit', pbrMetallicRoughness=dict(baseColorFactor=[.33, .305, .27, 1], metallicFactor=.55, roughnessFactor=.64))
DULL = dict(name='Oțel zincat mat', pbrMetallicRoughness=dict(baseColorFactor=[.37, .355, .32, 1], metallicFactor=.6, roughnessFactor=.52))
TANK = dict(name='Plastic translucid îmbrunit', pbrMetallicRoughness=dict(baseColorFactor=[.42, .36, .255, 1], metallicFactor=0, roughnessFactor=.45))
DUSTY = dict(name='Vopsea 355 prăfuită', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.135, .175, .22, 1], metallicFactor=.35, roughnessFactor=.5))
SOOT = dict(name='Vopsea neagră mată', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.022, .021, .02, 1], metallicFactor=0, roughnessFactor=.78))
PIPE = dict(name='Conductă de frână acoperită', pbrMetallicRoughness=dict(baseColorFactor=[.085, .082, .055, 1], metallicFactor=.35, roughnessFactor=.42))
FADED = dict(name='Izolație roșie ștearsă', pbrMetallicRoughness=dict(baseColorFactor=[.36, .1, .06, 1], metallicFactor=0, roughnessFactor=.55))
TAN = dict(name='Izolație bej', pbrMetallicRoughness=dict(baseColorFactor=[.42, .34, .24, 1], metallicFactor=0, roughnessFactor=.55))
RUSTY = dict(name='Țeavă neagră cu urme de rugină', pbrMetallicRoughness=dict(baseColorFactor=[.036, .028, .024, 1], metallicFactor=.15, roughnessFactor=.62))
CASTING = dict(name='Fontă ruginită închisă', pbrMetallicRoughness=dict(baseColorFactor=[.082, .048, .043, 1], metallicFactor=.25, roughnessFactor=.8))
NAVY = dict(name='Plastic albastru închis', pbrMetallicRoughness=dict(baseColorFactor=[.035, .045, .24, 1], metallicFactor=0, roughnessFactor=.45))
LATHE = dict(name='Aluminiu strunjit mat', pbrMetallicRoughness=dict(baseColorFactor=[.5, .465, .41, 1], metallicFactor=.6, roughnessFactor=.5))
GRIME = dict(name='Vopsea 355 murdară', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.04, .047, .056, 1], metallicFactor=.25, roughnessFactor=.55))
DEEP = dict(name='Vopsea albastru închis', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.02, .03, .078, 1], metallicFactor=.3, roughnessFactor=.42))      # lonjeronul din dreapta al mașinii proprietarului
BODY = (64, 65, 66, 68, 69, 70, 72, 929, 1098, 1101, 1167, 1170, 1171)      # numai ce se vede cu capota ridicată
ONLY = (72, 926, 927, 928, 929, 931, 1167)                                  # noduri cu forma din V44
PAINT = 15
LINES = (817, 1310, 1316, 1322, 1328)


def update(atlas):
    names = len(atlas.g['materials'])
    atlas.g['materials'] += [ALUMINIUM, DULL, TANK, DUSTY, SOOT, PIPE, FADED, TAN, RUSTY, GRIME, NAVY, LATHE, CASTING, DEEP]
    alu, dull, tank = names, names+1, names+2
    dusty, soot = names+3, names+4
    rules = [((73,), {PAINT: names+13}), ((798, 801, 820, 651, 824, 803, 1411, 0, 802, 827, 383, 1116, 1117), {COVER: alu, CAST: alu, ALU: alu}),
             ((1, 797, 820, 651, 384, 818, 1134, 1135, 1136, *LINES), {GALV: dull, ZINC: dull}),
             ((1081,), {CREAM_TANK: tank, WHITE: names+7}), ((40, 50), {GALV: dull}), ((655,), {GALV: dull}), (BODY, {PAINT: dusty}), ((472, 473, 475), {STEEL: names+5}), ((1061, 1082), {RED: names+6, WHITE: names+7}),
             ((669,), {ENAMEL: names+8}), ((821,), {212: names+12}), ((71, 932), {PAINT: names+9}), ((1411,), {GALV: dull, 182: names+11}), ((933,), {201: names+10, CREAM_TANK: names+7}), ((983,), {WHITE: alu}), ((1192,), {CAST: alu, ALU: alu}), ((925, 926, 927, 928, 931), {PAINT: soot})]
    for ids, swap in rules:
        for i in ids:
            mesh = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
            mesh['primitives'] = [dict(p, material=swap.get(p['material'], p['material'])) for p in mesh['primitives']]
    return {i: 'Numai finisajul s-a schimbat' for i in ONLY}
