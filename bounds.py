"""Exact integer certificates for two recursively decorated Ising families."""
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
import json

from build import (HERE, EMPTY, STAR_EDGES, STAR_FACES, RING_EDGES, RING_FACES,
                   degree_eleven, parts, ring)

SCALE = 10**55
# q, a finite depth, z lower and upper tests, a subsolution at the upper test,
# and the decimal enclosure to be proved for the sequence's supremum.
TESTS = [
    (9, 22, '0.64084763547160', '0.64084763547170', '0.62424032241190',
     '4.49475020323', '4.49475020324'),
    (11, 6, '0.67299457122930', '0.67299457122941', '0.67642654887419',
     '5.05027528983', '5.05027528984'),
]


def mark(tree, q):
    """Count all edges first. Reserve two bonds per corner at each chosen face."""
    degree = Counter()
    leaves = []
    next_id = 3

    def assign(t, corners):
        nonlocal next_id
        if t == EMPTY:
            leaves.append(corners)
            return
        edges, faces = parts(t)
        count = 1 if len(t) == 3 else 3
        v = corners + tuple(range(next_id, next_id+count))
        next_id += count
        for a, b in edges:
            degree.update((v[a], v[b]))
        for f, sub in zip(faces, t):
            assign(sub, tuple(v[j] for j in f))

    assign(tree, (0, 1, 2))
    assert [degree[i] for i in range(3)] == [2, 2, 2]
    selected = 0
    slots = iter(leaves)

    def visit(t):
        nonlocal selected
        if t:
            return tuple(map(visit, t))
        tri = next(slots)
        if min(tri) >= 3 and all(degree[i]+2 <= q for i in tri):
            degree.update(tri*2)
            selected += 1
            return None
        return EMPTY

    pattern = visit(tree)
    assert max(degree.values()) <= q
    return pattern, next_id-3, selected


def defect(mask, tri):
    a, b, c = ((mask >> i) & 1 for i in tri)
    if a == b == c:
        return 3
    return 0 if b == c else 1 if a == c else 2


def kernels(edges, faces, count):
    for boundary in (1, 2, 4, 0):
        terms = []
        for inner in range(1 << count):
            mask = boundary + 8*inner
            k = sum(((mask >> i) ^ (mask >> j)) & 1 for i, j in edges)
            terms.append((k, tuple(defect(mask, f) for f in faces)))
        yield terms


KERNEL = {
    3: list(kernels(STAR_EDGES, STAR_FACES, 1)),
    7: list(kernels(RING_EDGES, RING_FACES, 3)),
}


def interval(v):
    a, b = v.numerator*SCALE, v.denominator
    return (a//b, -(-a//b))


def transfer(tree, z, r):
    """Enclose the new single-defect ratio. Intervals use units of 10^-55."""
    one = (SCALE, SCALE)
    weights = [interval(z**i) for i in range(10)]

    @cache
    def visit(t):
        if t is None:
            return (interval(r),)*3 + (one,)
        if t == EMPTY:
            return (one,)*4
        children = list(map(visit, t))
        vals = []
        for terms in KERNEL[len(t)]:
            lo = hi = 0
            for k, masks in terms:
                a, b = weights[k]
                for child, j in zip(children, masks):
                    u, v = child[j]
                    a *= u
                    b *= v
                lo += a
                hi += b
            vals.append((lo, hi))
        # All entries in this node have the same omitted scale.
        x, y = vals[-1]
        assert x > 0
        return tuple((a*SCALE//y, -(-b*SCALE//x)) for a, b in vals[:3]) + (one,)

    raw = visit(tree)
    visit.cache_clear()
    # The unfilled annulus forces equality of the three exact ratios.
    low = max(a for a, b in raw[:3])
    high = min(b for a, b in raw[:3])
    assert 0 < low <= high
    return Q(low, SCALE), Q(high, SCALE)


def transition(z, r, q):
    def u(t):
        return (1-z*z*t)/(1+3*z*z*t)

    a, b, c = u(r), u(z/(1-z+z*z)), u(1 if q == 9 else r)
    return 3*(a*b+b*c+c*a)-1


def check_core():
    """Check all eight coefficients of the normalized 3-site twist identity."""
    faces = []
    for i in range(3):
        triangle = []
        for a, b in ((i, 0), (i+1, 0), (i, 1)):
            triangle.append(((a+2*b) % 3, (2*a+b)//3, (b-a)//3))
        faces.append(triangle)
    total = [0]*8
    for s, t in product(range(2), repeat=2):
        for spins in product((-1, 1), repeat=3):
            values = []
            for tri in faces:
                u, v, w = (spins[j]*(-1)**((s*x+t*y) % 2) for j, x, y in tri)
                values.append(u*v+v*w+w*u)
            for i in range(8):
                term = -1 if s == t == 0 else 1
                for j, value in enumerate(values):
                    if i & (1 << j):
                        term *= value
                total[i] += term
    assert total == [16, 0, 0, -48, 0, -48, -48, 0]


def temperatures(z):
    x = (1-z)/(1+z)
    assert 0 < x < 1
    s = sum(x**(2*i+1)/(2*i+1) for i in range(32))
    tail = x**65/(65*(1-x*x))
    return 1/(s+tail), 1/s


def cross_check(q, pattern):
    """Test the scalar identity right at the evaluator's 80-bit sign bracket."""
    folder, depth = (HERE / 'q9', 4) if q == 9 else (HERE, 1)
    record = json.loads((folder / 'check_output.txt').read_text())
    for i, x in enumerate(map(Q, record['critical_weight_interval'])):
        z = (1-x)/(1+x)
        r = Q(1)
        for _ in range(depth):
            r = transfer(pattern, z, r)[1-i]
        # At smaller x the temperature is higher. The twist expression is negative.
        assert (2*i-1)*transition(z, r, q) > 0
    print(f"q={q}  scalar transfer agrees at both certified critical-weight endpoints")


def verify(q, depth, low, high, trial, lower, upper):
    if q == 9:
        pattern, n, k = ring((None,)*3), 4, 3
    else:
        pattern, n, k = mark(degree_eleven(), q)
        assert (n, k) == (278, 41)
    cross_check(q, pattern)
    small_depth, small_z, goal = {
        9: (6, Q('0.640839'), Q('4.4946')),
        11: (2, Q('0.672981'), Q('5.05')),
    }[q]
    r = Q(1)
    size = 0
    for _ in range(small_depth):
        r = transfer(pattern, small_z, r)[1]
        size = n + k*size
    sites = 4 + (1 if q == 9 else 2)*size
    assert temperatures(small_z)[0] > goal
    assert transition(small_z, r, q) > 0
    print(f"  also depth={small_depth}  V={sites}  theta > {float(goal)}")
    z0, z1, a = map(Q, (low, high, trial))
    assert 0 < z0 < z1 < 1 and 0 < a < 1
    assert Q(lower) < temperatures(z0)[0] < temperatures(z1)[1] < Q(upper)
    r = Q(1)
    size = 0
    for _ in range(depth):
        r = transfer(pattern, z0, r)[1]
        assert 0 < r <= 1
        size = n + k*size
    success = transition(z0, r, q)
    fixed = transfer(pattern, z1, a)[0]-a
    exclusion = -transition(z1, a, q)
    assert min(success, fixed, exclusion) > 0
    sites = 4 + (1 if q == 9 else 2)*size
    print(f"q={q}  template={n}  holes={k}  depth={depth}  V={sites}")
    print(f"  theta at this depth and the limiting theta both lie in ({lower}, {upper})")
    print("  lower test, invariant and upper test, rounded down in units of 10^-18",
          *(int(x*10**18) for x in (success, fixed, exclusion)))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run python3 -BS bounds.py')
    check_core()
    for test in TESTS:
        verify(*test)
