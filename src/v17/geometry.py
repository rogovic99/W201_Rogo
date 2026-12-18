"""Profilele ornamentelor laterale. Toate cotele sunt în mm, estimate pe V16."""
import numpy as np

# Domenii pe care există suport continuu, în coordonatele atlasului.
LIMITS = {137: (-1110, -868), 141: (-834, 163), 143: (190, 837), 139: (1518, 1964)}


def surface(triangles, x, y):
    """Prima intersecție din exterior, pe axa transversală."""
    a, b, c = triangles.transpose(1, 0, 2)
    u, v = b - a, c - a
    r = [x, y] - a[:, :2]

    def det(p, q):
        return p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]

    with np.errstate(divide='ignore', invalid='ignore'):
        s, t = det(r, v) / det(u, v), det(u, r) / det(u, v)
        valid = (s >= 0) & (t >= 0) & (s + t <= 1)
    if not valid.any():
        raise ValueError(f'Lipsește suportul la {x}, {y}')
    return (a[valid, 2] + s[valid]*u[valid, 2] + t[valid]*v[valid, 2]).max()


def strip(i, triangles, chrome):
    side = -1 if i % 2 else 1
    lo, hi = LIMITS[i if side < 0 else i-1]
    # Secțiune cu spate plat și muchii rotunjite, înălțime și relief.
    if chrome:
        lo, hi = lo+2, hi-2
        half = [(4.25, 2.6), (4.25, 3.2), (4, 3.85), (3.4, 4.25), (2, 4.5)]
    else:
        half = [(6, -0.65), (6, 1.6), (5.8, 2.3), (5.2, 2.9), (4.5, 3.1)]
    profile = half + [(-h, z) for h, z in reversed(half)]
    steps = np.linspace(lo+4, hi-4, int((hi-lo)/6)+2)
    rings = []
    xmin = triangles[:,:,0].min(axis=1)
    xmax = triangles[:,:,0].max(axis=1)
    for x in [lo, lo+0.5, lo+1.6, *steps, hi-1.6, hi-0.5, hi]:
        y = np.interp(x, [-1110, 165, 840, 1964], [495, 503, 507, 512])
        scale = np.interp(min(x-lo, hi-x), [0, .5, 1.6, 4], [.55, .8, .96, 1])
        section = triangles[(xmin <= x) & (xmax >= x)]
        rings.append([(x, y+h*scale, side*(surface(section, x, y+h*scale)+z))
                      for h, z in profile])
    w = len(profile)
    vertices = np.array(rings).reshape(-1, 3)
    faces = []
    for j in range(len(rings)-1):
        for k in range(w):
            a, b = j*w+k, j*w+(k+1)%w
            faces.extend([(a, b, a+w), (b, b+w, a+w)])
    end = len(vertices)-w
    for k in range(1, w-1):
        faces.extend([(0, k+1, k), (end, end+k, end+k+1)])
    faces = np.array(faces)
    if side < 0:
        faces = faces[:, ::-1]
    a, b, c = vertices[faces].transpose(1, 0, 2)
    normals = np.zeros_like(vertices)
    cross = np.cross(b-a, c-a)
    for k in range(3):
        np.add.at(normals, faces[:, k], cross)
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    return vertices/1000, normals, faces
