"""Regular intentions: works are words, scenes are letters."""


class DFA:
    def __init__(self, alphabet, start, step, accept):
        """step(state, letter) and accept(state) are functions; states are explored."""
        self.alphabet = tuple(alphabet)
        index, order = {start: 0}, [start]
        delta = []
        for q in order:
            row = []
            for a in self.alphabet:
                t = step(q, a)
                if t not in index:
                    index[t] = len(order)
                    order.append(t)
                row.append(index[t])
            delta.append(row)
        self.delta, self.acc = delta, [bool(accept(q)) for q in order]

    @property
    def size(self):
        return len(self.delta)

    def run(self, word, q=0):
        for a in word:
            if a not in self.alphabet:
                raise ValueError(f"unknown letter {a!r} for alphabet {self.alphabet!r}")
            q = self.delta[q][self.alphabet.index(a)]
        return q

    def accepts(self, word):
        return self.acc[self.run(word)]

    def minimal(self):
        cls = [int(x) for x in self.acc]
        while True:
            sig = [(cls[q], *(cls[t] for t in self.delta[q])) for q in range(self.size)]
            names = {s: i for i, s in enumerate(sorted(set(sig)))}
            new = [names[s] for s in sig]
            if len(set(new)) == len(set(cls)):
                break
            cls = new
        rep = {}
        for q, c in enumerate(cls):
            rep.setdefault(c, q)
        idx = {a: i for i, a in enumerate(self.alphabet)}
        return DFA(self.alphabet, cls[0], lambda c, a: cls[self.delta[rep[c]][idx[a]]], lambda c: self.acc[rep[c]])

    def live(self):
        """States from which some completion is accepted."""
        good = {q for q in range(self.size) if self.acc[q]}
        while True:
            more = {q for q in range(self.size) if q not in good and any(t in good for t in self.delta[q])}
            if not more:
                return good
            good |= more

    def action(self, letters):
        """Transformations of the state set induced by words over `letters`, with shortest words."""
        gens = {a: tuple(r[self.alphabet.index(a)] for r in self.delta) for a in letters}
        ident = tuple(range(self.size))
        out, order = {ident: ""}, [ident]
        for t in order:
            for a, g in gens.items():
                u = tuple(g[x] for x in t)
                if u not in out:
                    out[u] = out[t] + a
                    order.append(u)
        return out


def compose(first, then):
    return tuple(then[x] for x in first)


def contains_subword(word, alphabet):
    """Monotone intention: `word` occurs in order, with anything in between."""
    n = len(word)
    return DFA(alphabet, 0, lambda q, a: q + 1 if q < n and a == word[q] else q, lambda q: q == n)
