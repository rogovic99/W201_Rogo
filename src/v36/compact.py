"""Scoate din atlas geometria înlocuită în versiunile trecute, rămasă fără nicio piesă care s-o folosească."""


def compact(atlas):
    g = atlas.g
    assert not set(g) & {'animations', 'skins'}, 'alte referințe la accesorii'
    prims = [p for m in g['meshes'] for p in m['primitives']]
    assert not any('targets' in p or 'extensions' in p for p in prims)
    used = sorted({k for p in prims for k in (p['indices'], *p['attributes'].values())})
    assert not any('sparse' in g['accessors'][k] for k in used)
    images = g.get('images', [])
    views = sorted({g['accessors'][k]['bufferView'] for k in used} | {i['bufferView'] for i in images if 'bufferView' in i})
    before, buf, fresh = len(atlas.buf), bytearray(), []
    for k in views:
        view = g['bufferViews'][k]
        assert view['buffer'] == 0
        start = view.get('byteOffset', 0)
        buf.extend(b'\0'*(-len(buf) % 4))
        fresh.append(dict(view, byteOffset=len(buf)))
        buf.extend(atlas.buf[start:start+view['byteLength']])
    place, number = {k: n for n, k in enumerate(views)}, {k: n for n, k in enumerate(used)}
    g['accessors'] = [dict(g['accessors'][k], bufferView=place[g['accessors'][k]['bufferView']]) for k in used]
    g['bufferViews'] = fresh
    for i in images:
        if 'bufferView' in i:
            i['bufferView'] = place[i['bufferView']]
    for p in prims:
        p['indices'] = number[p['indices']]
        p['attributes'] = {name: number[k] for name, k in p['attributes'].items()}
    atlas.buf[:] = buf
    return before-len(buf)
