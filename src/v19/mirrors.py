"""Oglinzi asimetrice după 72/150 și 72/175. Păstrăm bazele V18."""
import numpy as np
from solid import loft, mesh, rounded


def update(a):
    labels = {}
    for i, side, width, height, slope in [(852, -1, 142, 131, .38), (856, 1, 190, 113, .27)]:
        def ring(depth, inset, radius, shift=0):
            # Secțiune ușor trapezoidală. Gura se deschide spre spatele mașinii.
            u, h = rounded(width-2*inset, height-2*inset, radius, 10).T
            s = u+width/2+shift
            z = 797+s+depth*.23
            y = 940+h*(1-.055*u/width)+.02*u
            x = -619+slope*s+depth*(.8+.28*s/width)
            return np.c_[x, y, side*z]

        shell = loft([ring(*p) for p in [
            (-66, 32, 18, 8), (-64, 24, 22, 6), (-60, 16, 24, 4), (-54, 10, 25, 2),
            (-46, 5, 25), (-36, 2, 24), (-24, .6, 22), (-10, 0, 20),
            (-3, 0, 19), (-1, .6, 18.4), (0, 2, 17), (0, 5, 14),
            (-1, 6, 13), (-4, 6.5, 12.5), (-15, 7, 12)]])
        gasket = loft([ring(*p) for p in [(-14, 6.6, 12.4), (-3, 6.6, 12.4), (-2, 7.3, 11.7),
                                          (-2, 8.6, 10.4), (-3, 9.2, 9.8), (-14, 9.2, 9.8)]], closed=True)
        glass = loft([ring(*p) for p in [(-8, 10, 9), (-5, 10, 9), (-4, 10.7, 8.3)]])
        seat = loft([ring(-15.1, 42, 9), ring(-8, 42, 9)])
        a.parts(i)[:] = [a.primitive(125, *mesh(shell+seat)), a.primitive(88, *mesh(gasket))]
        a.parts(i+1)[:] = [a.primitive(126, *mesh(glass, 20))]
        labels[i] = 'Carcasă cu buză rotunjită și garnitură interioară, profil '+('înalt' if side < 0 else 'lat')
        labels[i+1] = 'Sticlă retrasă în carcasă, cu muchie teșită'
    return labels
