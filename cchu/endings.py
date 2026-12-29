"""Which ending gives the most scenes a reason to exist, for how much memory?"""
from itertools import combinations, product
from .automata import DFA, contains_subword


def critical(R, film):
    """Scenes whose removal would leave the ending unearned (film itself must earn it)."""
    if not R.accepts(film):
        return None
    return [i for i in range(len(film)) if not R.accepts(film[:i] + film[i + 1:])]


def is_monotone(R):
    """Inserting a scene never un-earns the ending: L(q) is inside L(q.a) for all q, a."""
    k = len(R.alphabet)
    seen, todo = set(), [(q, R.delta[q][i]) for q in range(R.size) for i in range(k)]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        if R.acc[p[0]] and not R.acc[p[1]]:
            return False
        todo += [(R.delta[p[0]][i], R.delta[p[1]][i]) for i in range(k)]
    return True


def all_dfas(alphabet, k):
    """Every complete DFA with states 0..k-1 (start 0), restricted to reachable part."""
    n = len(alphabet)
    for d in product(range(k), repeat=k * n):
        for acc in product((0, 1), repeat=k):
            yield DFA(alphabet, 0, lambda q, a, d=d: d[q * n + alphabet.index(a)], lambda q, acc=acc: acc[q])


def joint_memory(G, R):
    """Meanings of the film-so-far when both G and the new ending matter."""
    if G.alphabet != R.alphabet or "#" in G.alphabet:
        raise ValueError("use the same ordered alphabet and reserve # for the ending")
    idx = {a: i for i, a in enumerate(G.alphabet)}
    ends = "#"
    P = DFA(G.alphabet + (ends,), (0, 0, 0),
            lambda s, a: ("dead",) if s == ("dead",) or s[2] else ((s[0], s[1], 1) if a == ends else (G.delta[s[0]][idx[a]], R.delta[s[1]][idx[a]], 0)),
            lambda s: s != ("dead",) and (R.acc[s[1]] if s[2] else G.acc[s[0]])).minimal()
    seen, todo = {0}, [0]
    for q in todo:
        for a in G.alphabet:
            t = P.delta[q][P.alphabet.index(a)]
            if t not in seen:
                seen.add(t)
                todo.append(t)
    return len(seen)


def subword_endings(G, film):
    """All endings 'this pattern has occurred', for patterns drawn from the film."""
    out, base = {}, G.minimal().size
    for d in range(1, len(film) + 1):
        for pos in combinations(range(len(film)), d):
            v = "".join(film[i] for i in pos)
            if v in out:
                continue
            R = contains_subword(v, G.alphabet)
            crit = critical(R, film)
            idle = [i for i in range(len(film)) if G.accepts(film[:i] + film[i + 1:])]
            out[v] = dict(states=R.size, critical=len(crit), redeemed=[i for i in crit if i in idle],
                          new_meanings=joint_memory(G.minimal(), R) - base)
    return out
