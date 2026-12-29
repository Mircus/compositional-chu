"""Does identity survive a sequence of developments?  Tables with forward maps on rows and columns.

A development keeps the old rows and columns as the leading ones, so maps are inclusions."""
from .table import _irreducible, cols


def core_members(M):
    """All rows and all columns whose verdicts are not conjunctions of others (equal rows included)."""
    def members(lines):
        keep = {lines[i] for i in _irreducible(lines)}
        return {i for i, l in enumerate(lines) if l in keep}
    return members([tuple(r) for r in M]), members(cols(M))


def core_judgments(M):
    H, N = core_members(M)
    return {(i, j) for i in H for j in N}


def keeps(M, N, judgments):
    """Do these judgments of M have the same verdict in N?"""
    return all(M[i][j] == N[i][j] for i, j in judgments)


def conservative(M, N):
    return keeps(M, N, {(i, j) for i in range(len(M)) for j in range(len(M[0]))})


def core_preserving(M, N):
    return keeps(M, N, core_judgments(M))


def persistent(M, N):
    """Core-preserving, and core rows and columns stay core."""
    (H, K), (H2, K2) = core_members(M), core_members(N)
    return core_preserving(M, N) and H <= H2 and K <= K2


def erode(M, target):
    """Two core-preserving steps M -> B -> C such that C restricted to the old parts is `target`."""
    if not M or not M[0] or len(M) != len(target):
        raise ValueError("provide two nonempty rectangular tables of the same shape")
    n = len(M[0])
    if any(len(row) != n or any(x not in (0, 1) for x in row)
           for T in (M, target) for row in T):
        raise ValueError("expected Boolean tables of the same shape")
    m = n
    old = [list(r) + [0, 0] for r in M]
    new = []
    for r in old:
        for j, x in enumerate(r):
            if not x:
                new.append(r[:j] + [1] + r[j + 1:])
    B = old + new
    C = [list(t) + [0, 0] for t in target] + [list(r) for r in new]
    return B, C


founding = core_judgments


def transport(M, N, protected, rows=None, cols=None, cumulative=False):
    """Push protected coordinates forward, rejecting a changed verdict."""
    rows = list(range(len(M))) if rows is None else rows
    cols = list(range(len(M[0]))) if cols is None else cols
    for mapping, size, limit in ((rows, len(M), len(N)), (cols, len(M[0]), len(N[0]))):
        if len(mapping) != size or any(not 0 <= x < limit for x in mapping):
            raise ValueError("invalid coordinate map")
    out = set()
    for i, j in protected:
        if not (0 <= i < len(M) and 0 <= j < len(M[0])):
            raise ValueError("invalid protected coordinate")
        if M[i][j] != N[rows[i]][cols[j]]:
            raise ValueError(f"changed protected verdict at {(i, j)}")
        out.add((rows[i], cols[j]))
    return frozenset(out) | (founding(N) if cumulative else frozenset())
