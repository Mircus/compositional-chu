"""Developments of regular intentions: retroactive meaning, emergence, absorption."""
from .automata import compose


class Development:
    """old: DFA over S.  new: DFA over S' containing S.  Both are minimised here."""

    def __init__(self, old, new):
        self.old, self.new = old.minimal(), new.minimal()
        letters = self.old.alphabet
        gens = {a: (tuple(r[self.old.alphabet.index(a)] for r in self.old.delta),
                    tuple(r[self.new.alphabet.index(a)] for r in self.new.delta)) for a in letters}
        ident = (tuple(range(self.old.size)), tuple(range(self.new.size)))
        self.word, order = {ident: ""}, [ident]
        for p in order:
            for a, (g, h) in gens.items():
                q = (compose(p[0], g), compose(p[1], h))
                if q not in self.word:
                    self.word[q] = self.word[p] + a
                    order.append(q)
        self.identity = ident

    def conservative(self):
        """Every old finished work keeps its verdict."""
        return all(self.old.acc[m[0]] == self.new.acc[n[0]] for m, n in self.word)

    def keeps_distinctions(self):
        """Law 2: the new meaning determines the old one."""
        seen = {}
        return all(seen.setdefault(n, m) == m for m, n in self.word)

    def fibres(self):
        """old meaning -> list of new meanings it splits into (shortest words)."""
        out = {}
        for (m, n), w in self.word.items():
            out.setdefault(m, []).append(n)
        return out

    def name(self, m, n=None):
        ws = [w for (a, b), w in self.word.items() if a == m and (n is None or b == n)]
        return min(ws, key=len) or "(empty)"

    def failures(self):
        """(emergent, absorbed): where the comparison map is not onto / not one-to-one."""
        if not self.keeps_distinctions():
            raise ValueError("new meanings must determine old meanings")
        S, idm = self.fibres(), self.identity[0]
        emergent, absorbed = [], []
        for m in S:
            for n in S:
                target = S[compose(m, n)]
                pairs = [(a, b) for a in S[m] for b in S[n]]
                hit = {compose(a, b) for a, b in pairs}
                emergent += [(self.name(m), self.name(n), self.name(compose(m, n), t)) for t in target if t not in hit]
                parent = {p: p for p in pairs}

                def find(p):
                    while parent[p] != p:
                        p = parent[p]
                    return p
                for a in S[m]:                      # tensor over the fibre of the identity
                    for e in S[idm]:
                        for b in S[n]:
                            parent[find((compose(a, e), b))] = find((a, compose(e, b)))
                roots = {}
                for p in pairs:
                    roots.setdefault(compose(*p), set()).add(find(p))
                absorbed += [(self.name(m), self.name(n), self.name(compose(m, n), t), len(r)) for t, r in roots.items() if len(r) > 1]
        return emergent, absorbed

    def generator_witnesses(self):
        """Proposition 7.5. Return examples of failures, testing only right generators."""
        if not self.keeps_distinctions():
            raise ValueError("new meanings must determine old meanings")
        S = self.fibres()
        gens = {tuple(row[j] for row in self.old.delta)
                for j in range(len(self.old.alphabet))}
        for m in S:
            for a in sorted(gens):
                target = compose(m, a)
                hit = {compose(x, y) for x in S[m] for y in S[a]}
                for z in S[target]:
                    if z not in hit:
                        yield self.name(m), self.name(a), self.name(target, z)

    def defects(self):
        """{(m, n): (E, A, pairs, target)} : emergent meanings, lost distinctions, and the two sizes."""
        S, (emergent, absorbed) = self.fibres(), self.failures()
        out = {}
        for m in S:
            for n in S:
                key = (self.name(m), self.name(n))
                E = sum(1 for e in emergent if e[:2] == key)
                A = sum(a[3] - 1 for a in absorbed if a[:2] == key)
                target = len(S[compose(m, n)])
                out[key] = (E, A, target - E + A, target)
        return out

    def emergence_free(self, second=None):
        """Are the comparison maps onto?  `second` limits the right factor to given old meanings."""
        S = self.fibres()
        return all({compose(a, b) for a in S[m] for b in S[n]} == set(S[compose(m, n)])
                   for m in S for n in (S if second is None else second))

    def letters(self):
        """Old meanings of single scenes."""
        i = self.old.alphabet.index
        return {tuple(r[i(a)] for r in self.old.delta) for a in self.old.alphabet}
