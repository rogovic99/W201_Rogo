"""Reconstrucție locală din V54. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
from compact import compact

GROUPS = [
    ('Sticla farurilor', (619, 635), 'EPC 82/180, Bosch 0 301 067 721 (Classic Mercedes Parts 53875), 190 E Evolution I (The MB Market)'),
]


LENS = ('function w201block(){let q=[];for(let t of Ce)for(let i of t.mats)if(/^(sticlafar|sticlastriatafar|santdeprismafar)/.test(En(i.name))'
        '&&(i.userData.t0?i.opacity>=i.userData.t0[1]:!0)){let k=["transmission","opacity","transparent","roughness","metalness","thickness"],o=k.map(s=>i[s]),c=i.color.clone();'
        'q.push(()=>{k.forEach((s,j)=>{o[j]===void 0?delete i[s]:i[s]=o[j]}),i.color.copy(c)});'
        'i.transmission=1,i.opacity=1,i.transparent=!1,i.roughness=.02,i.metalness=0,i.thickness=1,i.color.setRGB(.975,.985,.98)}return()=>q.forEach(s=>s())}')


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
    atlas = Atlas(BASE/'W201_V54.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V54.csv').open(encoding='utf-8-sig', newline='') as source:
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
        row[-1] = 'V55'
        entry = [*size, text, 55, title]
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
    with (OUT/'Geometrie_V55.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 54', 'ATLAS 3D 55'), 'W201 Atlas V54', 'W201 Atlas V55')
    post = swap(atlas.post, "entry[4]===54?", "entry[4]===55?'CORECTURI V55':entry[4]===54?")
    post = swap(post, "v[4]===54?v[5]:", "v[4]===55?v[5]:v[4]===54?'V54 · '+v[5]:")
    post = swap(post, f'CORECTURI V54 · {sum(r[-1] == "V54" for r in before)} COMPONENTE', f'CORECTURI V55 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|4[0-9]|5[012])/') == 2
    post = post.replace('3[0-9]|4[0-9]|5[012])/', '3[0-9]|4[0-9]|5[0124])/')
    # Fotorealist: geamul farului este un volum închis, deci refractă la intrare și la ieșire. Fără grosime, orice sticlă este tratată
    # ca o folie prin care lumina trece drept. Cele trei materiale ale lui sunt aceeași sticlă limpede.
    post = swap(post, 'try{return n()}finally{for(let[t,i,r,s,a]of e)',
                'let w201v=w201block();try{return n()}finally{w201v();for(let[t,i,r,s,a]of e)')
    post = swap(post, 'function Q1(n){', LENS+'function Q1(n){')
    atlas.post = post
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V55.html')
    print('V55', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
