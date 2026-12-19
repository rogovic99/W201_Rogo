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
            z = 797+s+depth*.23-11*(1-s/width)
            y = 940+h*(1-.11*u/width)+.012*u
            x = -619+slope*s+depth*(.8+.28*s/width)
            return np.c_[x, y, side*z]

        shell = loft([ring(*p) for p in [
            # Capacul se aplatizează spre pivot. Rostul de 1,6 mm urmează
            # conturul rama–capac din fotografiile Benzwerk 5W45 și 4RGR.
            (-66, 23, 15, 5), (-64, 15, 17, 3), (-60, 9, 19, 2), (-54, 5, 19, 1),
            (-46, 2, 18), (-37, .7, 17), (-31, .45, 16), (-29, 1, 15.5),
            (-28.5, 2.4, 14), (-26.9, 2.4, 14), (-26.4, .75, 15.5),
            (-25, .25, 16), (-10, 0, 16), (-3, 0, 16), (-1, .6, 15.4),
            (0, 2, 14), (0, 5, 11), (-1, 6, 10), (-5, 6.5, 9.5), (-15, 7, 9)]])
        gasket = loft([ring(*p) for p in [(-14, 6.6, 9.4), (-3, 6.6, 9.4), (-2, 7.3, 8.7),
                                          (-2, 8.6, 7.4), (-3, 9.2, 6.8), (-14, 9.2, 6.8)]], closed=True)
        glass = loft([ring(*p) for p in [(-10, 11, 6), (-7, 11, 6), (-6, 11.7, 5.3)]])
        seat = loft([ring(-15.1, 42, 9), ring(-10, 42, 9)])
        a.parts(i)[:] = [a.primitive(125, *mesh(shell+seat)), a.primitive(88, *mesh(gasket))]
        a.parts(i+1)[:] = [a.primitive(126, *mesh(glass, 20))]
        labels[i] = 'Carcasă cu rost între capac și ramă și garnitură interioară, profil '+('înalt' if side < 0 else 'lat')
        labels[i+1] = 'Sticlă retrasă în carcasă, cu muchie teșită'
    return labels
