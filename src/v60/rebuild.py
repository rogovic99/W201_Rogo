"""Reconstrucție locală din V59. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
import noduri
from compact import compact

CMP = 'classicmercedesparts.co.uk'
D86 = '190 D din 1986 (The MB Market)'
GROUPS = [
    ('Termostatul de motorină și schimbătorul', (*range(1501, 1506), 468, 670), f'EPC 47/045; {CMP} 25393 (A 601 070 01 26, de pe un 190 D); manualul 602, lucrarea 07.1'),
    ('Garniturile capotei', (1507, 1508, 1509), f'EPC 88/120; {CMP} 49571; {D86}, fotografia 31'),
    ('Panourile și garniturile de lângă faruri', (147, 1511, 1512), f'EPC 88/015 și 68/055; {CMP} 36519 și 54093'),
    ('Foliile și plăcile din uși', (*range(1514, 1519),), 'EPC 72/200 și 73/075, desenele planșelor; fără fotografii'),
    ('Burdufurile cablurilor din uși', (1520, 1521, 751, 757, 763, 769, 1424), f'EPC 82/075; {CMP} 54095 (A 124 821 01 97), numai pentru cel din față'),
    ('Cablul lunetei încălzite', (1523, 1524), 'EPC 82/075, desenul planșei; fără fotografii'),
    ('Ornamentul de sub parbriz', (*range(1526, 1531), 914), f'EPC 67/015; {CMP} 25164 și 14620; {D86}, fotografia 55'),
    ('Capacele șinelor de centură', (1532,), f'EPC 91/165; {CMP} 25774 (A 124 919 35 20)'),
    ('Supapa roții de rezervă', (1533,), 'EPC 40/015; geometria supapei de la roțile de pe mașină'),
    ('Cheia și cutiile de rezervă', (1534, 1535, 1536), f'EPC 72/030 și 58/015; {D86}, fotografia 60; {CMP} 54080'),
]


def precision(i):
    return 'Estimat după planșă, fără fotografie' if i in (1505, 1509, 1512, *range(1514, 1519), 1521, 1523, 1524, 1528, 1529, 1530, 1535, 1536) else 'Cote estimate din fotografii'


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
    atlas = Atlas(BASE/'W201_V59.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V59.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    before = [list(r) for r in rows]
    noduri.add(atlas, rows)
    changed = mechanisms.update(atlas)
    noduri.repere(atlas, rows)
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
        row[-1] = 'V60'
        entry = [*size, text, 60, title]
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
    with (OUT/'Geometrie_V60.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 59', 'ATLAS 3D 60'), 'W201 Atlas V59', 'W201 Atlas V60')
    post = swap(atlas.post, "entry[4]===59?", "entry[4]===60?'PIESE ȘI CORECTURI V60':entry[4]===59?")
    post = swap(post, "v[4]===59?v[5]:", "v[4]===60?v[5]:v[4]===59?'V59 · '+v[5]:")
    n = sum(r[-1] == 'V59' for r in before)
    post = swap(post, f'V59 · {n} COMPONENTE', f'V60 · {len(changed)} COMPONENTE')
    assert post.count('5[0-24-8])/') == 2
    atlas.post = post.replace('5[0-24-8])/', '5[0-24-9])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V60.html')
    print('V60', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
