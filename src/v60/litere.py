"""Literele bastonașe din V45, completate cu semnele care lipseau acolo."""
import bay
from forms import band, union

MORE = {
    'P': [[(0, 0), (0, 1), (.42, 1), (.57, .87), (.57, .6), (.42, .48), (0, .48)]],
    'F': [[(.56, 1), (0, 1), (0, 0)], [(0, .53), (.44, .53)]],
    'K': [[(0, 0), (0, 1)], [(.56, 1), (0, .42)], [(.2, .6), (.58, 0)]],
    'T': [[(.3, 0), (.3, 1)], [(0, 1), (.6, 1)]],
    'W': [[(0, 1), (.16, 0), (.34, .7), (.52, 0), (.68, 1)]],
    'Y': [[(0, 1), (.3, .5), (.6, 1)], [(.3, .5), (.3, 0)]],
    '/': [[(0, 0), (.5, 1)]],
    '.': [[(.08, 0), (.08, .06)]]}


def letters(text, matrix, size, depth=.8, width=.13):
    out, x, flat = [], 0, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]
    for c in text:
        if c in MORE:
            out += [band([((x+a)*size, b*size) for a, b in line], width*size/2, -depth, depth) for line in MORE[c]]
        elif c != ' ':
            out.append(bay.letters(c, flat, size, depth, width).translate([x*size, 0, 0]))
        x += dict(i=.3, l=.4, r=.58, n=.7, g=.7).get(c, .82)
    return union(out).transform(matrix)
