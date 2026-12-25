"""Reconstrucție locală din V47. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
from compact import compact

CMP = 'classicmercedesparts.co.uk'
EVO = '190 E 2.5-16 Evolution I (The MB Market)'
KNUCKLE = 'fuzeta W201 cu ABS 201 330 21 20 (mbspecialist.com)'
SURV, MANUAL = 'puntea demontată a unui 190 D (Survival Engineer)', 'manualul de service OM602'
GROUPS = [
    ('Brațele punții spate', (*range(216, 231), *range(232, 247), 1364, 1365, 1366, 1378, 1379, 1380, 1395, 1404), f'EPC 35/075, {SURV}, {EVO}, {CMP} 54006'),
    ('Arcurile și amortizoarele din spate', (*range(52, 57), *range(58, 63), *range(1390, 1394), *range(1399, 1403)), f'EPC 32/105, {EVO}, {CMP} 54201'),
    ('Frânele din spate', (*range(601, 606), *range(607, 612), *range(1367, 1373), *range(1381, 1387)), f'EPC 42/045, {EVO}, setul de saboți W201 de la rpm-depot.de; etrierul și discul au forma din V47'),
    ('Jantele din spate', (730, 731, 735, 736), 'EPC 40/015; 6J×15 H2 ET 49, wheel-size.com și classicmercedesparts.co.uk 15414'),
    ('Cadrul auxiliar și puntea', (*range(292, 297), *range(568, 576), 579, 942, 943, 945, 946, 947, 949, 950, 952, 953, 954), f'EPC 35/045 și 35/015, {SURV}, {EVO}, {CMP} 54207 și 54202'),
    ('Bara stabilizatoare din spate', (159, 160, 161), f'EPC 32/165, {EVO}, {CMP} 54210'),
    ('Evacuarea', (1230, 1232, 1146, 1147, 1236, 1141, 1142, 1143, 1144), f'EPC 49/285 și 49/300, {EVO}, {CMP} 42843'),
    ('Scuturile termice', (1047, 1048, 1049, 1050), f'EPC 49/300, {EVO}, {CMP} 54116, 54115 și 54227'),
    ('Podeaua văzută de jos', (956, 957, 958, 959, 960, 961, 1191, 771, 772, 773, 777), f'EPC 61/015, {EVO}'),
    ('Spatele caroseriei, dedesubt', (1103, 1105, 1107, 1111, 1112, 1113, 1114, 1013, 1014, 1015, 507, 508, 509), f'EPC 61/045, {EVO}'),
    ('Conductele de sub podea', (*range(457, 466), 475, 476, 477, 478), f'EPC 47/045 și 42/090, {EVO}'),
    ('Frâna de mână, sub podea', (660, 663, 665, 666, 667), f'EPC 42/130, {EVO}, {CMP} 42834 și 42884'),
    ('Rezervorul', (988, 991, 992, 995, 996, 997, 999, 1000, 1001, 1002), f'EPC 47/015, {CMP} 54014, 53987 și 54000'),
    ('Arborele cardanic, capătul din spate', (27, 28, 29, 30), 'EPC 35/015; forma din V12'),
    ('Ambreiajul și volanta', (8, 9, 10, 523, 524, 525, 526), f'{MANUAL}, 03-410 și 03-420, EPC 25/015 și 26/517, {CMP} 42754 și 43032'),
    ('Electromotorul', (613, 614, 615, 616, 617, 287, 826), f'EPC 54/030, {CMP} 42928 și 38898'),
    ('Spatele motorului', (793, 794, 828, 1238), f'{MANUAL}, 01-130, 01-140 și 01-222'),
    ('Cutia de viteze', (*range(515, 523), *range(527, 541), 80, 81, 1118, 1233, 1234), f'EPC 26/530, 26/560, 26/590, 26/517, 24/015, 25/015 și 49/285, {MANUAL}, {CMP} 43032, PeachParts pentru lungimea de 510 mm'),
    ('Schimbătorul', (1041, 1042, 1043), f'EPC 26/030, {CMP} 43032, {EVO}'),
    ('Arborele cardanic, capătul din față', (17, 18, 19, 20, 21), 'EPC 41/015; forma din V46'),
    ('Tunelul lângă cutie', (453, 454, 481, 483, 484, 486, 488, 774, 776, 928, 1182, 1183), 'Corecție de loc; forma din versiunile anterioare'),
    ('Fuzetele și brațele din față', (*range(673, 684), *range(685, 696), 1394, 1403, *range(1359, 1362), *range(1373, 1376)), f'EPC 33/030, {EVO}, {KNUCKLE}, {CMP} 54156'),
    ('Amortizoarele din față', (*range(34, 39), *range(44, 49), *range(1387, 1390), *range(1396, 1399)), f'EPC 32/015, {EVO}, {KNUCKLE}'),
    ('Frânele din față', (*range(583, 591), *range(592, 600), 1362, 1363, 1376, 1377, 474), f'EPC 42/030, {CMP} 54180, 54060 și 54061; discul 262×11 mm, Brembo'),
    ('Jantele din față', (720, 721, 725, 726), 'EPC 40/015; 6J×15 H2 ET 49, wheel-size.com și classicmercedesparts.co.uk 15414'),
    ('Senzorii ABS din față', (*range(1052, 1057), *range(1062, 1067)), f'EPC 42/030, {KNUCKLE}'),
    ('Traversa din față', (1164, 1165, 1166), f'EPC 62/030, {EVO}'),
    ('Bara stabilizatoare din față', (155, 156, 157), f'EPC 32/060, {EVO}, {CMP} 54211'),
    ('Bieletele de direcție', (*range(174, 182),), f'EPC 46/120, {EVO}'),
    ('Capsulele fonice', (349, 351, 354, 357), 'Corecție de loc; forma din versiunile anterioare'),
    ('Vecinii clopotului', (670, 778, 926), 'Corecție de loc; forma din versiunile anterioare'),
]


DRAWN = {8, 515, 516, 793, 794, 828, 1238}


def precision(i):
    """Ce este citit la scară din manual și ce este estimat din fotografii."""
    return 'Contur și secțiuni citite la scară din manual, restul estimat' if i in DRAWN else 'Cote estimate din fotografii'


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
    atlas = Atlas(BASE/'W201_V47.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V47.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    before = [list(r) for r in rows]
    changed = mechanisms.update(atlas)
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
        row[5:12] = [text, source, precision(i), *size, count]
        row[-1] = 'V48'
        entry = [*size, text, 48, title]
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
    with (OUT/'Geometrie_V48.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 47', 'ATLAS 3D 48'), 'W201 Atlas V47', 'W201 Atlas V48')
    post = swap(atlas.post, "entry[4]===47?", "entry[4]===48?'PIESE ASCUNSE REVIZUITE ÎN V48':entry[4]===47?")
    post = swap(post, "v[4]===47?v[5]:", "v[4]===48?v[5]:v[4]===47?'V47 · '+v[5]:")
    post = swap(post, f'LUMINI V47 · {sum(r[-1] == "V47" for r in before)} COMPONENTE', f'DEDESUBT V48 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|4[0-6])/') == 2
    atlas.post = post.replace('3[0-9]|4[0-6])/', '3[0-9]|4[0-7])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V48.html')
    print('V48', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
