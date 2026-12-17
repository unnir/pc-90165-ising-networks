"""Optional direct tests for the two intermediate cells in Section 6.

Construct every bond. Sum over spins in reverse insertion order, with positive
weights and outward integer rounding. The calculation of the four partition
sums uses no triangle transfer identities.
"""
from collections import Counter
from fractions import Fraction as Q
import sys

from build import Cell, EMPTY, STAR, corner, degree_nine, degree_eleven
from bounds import mark, temperatures


def materialize(q):
    if q == 9:
        patches = (degree_nine(6), STAR, EMPTY)
    else:
        inner = degree_eleven()
        marked, _, _ = mark(inner, 11)

        def insert(tree):
            return inner if tree is None else tuple(map(insert, tree))

        outer = insert(marked)
        patches = (outer, outer, STAR)
    cell = Cell()
    for i in range(3):
        cell.vertex(*corner(i, 0)[1:])
    for i, patch in enumerate(patches):
        f = (corner(i, 0), corner(i+1, 0), corner(i, 1))
        for j in range(3):
            cell.edge(f[j], f[(j+1) % 3])
        cell.fill(f, patch)
    n = len(cell.points)
    assert n == {9: 1460, 11: 23356}[q]
    assert len(set(map(tuple, cell.points))) == n
    bonds = set()
    for e in cell.edges:
        i, j = e['u'], e['v']
        x, y = e['shift']
        assert i != j
        bonds.add((i, j, x, y) if i < j else (j, i, -x, -y))
    assert len(bonds) == len(cell.edges) == 3*n
    degrees = Counter(v for i, j, x, y in bonds for v in (i, j))
    assert len(degrees) == n and max(degrees.values()) == q
    return n, sorted(bonds)


def plan(n, bonds):
    """Compile the variable elimination into small tables of factor indices."""
    buckets = [[] for _ in range(n)]
    for k, (i, j, x, y) in enumerate(bonds):
        buckets[j].append((k, (i, j)))
    for v in reversed(range(n)):
        factors = buckets[v]
        nodes = sorted(set().union(*(s for k, s in factors)))
        assert nodes[-1] == v and len(nodes) <= 5
        maps = []
        for k, scope in factors:
            pos = [nodes.index(i) for i in scope]
            indices = [sum(((b >> j) & 1) << a for a, j in enumerate(pos))
                       for b in range(1 << len(nodes))]
            maps.append((k, indices))
        if v:
            buckets[nodes[-2]].append((len(bonds) + n-1-v, nodes[:-1]))
        yield 1 << (len(nodes)-1), maps


def spin_sums(bonds, steps, z):
    p, d = z.numerator, z.denominator
    edges = [((a, a), (b, b), (b, b), (a, a)) for a, b in ((d, p), (p, d))]
    result = []
    for s, t in ((0, 0), (0, 1), (1, 0), (1, 1)):
        factors = [edges[(s*x+t*y) % 2] for i, j, x, y in bonds]
        exponent = 0
        for half, maps in steps:
            low = [1]*(2*half)
            high = [1]*(2*half)
            for k, indices in maps:
                f = factors[k]
                for a, j in enumerate(indices):
                    l, h = f[j]
                    low[a] *= l
                    high[a] *= h
                factors[k] = None
            sums = [(low[i]+low[i+half], high[i]+high[i+half]) for i in range(half)]
            # Every entry in this new factor gets the same power-of-two scale.
            shift = max(0, max(h for _, h in sums).bit_length()-150)
            exponent += shift
            factors.append([(l >> shift, -((-h) >> shift)) for l, h in sums])
        (l, h), = factors[-1]
        result.append((l << exponent, h << exponent))
    return result


def verify(q, test, goal):
    n, bonds = materialize(q)
    steps = list(plan(n, bonds))
    z = Q(test)
    assert temperatures(z)[0] > Q(goal)
    aligned, *twisted = spin_sums(bonds, steps, z)
    diff = aligned[0] - sum(h for _, h in twisted)
    assert diff > 0
    surplus = diff * 10**12 // aligned[1]
    print(f'q={q}  V={n}  E={len(bonds)}  z={test}  theta > {goal}')
    print(f'  (Z00-Z01-Z10-Z11)/Z00 >= {surplus} x 10^-12')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run python3 -ESB finite.py')
    verify(9, '0.640839', '4.4946')
    verify(11, '0.672981', '5.05')
