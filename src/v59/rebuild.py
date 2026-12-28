"""Reconstrucție locală din V58. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
import scoase
from compact import compact

CMP = 'classicmercedesparts.co.uk'
EVO = '190 E 2.5-16 Evolution I (The MB Market)'
MB87 = '190 E din 1987 fără interior (The MB Market)'
D86 = '190 D din 1986 (The MB Market)'
GROUPS = [
    ('Suporții motorului și scutul termic', (1116, 1117), f'EPC 24/015; {CMP} 53447, 6794 și 25327'),
    ('Raftul pasajului față și masa unității ABS', (65, 70, 1197), f'Dedus din {CMP} 54218 și 54217; fără fotografie a tablei goale'),
    ('Pasajele roților, partea din față', (64, 69), 'Forma din V45, refăcută într-o singură foaie; fără fotografie a tablei goale'),
    ('Suporții filtrului de aer', (658,), f'{CMP} 25283 și 25388; ghid PeachParts pentru OM601; montaj dedus'),
    ('Levierele și barele direcției', (170, 171, 172, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 385, 1406), f'EPC 46/030 și 46/120; {EVO}, fotografia de dedesubt cu camera reconstituită'),
    ('Baia de ulei', (794,), 'Manualul de atelier OM602/603, lucrarea 01.10-315, paginile 4 și 5'),
    ('Cureaua și întinzătorul', (801, 808, 809, 967, 1343, 1344), 'Manualul 602, lucrările 13.10-342, 13.10-343 și 13.10-345; brațul 601 200 17 73 (febi 05072, Vaico V30-0351, Maxgear 54-0473)'),
    ('Axul cu came și supapele', (1272, *range(1276, 1296)), 'Manualul 602, lucrarea 05.10-215, tabelul fazelor și figura P05-2268-13'),
    ('Jantele de oțel, anvelopele și greutățile', (13, 14, 15, 16, 720, 723, 725, 728, 730, 733, 735, 738, 1013, 1014, 1015), f'EPC 40/015; {CMP} 54225 (A 124 400 06 02, 6Jx15H2 ET 49)'),
    ('Capacele de roată', (327, 328, 331, 332, 335, 336, 339, 340), f'EPC 40/015; {CMP} 42879 (201 401 03 24, varianta de 14 inch)'),
    ('Căptușelile pasajelor față', (558, 559, 563, 564), f'EPC 88/015; {CMP} 54218, 54217 și 14716; {EVO}'),
    ('Suporturile arcurilor față', (67, 72), f'EPC 62/030; TrabHan 22371, rpm-depot ART-000456; {EVO}'),
    ('Tunelul din față', (407, 415, 486, 488, 660, 663, 664, 771, 772, 773, 1041, 1042, 1043, 1191, 1464), f'EPC 61/015; {MB87}'),
    ('Cardanul', (20, 21, 22, 23, 24, 25, 26, 27), f'EPC 41/015; {MB87}; urmează tunelul'),
    ('Toba centrală', (667, 1141, 1142, 1146, 1147, 1236), f'EPC 49/015; {EVO}'),
    ('Armătura barei din față', (68, 73, 1120, 1121, 1122, 1123, 1124, 1125), f'EPC 88/030; {CMP} 42976'),
    ('Claxoanele', (426, 427, 1173), f'EPC 54/090 și 62/060; {D86}'),
    ('Prinderea radiatorului', (973, 974, 1101, 1170), f'EPC 50/015; {D86}'),
    ('Traversa bordului și prinderea coloanei', (270, 363, 429, 430, 449, 451, 1176, 1177, 1178, 1179, 1180, 1181, 1182), f'EPC 62/120 și 46/075; {CMP} 53956, 10489, 14760, 33697, 38867 și 42783'),
    ('Căptușeala portbagajului', (549, 550, 551, 552, 553), f'EPC 69/045; {CMP} 33752, 36559, 53832, 25243 și 38787; {D86}'),
    ('Podeaua portbagajului și sculele', (507, 508, 509, 510, 511, 512, 513, 1114), f'EPC 61/045 și 58/015; {CMP} 25134, 38787, 54186 și 25230; {D86}'),
    ('Lampa portbagajului', (279, 324, 554), f'EPC 82/165 și 54/555; {CMP} 53924, 54186 și 25230'),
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
    atlas = Atlas(BASE/'W201_V58.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V58.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    before = [list(r) for r in rows]
    changed = mechanisms.update(atlas)
    parents = {r[2] for r in rows if int(r[0]) in scoase.IDS}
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
        row[-1] = 'V59'
        entry = [*size, text, 59, title]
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
    for name in {by_id[i][2] for i in changed} | parents:
        registry[name]['faces'] = sum(int(by_id[i][11]) for i in members[name])
    for m in atlas.g['materials']:
        slot = m['pbrMetallicRoughness']
        arrays['finish_'+m['name']] = np.array([slot.get('metallicFactor', 1), slot.get('roughnessFactor', 1)])
        arrays['material_'+m['name']] = np.array(m['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1]))
    np.savez_compressed(OUT/'piese.npz', **arrays)
    order = {i: k for k, i in enumerate(changed)}
    with (OUT/'Geometrie_V59.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 58', 'ATLAS 3D 59'), 'W201 Atlas V58', 'W201 Atlas V59')
    post = swap(atlas.post, "entry[4]===58?", "entry[4]===59?'PIESE ȘI CORECTURI V59':entry[4]===58?")
    post = swap(post, "v[4]===58?v[5]:", "v[4]===59?v[5]:v[4]===58?'V58 · '+v[5]:")
    n = sum(r[-1] == 'V58' for r in before)
    post = swap(post, f'V58 · {n} COMPONENTE', f'V59 · {len(changed)} COMPONENTE')
    assert post.count('5[0-24-7])/') == 2
    atlas.post = post.replace('5[0-24-7])/', '5[0-24-8])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V59.html')
    print('V59', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
