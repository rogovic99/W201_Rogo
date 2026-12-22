"""Finisajul barelor: spoilerul din față și fusta din spate trec din negru în culoarea panourilor Sacco.

Forma rămâne cea din V42, triunghi cu triunghi. Se schimbă numai materialul corpurilor vopsite.
"""
import numpy as np

CLADDING, BLACK = 22, 185


def bodies(v, f):
    """Numărul corpului pentru fiecare triunghi. Corpurile sunt scrise pe rând; unul se încheie când suprafața lui s-a închis.

    Vecinătatea nu ajunge: nervurile inserției din fante împart vârfuri cu învelișul spoilerului.
    """
    _, w = np.unique(v.round(3), axis=0, return_inverse=True)
    label, body, odd = np.zeros(len(f), int), 0, set()
    for k, (a, b, c) in enumerate(w.ravel()[f].tolist()):
        label[k] = body
        for edge in ((a, b), (b, c), (c, a)):
            odd ^= {(min(edge), max(edge))}
        body += not odd
    assert not odd
    return label


def painted(low, high):
    """Corpurile vopsite: învelișul coboară sub inserția fantelor (Y 293), iar banda începe la Y 361 în spate."""
    return low < 260 and high < 400


def repaint(atlas, i):
    k, = [k for k, p in enumerate(atlas.parts(i)) if p['material'] == BLACK]
    v, n, f, c, t = atlas.data_of(atlas.parts(i)[k])
    assert c is None and t is None, i
    label = bodies(v, f)
    paint = np.zeros(len(f), bool)
    for b in np.unique(label):
        y = v[f[label == b], 1]
        if painted(y.min(), y.max()):
            paint |= label == b
    assert 0 < paint.sum() < len(f), i

    old = atlas.parts(i)[k]
    atlas.parts(i)[k:k+1] = [atlas.keep(old, paint, CLADDING), atlas.keep(old, ~paint)]


def update(atlas):
    for i in (149, 153):
        repaint(atlas, i)
    return {
        149: 'Spoiler în culoarea panourilor Sacco, cu trei fante late și inserție neagră în spatele lor.',
        153: 'Numai banda de protecție este neagră. Buza de sus și fusta de jos sunt în culoarea panourilor Sacco.',
    }
