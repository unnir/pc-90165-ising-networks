"""Reconstruct the two PC-90165 witnesses with rational coordinates."""
from collections import Counter
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
G_WORD = "ad68780241570098412ac1219302610"
H_WORD = "ad6b01c430881d5e0014248c57c0000"
D_WORD = "2ab1813025a1603090"

# Terminals are 0,1,2. New vertices start at 3. Empty trees cost no bonds.
EMPTY = ()
STAR_FACES = ((0, 1, 3), (1, 2, 3), (2, 0, 3))
RING_FACES = ((0, 1, 3), (1, 2, 4), (2, 0, 5),
              (0, 3, 5), (1, 4, 3), (2, 5, 4), (3, 4, 5))
STAR_EDGES = ((3, 0), (3, 1), (3, 2))
RING_EDGES = ((3, 0), (3, 1), (4, 1), (4, 2), (5, 2), (5, 0),
              (3, 4), (4, 5), (5, 3))
STAR = (EMPTY,) * 3


def ternary(word):
    bits = iter(bin(int(word, 16))[2:])

    def read():
        return EMPTY if next(bits) == '0' else (read(), read(), read())

    tree = read()
    assert next(bits, None) is None
    return tree


def exchange(t, a, b):
    """Exchange two terminals of a star-only tree, keeping cyclic child order."""
    if not t:
        return t
    assert len(t) == 3
    p = [0, 1, 2]
    p[a], p[b] = p[b], p[a]
    # The slot (i,i+1) now has old endpoints p[i], p[i+1] in reverse order.
    return tuple(exchange(t[p[(i+1) % 3]], 0, 1) for i in range(3))


def ring(inner):
    return (EMPTY,) * 6 + (inner,)


def degree_nine(depth):
    if depth == 0:
        return EMPTY
    return ring((degree_nine(depth-1),) * 3)


def degree_eleven():
    g, h, d = (ternary(w) for w in (G_WORD, H_WORD, D_WORD))
    a = (EMPTY, EMPTY, EMPTY, g, exchange(g, 1, 2), EMPTY, d)
    b = (exchange(h, 0, 1), h, EMPTY)
    return ring((a, b, exchange(b, 0, 1)))


def parts(tree):
    if len(tree) == 3:
        return STAR_EDGES, STAR_FACES
    assert len(tree) == 7
    return RING_EDGES, RING_FACES


def corner(i, j):
    return ((i+2*j) % 3, Q(2*i+j, 3), Q(j-i, 3))


class Cell:
    def __init__(self):
        self.points = []
        self.edges = []

    def vertex(self, x, y):
        v = (len(self.points), x, y)
        self.points.append([str(x % 1), str(y % 1)])
        return v

    def edge(self, u, v):
        i, x, y = u
        j, s, t = v
        self.edges.append(dict(u=i, v=j, shift=[s//1-x//1, t//1-y//1]))

    def fill(self, triangle, tree):
        if not tree:
            return
        edges, faces = parts(tree)
        if len(tree) == 3:
            weights = ((1, 1, 1),)
        else:
            weights = ((4, 4, 1), (1, 4, 4), (4, 1, 4))
        v = list(triangle)
        for w in weights:
            xy = [sum(w[j]*triangle[j][k] for j in range(3))/sum(w) for k in (1, 2)]
            v.append(self.vertex(*xy))
        for i, j in edges:
            self.edge(v[i], v[j])
        for f, sub in zip(faces, tree):
            self.fill(tuple(v[k] for k in f), sub)

    def json_data(self, q):
        order = list(map(int, (HERE / 'orders' / f'q{q}.txt').read_text().split()))
        n = len(self.points)
        assert sorted(order) == list(range(n))
        label = {old: new for new, old in enumerate(order)}
        vertices = [self.points[i] for i in order]
        edges = [dict(u=label[e['u']], v=label[e['v']], shift=e['shift']) for e in self.edges]
        degree = Counter(e[k] for e in edges for k in ('u', 'v'))
        assert n == {9: 164, 11: 560}[q] and len(edges) == 3*n
        assert len(degree) == n and max(degree.values()) == q
        return dict(schema=1, q_budget=q, vertices=vertices, edges=edges, precision_bits=80)


def network(q):
    cell = Cell()
    for i in range(3):
        cell.vertex(*corner(i, 0)[1:])
    faces = []
    for i in range(3):
        t = (corner(i, 0), corner(i+1, 0), corner(i, 1))
        for j in range(3):
            cell.edge(t[j], t[(j+1) % 3])
        faces.append(t)
    trees = (degree_nine(4), STAR, EMPTY) if q == 9 else (degree_eleven(),)*2 + (STAR,)
    for t, p in zip(faces, trees):
        cell.fill(t, p)
    return cell.json_data(q)


if __name__ == '__main__':
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit('Run python3 -IS build.py OUTPUT_DIRECTORY')
    for budget, name in [(11, 'submission'), (9, 'q9/submission')]:
        data = network(budget)
        path = Path(sys.argv[1]) / name
        path.mkdir(parents=True, exist_ok=True)
        (path/'network.json').write_text(json.dumps(data, separators=(',', ':')) + '\n')
        print(f"q={budget}  V={len(data['vertices'])}  E={len(data['edges'])}")
