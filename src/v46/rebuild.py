"""Reconstrucție locală din V45. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
from compact import compact

CMP = 'classicmercedesparts.co.uk'
GROUPS = [
    ('Macaraua ușilor din față', (*range(753, 758), *range(747, 752)), f'EPC 72/045, {CMP} 54166 și 54140'),
    ('Macaraua ușilor din spate', (*range(765, 770), *range(759, 764)), f'EPC 73/045, {CMP} 53971'),
    ('Balamalele și opritoarele ușilor', (113, 114, 115, 116, 106, 107, 108, 109, 125, 126, 127, 128, 119, 120, 121, 122), f'EPC 72/015 și 73/015, {CMP} 53849, 42765, 36622 și 42763'),
    ('Broaștele, tijele și ochii ușilor', (*range(254, 259), *range(248, 253), *range(265, 269), *range(260, 264)), f'EPC 72/030 și 73/030, {CMP} 53846, 53848, 54532, 33616 și 42892'),
    ('Tabla interioară a ușilor', (1200, 1201, 1202, 1203), f'EPC 72/015 și 73/015, {CMP} 42971, 38749 și 42972'),
    ('Panourile ușilor', (*range(875, 880), *range(881, 886), *range(887, 892), *range(893, 898)), 'Forma din V45, mutată pentru macara'),
    ('Garnituri și plăci ajustate', (117, 110, 312, 304, 310, 302, 307, 299, 311, 303, 861, 866), 'EPC 72/015 și 72/030, ajustate după broaște'),
    ('Montantul B, centura și garnitura ușii din spate', (308, 300, 129, 123, 403, 411, 404, 412), f'EPC 63/015, 190 E Evolution I (The MB Market) și {CMP} 42972'),
    ('Balamalele capotei', (87, 88, 89, 90, 91, 92, 1010), f'EPC 88/120, {CMP} 42854'),
    ('Încuietoarea capotei', (94, 974, 1101, 1170, 1173), f'EPC 88/120, {CMP} 42980, 33789 și 42835'),
    ('Capacul portbagajului și balamalele', (97, 98, 99, 100, 101, 102, 103, 323, 324, 512, 513, 555, 988), f'EPC 75/015, {CMP} 42840, 54023, 42824, 54186 și 25230'),
    ('Încuietoarea portbagajului', (1223, 1224, 556, 275), f'EPC 75/030, {CMP} 53933'),
    ('Caseta de direcție', (*range(385, 395), 397, 398, 400, 168, 169), f'EPC 46/030 și 46/060, {CMP} 54200 și 54548, StarWiki'),
    ('Legăturile direcției', (*range(170, 184), 1405, 1406), 'EPC 46/120, 190 E Evolution I (The MB Market), StarWiki'),
    ('Traversa punții față', (1164, 1165), 'EPC 62/030, 190 E Evolution I (The MB Market)'),
    ('Coloana de direcție', (*range(429, 437), 359, 360), f'EPC 46/075, {CMP} 38767, 42852, 53957, 53958, 38794 și 38765'),
    ('Contactul cu blocarea volanului', (272, 273, *range(1217, 1222)), f'EPC 46/105, {CMP} 54080'),
    ('Volanul, mutat pe coloana nouă', tuple(range(1209, 1217)), 'Desenul de fabrică 190 D și EPC 46/075'),
    ('Treceri și trasee în jurul direcției', (68, 73, 349, 351, 352, 354, 355, 357, 794, 468, 469, 470, 1230), 'Forma din V45, ajustată după direcție'),
    ('Planșa de bord', (203, 204, 205, 211, 493), f'EPC 68/180 și 68/210, {CMP} 54686, 190 E Evolution I (The MB Market)'),
    ('Torpedoul', tuple(range(1149, 1163)), f'EPC 68/210, {CMP} 54686, 190 E Evolution I (The MB Market)'),
    ('Blocul de ceasuri', (*range(185, 202), 271), f'EPC 54/585, {CMP} 53769, 190 E Evolution I (The MB Market)'),
    ('Comutatoarele și difuzoarele bordului', (206, 207, 208, 209, 498, 980), '190 E Evolution I (The MB Market); forma din V45'),
    ('Rama comenzilor și radioul', (480, 492, *range(438, 447), 495, 496, 499, 978), f'EPC 68/300 și 83/165, {CMP} 42649 și 36532, 190 D (Anglia Car Auctions)'),
    ('Consola tunelului', (481, 482, 483, 484, 485), f'EPC 68/300, {CMP} 42664 și 53840, 190 E Evolution I (The MB Market)'),
    ('Schimbătorul și comutatoarele consolei', (494, 497, 979, 1043, 1044), '190 E Evolution I (The MB Market); forma din V45'),
    ('Frâna de mână', (660, 661, 662, 663, 664), f'EPC 42/130, {CMP} 42664, 190 E Evolution I (The MB Market)'),
    ('Tunelul, mochetele și covorașele din față', (1191, 773, 771, 774, 776, 486, 487, 488, 489, 453, 454, 490), f'EPC 68/055, 68/085, 68/300 și 83/165, {CMP} 43022, 43023, 42646, 42647, 53854 și 53856'),
    ('Peretele despărțitor și podeaua picioarelor', (925, 926, 927, 928, 956, 957, 960, 961, 778, 779, 780, 781, 930, 931, 1046, 1050, 1118, 1233, 1234, 65, 70), f'EPC 62/045, 62/105, 68/480 și 68/055, {CMP} 54063 și 54064'),
    ('Pedalele, cablul de accelerație și traseele prin perete', (*range(916, 924), 524, 475, 968, 1081), f'EPC 29/015, 29/030 și 30/015, {CMP} 30668, 42698, 33710, 42693 și 42942'),
    ('Unitatea ABS și suportul ei', (1198,), f'EPC 54/075, {CMP} 36544 și 42736'),
    ('Piulița clemei din spate a consolei', (491,), 'Forma din V45, strânsă după consola nouă'),
    ('Legături în spatele bordului', (80, 81, 210, 270, 448, 449, 451, 452, 500, 502, 521, 1181, 1182, 1189), 'Forma din V45, adusă la bordul nou'),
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
    atlas = Atlas(BASE/'W201_V45.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V45.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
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
        row[5:12] = [text, source, 'Cote estimate din fotografii', *size, count]
        row[-1] = 'V46'
        entry = [*size, text, 46, title]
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
    with (OUT/'Geometrie_V46.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 45', 'ATLAS 3D 46'), 'W201 Atlas V45', 'W201 Atlas V46')
    post = swap(atlas.post, "entry[4]===45?", "entry[4]===46?'MECANISM REVIZUIT ÎN V46':entry[4]===45?")
    post = swap(post, "v[4]===45?v[5]:", "v[4]===46?v[5]:v[4]===45?'V45 · '+v[5]:")
    post = swap(post, 'MOTOR V45 · 318 COMPONENTE', f'MECANISME V46 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|4[0-4])/') == 2
    atlas.post = post.replace('3[0-9]|4[0-4])/', '3[0-9]|4[0-5])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V46.html')
    print('V46', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
