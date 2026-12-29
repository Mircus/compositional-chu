"""Three agents in a loop agreeing on a theme: largest number of themes for link capacity n."""
from itertools import product


def _ok(S, n):
    for proj in ((0, 1), (1, 2), (0, 2)):
        if len({(t[proj[0]], t[proj[1]]) for t in S}) < len(S):
            return False
    AB, BC, AC = ({(t[i], t[j]) for t in S} for i, j in ((0, 1), (1, 2), (0, 2)))
    return all(t in S or not ((t[0], t[1]) in AB and (t[1], t[2]) in BC and (t[0], t[2]) in AC)
               for t in product(range(n), repeat=3))


def brute(n):
    """Exact by exhaustive search; practical for n <= 3."""
    T, best = list(product(range(n), repeat=3)), [()]

    def grow(S, i):
        if len(S) > len(best[0]) and _ok(set(S), n):
            best[0] = tuple(S)
        if i == len(T) or len(S) + len(T) - i <= len(best[0]):
            return
        t = T[i]
        if all(sum(a != b for a, b in zip(t, s)) >= 2 for s in S):
            grow(S + [t], i + 1)
        grow(S, i + 1)
    grow([], 0)
    return len(best[0])


def milp(n, time_limit=100):
    """Exact by integer programming; needs scipy and numpy. Returns (value, proved_optimal)."""
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp as solve
    T = list(product(range(n), repeat=3))
    A, ub = [], []
    edge = {}
    for i, j in ((0, 1), (1, 2), (0, 2)):
        for a, b in product(range(n), repeat=2):
            edge[i, j, a, b] = np.array([float(t[i] == a and t[j] == b) for t in T])
            A.append(edge[i, j, a, b]); ub.append(1)
    for x, (a, b, c) in enumerate(T):
        r = edge[0, 1, a, b] + edge[1, 2, b, c] + edge[0, 2, a, c]
        r[x] -= 1
        A.append(r); ub.append(2)
    s = solve(-np.ones(len(T)), constraints=LinearConstraint(np.array(A), -np.inf, ub),
              integrality=np.ones(len(T)), bounds=Bounds(0, 1), options={"time_limit": time_limit})
    if s.fun is None:
        raise RuntimeError("MILP returned no feasible solution: " + s.message)
    selected = {t for t, v in zip(T, s.x) if v > .5}
    if not _ok(selected, n) or len(selected) != round(-s.fun):
        raise RuntimeError("invalid integer solution")
    return round(-s.fun), s.status == 0
