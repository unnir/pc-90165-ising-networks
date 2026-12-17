"""Independent exact check using four twisted spin sums, with no verifier imports."""
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
import json
import sys


def elimination(graph):
    """Plan a spin elimination using only the actual bonds of the submitted cell."""
    n = len(graph['vertices'])
    neighbors = [set() for _ in range(n)]
    for e in graph['edges']:
        a, b = e['u'], e['v']
        assert a != b
        neighbors[a].add(b)
        neighbors[b].add(a)
    remaining = set(range(n))
    order = []
    while remaining:
        v = min(remaining, key=lambda a: (len(neighbors[a]), a))
        ns = neighbors[v]
        order.append(v)
        remaining.remove(v)
        if remaining:
            assert ns, "disconnected cell"
        for a in ns:
            neighbors[a].update(ns)
            neighbors[a].difference_update((a, v))
    return order


def spin_sum(graph, base, order, twist):
    """Evaluate the unnormalized twisted polynomial at one large integer."""
    rank = {v: i for i, v in enumerate(order)}
    buckets = [[] for _ in order]
    for e in graph['edges']:
        i, j = sorted((rank[e['u']], rank[e['v']]))
        x, y = e['shift']
        w = base if (twist[0]*x + twist[1]*y) % 2 == 0 else -base
        buckets[i].append(((i, j), (1+w, 1-w, 1-w, 1+w)))
    for i, factors in enumerate(buckets):
        scope = sorted(set().union(*(s for s, _ in factors)))
        assert scope[0] == i
        tail = tuple(scope[1:])
        loc = [(tuple(scope.index(j) for j in s), values) for s, values in factors]
        # All original and accumulated factors are invariant under global flip.
        # Evaluate one representative of each pair of opposite assignments.
        values = [0] * (1 << len(tail))
        for mask in range(max(1, len(values)//2)):
            subtotal = 0
            for spin in (0, 1):
                bits = mask*2 + spin
                fs = []
                for axes, val in loc:
                    idx = sum(((bits >> j) & 1) << k for k, j in enumerate(axes))
                    fs.append(val[idx])
                subtotal += prod(sorted(fs, key=int.bit_length))
            values[mask] = values[-1-mask] = subtotal
        if not tail:
            assert i == len(order)-1
            return values[0]
        buckets[tail[0]].append((tail, values))
        buckets[i] = []


def reconstruct(graph):
    n, m = len(graph['vertices']), len(graph['edges'])
    # Every signed coefficient has absolute value at most 2**m.
    step = m + 2
    base = 1 << step
    order = elimination(graph)
    total = sum((-1 if a == b == 0 else 1)*spin_sum(graph, base, order, (a, b))
                for a, b in product((0, 1), repeat=2))
    total, rem = divmod(total, 1 << (n+1))
    assert rem == 0
    coeff = []
    for _ in range(m+1):
        a = total & (base-1)
        if a >= base//2:
            a -= base
        assert abs(a) <= 1 << m
        coeff.append(a)
        total = (total-a) >> step
    assert total == 0 and coeff[0] == 1
    while coeff[-1] == 0:
        coeff.pop()
    return coeff


def sign_at(coeff, t):
    a, d = t.numerator, t.denominator
    p, power = coeff[-1], 1
    for v in reversed(coeff[:-1]):
        power *= d
        p = a*p + v*power
    return (p > 0) - (p < 0)


def inverse_temperature(x, count=36):
    """Return rigorous lower and upper bounds on artanh(x)."""
    t = sum(x**(2*k+1)/(2*k+1) for k in range(count))
    return t, t + x**(2*count+1)/((2*count+1)*(1-x*x))


def check(graph, record):
    if not __debug__:
        raise RuntimeError("Run without -O so that all checks are active.")
    coeff = reconstruct(graph)
    assert coeff == record['critical_polynomial']
    a, b = map(Fraction, record['critical_weight_interval'])
    assert 0 < a < b < 1 and sign_at(coeff, a) == 1 and sign_at(coeff, b) == -1
    # Refine the isolated root to check the outward rounded temperature claim.
    for _ in range(10):
        mid = (a+b)/2
        if sign_at(coeff, mid) > 0:
            a = mid
        else:
            b = mid
    lo = 1/inverse_temperature(b)[1]
    hi = 1/inverse_temperature(a)[0]
    x, y = record['theta_decimal_interval']
    assert Fraction(x) <= lo < hi <= Fraction(y)
    assert record['valid'] is record['research_target_met'] is True
    assert record['status'] == 'target_met'
    refs = record['reference_comparisons']
    assert {r['provenance'] for r in refs} == {'published', 'internal'}
    threshold = max(Fraction(r['theta_interval'][1]) for r in refs)
    margin = Fraction(record['minimum_margin_theta'])
    assert margin == {9: Fraction(1, 50), 11: Fraction(1, 10)}[graph['q_budget']]
    assert threshold + margin == Fraction(record['required_theta_lower_bound'])
    assert lo > threshold + margin
    digits = int((lo-threshold-margin)*10**12)
    print(f"q={graph['q_budget']}  V={len(graph['vertices'])}  E={len(graph['edges'])}")
    print(f"All {len(coeff)} stored coefficients match. All higher coefficients vanish.")
    print(f"Opposite exact signs at the root bracket. Confirmed theta in [{x}, {y}].")
    print(f"Surplus over the stronger reference plus {margin} exceeds "
          f"0.{digits:012d}.")


if __name__ == '__main__':
    check(*(json.loads(Path(s).read_text()) for s in sys.argv[1:]))
