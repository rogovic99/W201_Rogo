"""Reconstrucție locală din V57. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
from compact import compact

PARTS = 'piesă demontată, classicmercedesparts.com '
MB86 = '190 D 2.5 din 1986 (The MB Market)'
GROUPS = [
    ('Traversa bordului', (1176, 1177, 1178, 1179, 1180, 1221), 'EPC 62/120; '+PARTS+'53956 și 10489'),
    ('Coșurile scaunelor din față', (1018, 1030), 'EPC 91/030; '+PARTS+'33706 și 54056'),
    ('Rezervorul și sonda', (989, 990, 993, 994, 995, 998), 'EPC 47/015; '+PARTS+'30915 și 53987'),
    ('Contacte, prize și lămpi', (82, 84, 85, 274, 276, 278, 279, 280, 281, 282, 285, 547, 550, 554), 'Planșele EPC ale fiecărei piese; '+PARTS+'38946 și 53924'),
    ('Prinderi, tampoane și contragreutăți', (22, 43, 212, 214, 350, 419, 723, 728, 733, 738, 973, 1174), 'Planșele EPC ale fiecărei piese; fotografii unde sunt numite în docs/V58.md'),
    ('Armăturile barelor', (1109, 1120, 1122, 1123, 1124, 1125, 1127, 1129, 1130, 1131, 1132), 'EPC 88/030, 88/075 și 64/015; '+PARTS+'42976 și 54185'),
    ('Izolația capotei și panourile', (213, 551, 553, 718), f'EPC 68/055, 68/420 și 69/045; {MB86}; {PARTS}42644'),
    ('Șuruburile aripilor din față', (560, 561, 565, 566), 'EPC 88/015; '+PARTS+'42876'),
]


def precision(i):
    return 'Cote estimate din fotografii'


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
    atlas = Atlas(BASE/'W201_V57.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V57.csv').open(encoding='utf-8-sig', newline='') as source:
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
        row[-1] = 'V58'
        entry = [*size, text, 58, title]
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
    with (OUT/'Geometrie_V58.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 57', 'ATLAS 3D 58'), 'W201 Atlas V57', 'W201 Atlas V58')
    post = swap(atlas.post, "entry[4]===57?", "entry[4]===58?'PIESE ȘI CORECTURI V58':entry[4]===57?")
    post = swap(post, "v[4]===57?v[5]:", "v[4]===58?v[5]:v[4]===57?'V57 · '+v[5]:")
    n = sum(r[-1] == 'V57' for r in before)
    post = swap(post, f'V57 · {n} COMPONENTE', f'V58 · {len(changed)} COMPONENTE')
    assert post.count('5[0-2456])/') == 2
    atlas.post = post.replace('5[0-2456])/', '5[0-24-7])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V58.html')
    print('V58', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
