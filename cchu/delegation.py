"""Finite independent delegation under a fixed ordering of two agents' choices.

Each named context maps to a Boolean matrix. Coordinates are zero-based.
Renewal checks a previously safe grant against *additional* contexts only.
"""
from collections.abc import Mapping
from itertools import product
from operator import index

from .table import boxes


def _validate(contexts):
    if not isinstance(contexts, Mapping) or not contexts:
        raise ValueError("provide at least one named context")
    tables = {}
    shape = None
    for name, matrix in contexts.items():
        try:
            rows = tuple(tuple(row) for row in matrix)
        except TypeError as exc:
            raise ValueError(f"{name!r}: expected a matrix") from exc
        if not rows or not rows[0]:
            raise ValueError(f"{name!r}: both agents need at least one choice")
        dims = len(rows), len(rows[0])
        if shape is not None and dims != shape:
            raise ValueError(f"{name!r}: expected shape {shape}, got {dims}")
        shape = dims
        for i, row in enumerate(rows):
            if len(row) != dims[1]:
                raise ValueError(f"{name!r}: uneven row {i}")
            for j, value in enumerate(row):
                if value not in (0, 1):
                    raise ValueError(f"{name!r}: expected 0 or 1 at ({i}, {j})")
        tables[name] = rows
    return tables, shape


def maximal(contexts):
    """All inclusion-maximal nonempty safe grants, sorted deterministically.

    Use maximal({"only": matrix}) for a single table. Returns a list of
    (row_indices, column_indices) pairs. The result can be exponential.
    """
    tables, (m, n) = _validate(contexts)
    safe = [[all(t[i][j] for t in tables.values()) for j in range(n)]
            for i in range(m)]
    return sorted((tuple(sorted(a)), tuple(sorted(b))) for a, b in boxes(safe))


def _choices(values, size):
    try:
        raw = tuple(values)
        chosen = sorted(set(index(x) for x in raw))
    except TypeError as exc:
        raise ValueError("choices must be integer indices") from exc
    if (not chosen or chosen[0] < 0 or chosen[-1] >= size
            or any(isinstance(v, bool) for v in raw)):
        raise ValueError(f"choose at least one index in range({size})")
    return chosen


def _failures(grant, contexts):
    tables, (m, n) = _validate(contexts)
    a, b = grant
    for i, j in product(_choices(a, m), _choices(b, n)):
        for name, table in tables.items():
            if not table[i][j]:
                yield i, j, name


def conflicts(grant, contexts):
    """All forbidden (row, column, context) witnesses for a proposed grant."""
    return list(_failures(grant, contexts))


def survives(grant, contexts):
    """Check a grant directly. Stops on the first failure without enumerating grants."""
    return next(_failures(grant, contexts), None) is None
