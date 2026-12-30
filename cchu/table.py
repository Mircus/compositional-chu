"""One cut of a work: a finite Boolean table  fragments x contexts."""
from itertools import combinations, permutations, product


def cols(M):
    return [tuple(r[j] for r in M) for j in range(len(M[0]))] if M else []


def transpose(M):
    return [list(c) for c in cols(M)]


def clarified(M):
    """Drop dead rows/columns and merge equal ones: the table of live meanings."""
    rows = sorted({tuple(r) for r in M if any(r)})
    if not rows:
        return []
    cs = sorted({c for c in cols(rows) if any(c)})
    return sorted(tuple(c[i] for c in cs) for i in range(len(rows)))


def meanings(M):
    """Number of distinct live rows."""
    return len({tuple(r) for r in M if any(r)})


def is_coupled(M):
    """False exactly when the accepted pairs form a rectangle A x B."""
    return meanings(M) > 1


def concepts(M):
    """Extents of the concept lattice, as frozensets of row indices."""
    n = len(M)
    out = {frozenset(range(n))}
    for c in cols(M):
        s = frozenset(i for i in range(n) if c[i])
        out |= {x & s for x in out}
    return out


def boxes(M):
    """Maximal rectangles (A, B) inside the accepted pairs."""
    if not M:
        return []
    out = []
    for A in concepts(M):
        B = frozenset(j for j in range(len(M[0])) if all(M[i][j] for i in A))
        if A and B:
            out.append((A, B))
    return out


def boolean_rank(M):
    """Least number of values of a shared variable that makes the cut local."""
    need = {(i, j) for i, r in enumerate(M) for j, x in enumerate(r) if x}
    if not need:
        return 0
    sets = [frozenset(product(A, B)) for A, B in boxes(M)]
    for k in range(1, len(sets) + 1):
        for pick in combinations(sets, k):
            if frozenset().union(*pick) == need:
                return k


def _irreducible(rows):
    keep, seen = [], set()
    for i, r in enumerate(rows):
        if r in seen:
            continue
        seen.add(r)
        above = [s for s in set(rows) if s != r and all(a <= b for a, b in zip(r, s))]
        meet = tuple(int(all(s[k] for s in above)) for k in range(len(r)))
        if meet != r:
            keep.append(i)
    return keep


def core(M):
    """Indices (rows, columns) of the judgments that are not conjunctions of others."""
    return _irreducible([tuple(r) for r in M]), _irreducible(cols(M))


def submatrix(M, rows, columns):
    return [[M[i][j] for j in columns] for i in rows]


def kron(M, N):
    return [[a & b for a in r for b in s] for r in M for s in N]


def _iso(M, N):
    """Equal up to permuting rows and columns (small tables only)."""
    if len(M) != len(N) or len(M[0]) != len(N[0]):
        return False
    inv = lambda T: (sorted(map(sum, T)), sorted(map(sum, cols(T))))
    if inv(M) != inv(N):
        return False
    target = sorted(cols(M))
    return any(sorted(cols([N[i] for i in p])) == target for p in permutations(range(len(N))))


def _coupled_tables(r, c):
    for bits in product((0, 1), repeat=r * c):
        T = [bits[i * c:(i + 1) * c] for i in range(r)]
        if list(T) == sorted(set(T)) and all(map(any, T)) and len(set(cols(T))) == c and all(map(any, cols(T))):
            yield [list(x) for x in T]


def aspect_split(M):
    """Two coupled tables whose Kronecker product is the clarified table, or None."""
    C = clarified(M)
    if not C:
        return None
    R, K = len(C), len(C[0])
    for r in range(2, R):
        if R % r or R // r < r:
            continue
        for c in range(1, K + 1):
            if K % c:
                continue
            for A in _coupled_tables(r, c):
                for B in _coupled_tables(R // r, K // c):
                    if _iso(C, kron(A, B)):
                        return A, B
    return None


def is_unified(M):
    """No split between parts and no split between aspects."""
    return is_coupled(M) and aspect_split(M) is None


def core_embeds(old, new, rows, columns):
    """Does the old core's lattice order-embed in `new` (same leading indices)?"""
    E = list(concepts(submatrix(old, rows, columns)))

    def image(A):
        A = [rows[a] for a in A]
        at = [j for j in range(len(new[0])) if all(new[i][j] for i in A)]
        return frozenset(i for i in range(len(new)) if all(new[i][j] for j in at))

    im = [image(A) for A in E]
    return all((E[x] <= E[y]) == (im[x] <= im[y]) for x in range(len(E)) for y in range(len(E)))
