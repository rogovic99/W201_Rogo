"""Reconstrucție locală din V44. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import engine_bay
import finish
import front
from compact import compact

CMP = 'classicmercedesparts.co.uk'
BAY = '190 D 1992 (Anglia Car Auctions) și 190 D 2.5 Turbo 1987 cu volan pe stânga (Hagerty)'
OWN = 'fotografiile compartimentului motor trimise de proprietar'
MANUAL = 'Manualul de reparații OM602: 18.10-005, 13.10-342, 07.1.10-010, 01.10-415, 01.10-418, 20.10-005'
GROUPS = [
    ('Servofrâna și pompa centrală', (1078, 1079, 1080, 1081), f'EPC 42/060, {CMP} 51651, 41579 și 45715, {BAY}, {OWN}'),
    ('Conductele rigide de frână', (472, 473, 475), f'EPC 42/090, {CMP} 51651 și 33273, {OWN}'),
    ('Unitatea hidraulică ABS', (1192, 1193, 1194, 1195, 1196, 1197), f'{CMP} 33273 (Bosch 0 265 200 043), {BAY}'),
    ('Cutia de siguranțe', (542, 543, 544, 545, 546), f'EPC 54/330, {CMP} 53925 și 25357'),
    ('Releul de bujii și cablurile lui', (983, 984, 985, 288), f'{CMP} 25247, {BAY}'),
    ('Pereții despărțitori și chederul', (932, 933), f'{BAY}, {OWN}'),
    ('Telescopul capotei', (93,), f'EPC 88/120, {OWN}'),
    ('Pasajele roților și turnurile', (64, 65, 66, 69, 70, 71), f'EPC 62/030, {BAY}'),
    ('Bara stabilizatoare', (155,), 'EPC 32/060, coborârea din mijloc este estimată'),
    ('Lonjeroanele din față', (68, 73), f'EPC 62/030 (29, 41, 43), {OWN}'),
    ('Amortizoarele față', (34, 36, 37, 38, 39, 40, 44, 46, 47, 48, 49, 50, 1387, 1388, 1389, 1396, 1397, 1398), f'EPC 32/015, {BAY}'),
    ('Cablurile senzorilor față', (*range(1055, 1062), *range(1065, 1072)), BAY),
    ('Filtrul de aer', (653, 654, 655, 656, 658), f'{BAY}, {OWN}'),
    ('Bateria și compartimentul ei', (163, 164, 165, 166, 427, 558, 1098), OWN),
    ('Capacul motorului și carcasa distribuției', (798, 799, 801, 286, 986, 1273, 1343, 1344), OWN),
    ('Galeriile, supapa EGR și filtrul de motorină', (820, 821, 822, 651, 797), f'{CMP} 25388 și 26816, {OWN}'),
    ('Conductele de injecție și returul', (817, 1310, 1316, 1322, 1328, 818, 816), OWN),
    ('Timoneria accelerației', (1134, 1135, 1136, 1137, 1138), f'{CMP} 25179 și 25380, consultate, {OWN}'),
    ('Cablajele motorului', (284, 287, 289), OWN),
    ('Aerisirea carterului', (657, 800), OWN),
    ('Filtrul de ulei', (824, 825), f'{CMP} 25364 (601 184 06 02), {OWN}'),
    ('Peretele din fața ventilatorului și conducta de încălzire', (669, 930), OWN),
    ('Alternatorul și suportul lui', (0, 1, 2, 3, 4, 5, 6, 827, 1350, 1353), f'{CMP} 54198 și 42738, EPC 54/030'),
    ('Pompa de servodirecție, fulia și furtunurile', (383, 1354, 395, 400), f'{CMP} 42720, 8285 și 25372, EPC 46/060'),
    ('Suporții motorului', (1116, 1117), f'{CMP} 25376 și 25327, EPC 24/015'),
    ('Racordul pompei de apă', (802,), 'EPC 83/180, estimat'),
    ('Rezervorul servodirecției', (384, 1356, 814), OWN),
    ('Vasul de expansiune', (1204, 1205, 1206, 1207), f'{CMP} 42986 și 53871, {OWN}'),
    ('Pompa de vacuum și traseele ei', (967, 968, 969, 1082), f'{CMP} 25361, {OWN}'),
    ('Termostatul și furtunul radiatorului', (803, 975, 1348), f'{CMP} 25363, {OWN}'),
    ('Ventilatorul, carcasa lui și joja', (806, 823, 972), f'{CMP} 25391 (602 200 04 23), {OWN}'),
    ('Hidraulica ASD', (1411, 1412), f'{CMP} 28496 (A 116 236 00 08) și 32521 (A 000 989 91 03), {OWN}'),
    ('Radiatorul și traversa din față', (95, 971, 974, 1101, 1170, 1171, 1357, 1358), f'EPC 50/015 și 62/060, {OWN}'),
    ('Spatele farurilor', (*range(621, 630), *range(637, 646)), f'EPC 82/180, {OWN}'),
    ('Marginea peretelui central', (925,), f'EPC 68/055, {OWN}'),
    ('Chiulasa, supapele și capacul din față', (796, 815, 819, 1272, 1274, 1275, *range(1276, 1296), *range(1302, 1310), *range(1311, 1316), *range(1317, 1322), *range(1323, 1328)), MANUAL),
    ('Lanțul, roțile și ghidajele distribuției', (*range(1296, 1302), 807, 808), MANUAL),
    ('Pompa de injecție și agregatele curelei', (*range(804, 806), *range(809, 814), *range(1329, 1343), *range(1345, 1348), 1349, 1351, 1352, 1355), MANUAL),
    ('Motorul înclinat', (793, 794, 826, 828, *range(1238, 1272)), MANUAL),
    ('Legăturile motorului cu caroseria', (290, 468, 470, 670, 976, 1139, 1230, 1231), MANUAL),
    ('Finisajul compartimentului', finish.ONLY, f'Forma neschimbată, culoarea după {OWN}'),
    ('Rezervorul spălătorului', (1006, 1007, 1008, 1009, 1010), f'{CMP} 53873, {OWN}'),
]


def narrow(atlas):
    """Indici pe 16 biți la primitivele cu mai puțin de 65536 de vârfuri. Valorile rămân aceleași."""
    g, done = atlas.g, {}
    for p in (q for m in g['meshes'] for q in m['primitives']):
        k = p['indices']
        if g['accessors'][k]['componentType'] != 5125 or g['accessors'][p['attributes']['POSITION']]['count'] >= 65536:
            continue
        if k not in done:
            values = atlas.read(k)
            assert values.max() < 65535                           # 65535 are rol special în WebGL
            atlas.buf.extend(b'\0'*(-len(atlas.buf) % 4))
            raw = values.astype('<u2').tobytes()
            g['bufferViews'].append(dict(buffer=0, byteOffset=len(atlas.buf), byteLength=len(raw), target=34963))
            atlas.buf.extend(raw)
            g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1, count=len(values), type='SCALAR', componentType=5123))
            done[k] = len(g['accessors'])-1
        p['indices'] = done[k]


def build():
    atlas = Atlas(BASE/'W201_V44.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V44.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    front.add_nodes(atlas, rows)
    changed = engine_bay.update(atlas)
    info = {i: g for g in GROUPS for i in g[1]}
    assert set(info) == set(changed), set(info) ^ set(changed)

    by_id = {int(r[0]): r for r in rows}
    members = {}
    for i in sorted(by_id):
        members.setdefault(by_id[i][2], []).append(i)
    registry = {r['name']: r for r in atlas.data['registry']}
    arrays = {}
    for i, text in changed.items():
        title, _, source = info[i]
        parts = atlas.parts(i)
        meshes = [atlas.data_of(p) for p in parts]
        points = np.vstack([v[np.unique(f)] for v, n, f, c, t in meshes])
        size = np.ptp(points, axis=0)[[0, 2, 1]].round(2).tolist()
        count = sum(len(m[2]) for m in meshes)
        row, name = by_id[i], by_id[i][2]
        row[5:12] = [text, source, 'Cote estimate din fotografii', *size, count]
        row[-1] = 'V45'
        entry = [*size, text, 45, title]
        atlas.data['geo9'][name][members[name].index(i)] = entry
        for k, (p, (v, n, f, color, uv)) in enumerate(zip(parts, meshes)):
            for label, a in (('v', v.astype('f4')), ('n', n.astype('f4')), ('f', f.astype('i4')), ('c', color), ('t', uv)):
                if a is not None:
                    arrays[f'{i}_{k}_{label}'] = a
            arrays[f'{i}_{k}_m'] = np.array(atlas.g['materials'][p['material']]['name'])
            if uv is not None:
                slot = atlas.g['materials'][p['material']]['pbrMetallicRoughness']
                assert 'baseColorTexture' in slot
        arrays[f'{i}_name'] = np.array(atlas.g['nodes'][i]['name'])
    for name in {by_id[i][2] for i in changed}:
        registry[name]['faces'] = sum(int(by_id[i][11]) for i in members[name])
    for m in atlas.g['materials']:
        slot = m['pbrMetallicRoughness']
        arrays['finish_'+m['name']] = np.array([slot.get('metallicFactor', 1), slot.get('roughnessFactor', 1)])
        arrays['material_'+m['name']] = np.array(m['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1]))
    np.savez_compressed(OUT/'piese.npz', **arrays)
    order = {i: k for k, i in enumerate(changed)}
    with (OUT/'Geometrie_V45.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 44', 'ATLAS 3D 45'), 'W201 Atlas V44', 'W201 Atlas V45')
    post = swap(atlas.post, "entry[4]===44?", "entry[4]===45?'COMPARTIMENT MOTOR REVIZUIT ÎN V45':entry[4]===44?")
    post = swap(post, "v[4]===44?v[5]", "v[4]===45?v[5]:v[4]===44?'V44 · '+v[5]")
    post = swap(post, 'EXTERIOR V44 · 2 COMPONENTE', f'MOTOR V45 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|4[0-3])/') == 2
    atlas.post = post.replace('3[0-9]|4[0-3])/', '3[0-9]|4[0-4])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V45.html')
    print('V45', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
