"""Reconstrucție locală din V48. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
import scoase
from compact import compact

EVO = '190 E 2.5-16 Evolution I (The MB Market)'
D92 = '190 D 1992 (Anglia Car Auctions)'
OWNER = 'două fotografii ale mașinii proprietarului, nepublicate'
FOLLOW = 'Corecție de loc; forma din versiunile anterioare'
GROUPS = [
    ('Lonjeroanele din față', (68, 73, 957, 74, 1100, 1123, 1125, 1168, 353, 356), f'EPC 62/030, {EVO}, fotografiile de dedesubt'),
    ('Traversa din față', (1164, 1165, 1166), f'EPC 62/030, {EVO}'),
    ('Bara stabilizatoare din față', (155, 156), f'EPC 32/060, {EVO}'),
    ('Caseta de direcție', (*range(385, 395), 168, 169), f'EPC 46/030, {EVO}, forma din V46'),
    ('Pârghiile și bieletele de direcție', (*range(170, 184), 1405, 1406), f'EPC 46/120, {EVO}'),
    ('Axul de direcție și trecerea lui', (433, 434, 435, 436, 925, 778, 926), f'EPC 46/075, {FOLLOW.lower()}'),
    ('Conductele de lângă lonjeroane', (5, 164, 290, 396, 397, 398, 399, 401, 457, 458, 463, 464, 466, 467, 468, 469, 470, 473, 475, 1046, 1230), f'EPC 46/060, 47/045 și 42/090, {EVO}; trasee estimate'),
    ('Pompa și rezervorul de servodirecție', (383, 384, 1354, 1355, 1356, 395, 400), f'EPC 46/060, {D92}, {OWNER}'),
    ('Filtrul de motorină', (651, 968), f'Catalogul Mann, WK 817/3 x, {D92}'),
    ('Accelerația și supapa EGR', (821, 1134, 1135, 1136, 1328), f'EPC 30/015, {D92}'),
    ('Suportul motorului', (1116,), 'EPC 24/015; brațul este estimat'),
    ('Senzorul ABS din spate', (568, *range(1072, 1077)), f'EPC 54/675, {EVO}'),
    ('Mufa unității ABS', (1196,), 'EPC 54/075; forma mufei și traseul sunt estimate'),
    ('Clemele cablajului', (289,), 'Forma din V45; talpa ajunge la chiulasă, fiindcă scutul 822 a fost scos'),
    ('Cutia de siguranțe, tava', (542,), 'Curățare: două plăcuțe de 13 mm care pluteau lângă tavă; nu au sursă'),
    ('Baghetele cromate', (139, 140, 143, 144), f'{OWNER[0].upper()+OWNER[1:]}, {D92}'),
    ('Montantul C', (299, 307, 304, 312), f'{D92}, {EVO}'),
    ('Ornamentul broaștelor', (248, 254, 260, 265, 875, 881, 887, 893, 110, 117, 123, 129), f'EPC 72/030 și 73/030, {EVO}'),
    ('Capacul de sub bord', (210,), 'Forma din V40; adâncimea este estimată'),
    ('Căptușelile și canalele podelei', (453, 454, 486, 488, 771, 774, 776), 'EPC 83/165 și 68/300; măsurile notate în docs/V43.md'),
    ('Bara din spate', (153,), 'Forma și desenul din docs/V42.md'),
]


def precision(i):
    """Numai filtrul are măsuri de catalog."""
    return 'Diametru și înălțime de catalog, capul estimat' if i == 651 else 'Cote estimate din fotografii'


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
    atlas = Atlas(BASE/'W201_V48.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V48.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    before = [list(r) for r in rows]
    changed = mechanisms.update(atlas)
    rows = scoase.remove(atlas, rows)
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
        row[-1] = 'V49'
        entry = [*size, text, 49, title]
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
    with (OUT/'Geometrie_V49.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 48', 'ATLAS 3D 49'), 'W201 Atlas V48', 'W201 Atlas V49')
    post = swap(atlas.post, "entry[4]===48?", "entry[4]===49?'GREȘELI REPARATE ÎN V49':entry[4]===48?")
    post = swap(post, "v[4]===48?v[5]:", "v[4]===49?v[5]:v[4]===48?'V48 · '+v[5]:")
    post = swap(post, f'DEDESUBT V48 · {sum(r[-1] == "V48" for r in before)} COMPONENTE', f'CORECTURI V49 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|4[0-7])/') == 2
    atlas.post = post.replace('3[0-9]|4[0-7])/', '3[0-9]|4[0-8])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V49.html')
    print('V49', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
