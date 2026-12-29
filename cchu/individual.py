"""One finished work, not the whole universe of possible works."""


def self_table(G, film):
    """Entry (i, j): verdict on 'opening up to cut i' followed by 'closing from cut j'.
    i < j cuts the passage between them, i > j repeats it, i = j is the film itself."""
    n = len(film)
    return [[int(G.accepts(film[:i] + film[j:])) for j in range(n + 1)] for i in range(n + 1)]


def cuttable(G, film):
    """Passages (i, j) that can be removed with the film still accepted."""
    T = self_table(G, film)
    return [(i, j) for i in range(len(T)) for j in range(i + 1, len(T)) if T[i][j]]


def is_tight(G, film):
    """The film is accepted and no passage can be cut."""
    return G.accepts(film) and not cuttable(G, film)


def opening_meanings(G):
    """Memory needed for openings: states of the minimal automaton."""
    return G.minimal().size
