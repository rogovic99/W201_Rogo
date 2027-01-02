"""Scoate cele două dopuri de sub stopuri (1473).

V56 le pusese pe panoul din spate numai după planșa 68/030, care nu arată locul. Fotografia proprietarului arată tabla netedă sub stopul din stânga,
iar proprietarul a confirmat că nu există dop pe nicio parte.
"""
NODE = 1473


def parts():
    return {}


def patch(atlas):
    out, gone = [], 0
    for p in atlas.parts(NODE):
        v, _, f, *_ = atlas.data_of(p)
        q = v[f]
        drop = (q[:, :, 0].min(1) > 2050) & (q[:, :, 1].min(1) > 585) & (q[:, :, 1].max(1) < 620)
        gone += drop.sum()
        out.append(atlas.keep(p, ~drop) if drop.any() else p)
    assert gone > 200, gone
    atlas.g['meshes'][atlas.g['nodes'][NODE]['mesh']]['primitives'] = out
