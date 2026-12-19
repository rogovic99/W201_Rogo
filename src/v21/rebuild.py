"""Reconstrucție locală din V20. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import body
import wiper

GROUPS = [
    ('Ștergător', (1226, 1227, 1228), 'EPC 82/120 și fotografii 190 E 1991, 190 D 1992'),
    ('Mecanism ștergător', (830, 831, 832, 833, 834), 'EPC 82/120 și fotografii 190 E 1991'),
    ('Duze parbriz', (1011,), 'EPC 86/015 și desen cotat W201'),
    ('Zona parbrizului', (342, 914), 'EPC 83/165 și 67/015'),
    ('Clapetă rezervor', (423,), 'EPC 63/075 și fotografii 190 E 1991'),
    ('Stâlp C și jgheaburi', (741, 788, 409, 417), 'EPC 69/060, 69/015 și fotografii 190 E 1991'),
    ('Rama lunetei', (742,), 'EPC 67/030 și secțiuni V20'),
    ('Rama geamurilor', (1200, 1201, 1202, 1203), 'Secțiuni V20 și fotografii 190 E 1991'),
    ('Montant A', (110, 298, 303, 913), 'Oglindire după partea stângă V20'),
    ('Pasaje spate', (131, 132, 134, 410, 418, 772, 773, 1112), 'EPC 61/045 și secțiuni V20'),
    ('Bară față', (149, 150), 'Secțiuni V20'),
]


def build():
    atlas = Atlas(BASE/'W201_V20.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V20.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = {}
    for module in (wiper, body):
        result = module.update(atlas)
        assert not set(result) & set(changed), set(result) & set(changed)
        changed.update(result)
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
        row[5:12] = [text, source, "Profil estimat", *size, count]
        row[-1] = 'V21'
        entry = [*size, text, 21, title]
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
    np.savez_compressed(OUT/'piese.npz', **arrays)
    order = {i: k for k, i in enumerate(changed)}
    with (OUT/'Geometrie_V21.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 20', 'ATLAS 3D 21'), 'W201 Atlas V20', 'W201 Atlas V21')
    post = swap(atlas.post, "entry[4]===20?", "entry[4]===21?'FORMĂ REVIZUITĂ ÎN V21':entry[4]===20?")
    post = swap(post, "v[4]===20?v[5]", "v[4]===21?v[5]:v[4]===20?'V20 · '+v[5]")
    post = swap(post, 'EXTERIOR V20 · 7 COMPONENTE', f'EXTERIOR V21 · {len(changed)} COMPONENTE')
    # Duzele stau pe capotă, dar rămân în ansamblul spălătorului: se rotesc odată cu ea.
    start = 'function jo(n){'
    post = swap(post, start, "const wq=n=>/^Rezervor spălător/.test(n.name);"+start)
    post = swap(post, 'if(Vp(n)){let e=new Kt()', """if(wq(n)){let q=new Kt().setFromAxisAngle(new R(0,0,1),pA*bs);
for(let e of n.subs)/^Duze/.test(e.name)&&!e.whole&&(e.obj.quaternion.copy(q),e.obj.position.add(hx.clone().sub(hx.clone().applyQuaternion(q))))}
if(Vp(n)){let e=new Kt()""")
    post = swap(post, 'Ce.filter(Vp).forEach(jo)', 'Ce.filter(n=>Vp(n)||wq(n)).forEach(jo)')
    assert post.count('/^V1[23456789]/') == 2
    atlas.post = post.replace('/^V1[23456789]/', '/^V(1[2-9]|20)/')
    atlas.save(OUT/'W201_V21.html')
    print('V21', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții')


if __name__ == '__main__':
    build()
