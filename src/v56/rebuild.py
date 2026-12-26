"""Reconstrucție locală din V55. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
import noduri
from noduri import ID
from compact import compact

MAN = 'Manualul de atelier OM602/603 (500Eboard)'
Q190 = '190 E 1987 cu interiorul scos (The MB Market)'
BIL = '190 D 2.5 din 1991 (Bilweb Auctions)'
ANG = '190 D 1992 (Anglia Car Auctions)'
def of(*keys): return tuple(ID[k] for k in keys)
GROUPS = [
    ('Baia de ulei și blocul', (793, 794, 795, 1271, 1116, 473, *of('garnitura_baie', 'lateral_baie', 'senzor')), f'{MAN}, lucrările 01.10-040, 01.10-315 și 01.1014-222; EPC 01/045'),
    ('Pompa de ulei', of('pompa', 'supapa', 'suport_sorb', 'pinion_pompa', 'lant_pompa', 'patina_pompa', 'duze'), f'{MAN}, lucrările 18-210, 18-215 și 18-226; febi 08733; EPC 18/015 și 01/015'),
    ('Lanțul de distribuție', (801, 802, 1347, 1296, 1297, 1298, 1299, 1300, *of('intinzator', 'sina_chiulasa', 'sina_bloc')), f'{MAN}, lucrările 05.10-310 și 05.10-330; febi 10408; EPC 05/015'),
    ('Pompa de injecție la locul ei', (470, 810, 811, 812, 813, 814, 816, 817, 818, 824, 967, 968, 985, 1310, 1316, 1322, 1328, 1329, 1330, *range(1331, 1343)), f'{MAN}, elevația 05.10-330; formele din V43–V50'),
    ('Piese mici ale motorului', (1239, 1240, *of('sigurante', 'axiale', 'pene', 'variator')), f'{MAN}; EPC 03/015, 03/030 și 07/060'),
    ('Cutia de viteze', (515, 518, 519, 520, 521, *range(528, 541), *of('capac_fata', 'inele_dop', 'teanc_axial', 'arcuri_sincron', 'distantiere', 'lagar_spate', 'tabla_marsarier')), 'EPC 26/530, 26/545 și 26/560; fără fotografie a interiorului'),
    ('Filtrul de aer', (653, 654, 655, 656, 657, 1082), f'Mecatechnic MB00168; {ANG}; {MAN}, lucrarea 0932'),
    ('Inscripții și cric', (1099, 1407, 1408, *of('sigla190', 'sigla25', 'clapete_cric', 'suporti_cric')), f'{BIL}; EPC 75/030 și 68/030'),
    ('Podeaua și scaunele', (486, 488, 960, 961, 771, 773, 774, 776, 1024, 1036, *of('traverse', 'console', 'intaritura', 'prinderi_tunel', 'suport_cutie', 'prinderi_centuri', 'console_roti')), f'EPC 61/015 și 63/015; {Q190}'),
    ('Scurgeri și dopuri', of('scurgeri', 'furtun_apa', 'jgheab', 'dopuri_podea', 'dopuri_spate', 'dopuri_fata', 'dopuri_perete'), f'EPC 62/105 și 68/030; {Q190}'),
    ('Izolații fonice', tuple(i for k, i in ID.items() if 'izol' in k), 'EPC 68/085; fără fotografie a piesei montate'),
    ('Etichete', of('eticheta_ulei', 'placuta_tip', 'eticheta_racire', 'etichete_presiune'), 'EPC 58/015; A 601 584 00 40 (Niemöller)'),
    ('Montantul C', (299, 307), 'Geometria din V8–V51, corectată'),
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
    atlas = Atlas(BASE/'W201_V55.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V55.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    before = [list(r) for r in rows]
    noduri.add(atlas, rows)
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
        row[-1] = 'V56'
        entry = [*size, text, 56, title]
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
    with (OUT/'Geometrie_V56.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 55', 'ATLAS 3D 56'), 'W201 Atlas V55', 'W201 Atlas V56')
    post = swap(atlas.post, "entry[4]===55?", "entry[4]===56?'PIESE ȘI CORECTURI V56':entry[4]===55?")
    post = swap(post, "v[4]===55?v[5]:", "v[4]===56?v[5]:v[4]===55?'V55 · '+v[5]:")
    post = swap(post, f'CORECTURI V55 · {sum(r[-1] == "V55" for r in before)} COMPONENTE', f'V56 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|4[0-9]|5[0124])/') == 2
    atlas.post = post.replace('3[0-9]|4[0-9]|5[0124])/', '3[0-9]|4[0-9]|5[0-245])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V56.html')
    print('V56', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
