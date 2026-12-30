import os, random, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cchu.automata import DFA, contains_subword
from cchu.development import Development
from cchu.endings import all_dfas, critical, is_monotone, joint_memory, subword_endings
from cchu.loops import brute
from cchu.identity import *
from cchu.individual import *
from cchu.table import *


def rand(rng, n, m, p=.5):
    return [[int(rng.random() < p) for _ in range(m)] for _ in range(n)]


class Tables(unittest.TestCase):
    def setUp(self): self.rng = random.Random(7)

    def test_empty(self):
        self.assertEqual((boxes([]), boolean_rank([])), ([], 0))

    def test_rectangle_criterion(self):
        for _ in range(500):
            M = rand(self.rng, 3, 4)
            A = {i for i, r in enumerate(M) if any(r)}
            B = {j for r in M for j, x in enumerate(r) if x}
            self.assertEqual(not is_coupled(M), all(M[i][j] for i in A for j in B))

    def test_memory_bounds(self):
        for _ in range(300):
            M = rand(self.rng, 5, 4)
            r = boolean_rank(M)
            self.assertLessEqual(r, meanings(M))
            self.assertLessEqual(meanings(M), 2 ** r - 1)

    def test_meanings_multiply(self):
        for _ in range(300):
            A, B = rand(self.rng, 3, 3), rand(self.rng, 3, 3)
            self.assertEqual(meanings(kron(A, B)), meanings(A) * meanings(B))

    def test_core(self):
        for _ in range(1500):
            n, m = self.rng.randint(2, 6), self.rng.randint(2, 6)
            M = rand(self.rng, n, m, .55)
            J, K = core(M)
            size = len(concepts(submatrix(M, J, K))) if J and K else 1
            self.assertEqual(size, len(concepts(M)))
            if J and K:
                N = [[M[i][j] if i in J and j in K else self.rng.randint(0, 1) for j in range(m)] for i in range(n)]
                N = [r + [self.rng.randint(0, 1)] * 2 for r in N] + rand(self.rng, 2, m + 2)
                self.assertTrue(core_embeds(M, N, J, K))

    def test_aspects(self):
        I2, I3 = [[1, 0], [0, 1]], [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        self.assertFalse(is_unified(kron(I3, I2)))
        self.assertTrue(is_unified(I3))
        self.assertTrue(is_unified([[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1], [1, 0, 0, 1]]))


class Words(unittest.TestCase):
    def test_congruence_against_brute_force(self):
        from itertools import product
        old = contains_subword("p", "px")
        new = DFA("pxC", (0, 0), lambda s, a: (min(2, s[0] + (a == "p")), int(s[1] or a == "C")), lambda s: s[0] >= (2 if s[1] else 1))
        D = Development(old, new)
        words = lambda A, n: ["".join(w) for l in range(n + 1) for w in product(A, repeat=l)]
        ctx = words("pxC", 3)
        rows = {tuple(new.accepts(a + f + b) for a in ctx for b in ctx) for f in words("px", 4)}
        self.assertEqual(len(rows), sum(map(len, D.fibres().values())))

    def test_conservative_keeps_distinctions(self):
        rng, n = random.Random(3), 0
        for _ in range(300):
            k = rng.randint(1, 4)
            d = {(q, a): rng.randrange(k) for q in range(k) for a in "ab"}
            acc, ear = [rng.random() < .5 for _ in range(k)], [rng.random() < .5 for _ in range(k)]
            old = DFA("ab", 0, lambda q, a: d[q, a], lambda q: acc[q])
            new = DFA("abC", (0, 0), lambda s, a: (s[0], 1) if a == "C" else (d[s[0], a], s[1]), lambda s: ear[s[0]] if s[1] else acc[s[0]])
            D = Development(old, new)
            self.assertTrue(D.conservative() and D.keeps_distinctions())
            n += D.failures()[0] != []
        self.assertGreater(n, 0)


def random_stage(rng, acc_sets, d, k):
    """DFA over ab plus one ending letter per extra accept set; acc_sets[0] judges films without an ending."""
    ends = "CD"[:len(acc_sets) - 1]
    return DFA("ab" + ends, (0, 0), lambda s, a: (s[0], 1 + ends.index(a)) if a in ends else (d[s[0], a], s[1]), lambda s: acc_sets[s[1]][s[0]])


class Emergence(unittest.TestCase):
    def setUp(self):
        self.rng, self.cases = random.Random(11), []
        for _ in range(400):
            k = self.rng.randint(2, 4)
            d = {(q, a): self.rng.randrange(k) for q in range(k) for a in "ab"}
            acc = [[self.rng.random() < .5 for _ in range(k)] for _ in range(3)]
            G0, G1, G2 = (random_stage(self.rng, acc[:i], d, k) for i in (1, 2, 3))
            self.cases.append((Development(G0, G1), Development(G0, G2)))

    def test_generator_criterion(self):
        seen = set()
        for D, _ in self.cases:
            self.assertEqual(D.emergence_free(D.letters()), D.emergence_free())
            seen.add(D.emergence_free())
        self.assertEqual(seen, {True, False})

    def test_emergence_is_permanent(self):
        n = 0
        for first, both in self.cases:
            if not first.emergence_free():
                n += 1
                self.assertFalse(both.emergence_free())
        self.assertGreater(n, 5)

    def test_balance(self):
        for D, _ in self.cases[:150]:
            S, idm = D.fibres(), D.identity[0]
            if len(S[idm]) == 1:
                by = {D.name(m): len(S[m]) for m in S}
                for (m, n), (E, A, pairs, target) in D.defects().items():
                    self.assertEqual(pairs, by[m] * by[n])


class Identity(unittest.TestCase):
    def test_erosion(self):
        rng = random.Random(13)
        for _ in range(400):
            n, m = rng.randint(1, 5), rng.randint(1, 5)
            M, T = rand(rng, n, m), rand(rng, n, m)
            B, C = erode(M, T)
            self.assertTrue(conservative(M, B) and core_preserving(B, C))
            self.assertEqual([r[:m] for r in C[:n]], T)

    def test_persistent_composes(self):
        rng, n = random.Random(17), 0
        while n < 200:
            M = rand(rng, 3, 3)
            grow = lambda X: [r + [rng.randint(0, 1)] for r in [[x if (i, j) in core_judgments(X) or rng.random() < .7 else 1 - x for j, x in enumerate(r)] for i, r in enumerate(X)]] + rand(rng, 1, len(X[0]) + 1)
            N = grow(M); P = grow(N)
            if persistent(M, N) and persistent(N, P):
                n += 1
                self.assertTrue(persistent(M, P))


class Individual(unittest.TestCase):
    def test_tight_needs_memory(self):
        from itertools import product
        n = 0
        for k in (2, 3):
            for R in all_dfas("ps", k):
                size = R.minimal().size
                for l in range(1, 5):
                    for w in product("ps", repeat=l):
                        if is_tight(R, "".join(w)):
                            n += 1
                            self.assertGreaterEqual(size, l + 1)
        self.assertGreater(n, 50)


class Endings(unittest.TestCase):
    def test_one_memory_value_per_redeemed_scene(self):
        rng = random.Random(5)
        films = ["npnsnpn"] + ["".join(rng.choice("nps") for _ in range(6)) for _ in range(3)]
        tried = 0
        for k in (2, 3):
            for R in all_dfas("nps", k):
                if is_monotone(R):
                    tried += 1
                    for f in films:
                        c = critical(R, f)
                        if c is not None:
                            self.assertLessEqual(len(c) + 1, R.minimal().size)
        self.assertGreater(tried, 1000)

    def test_reprise(self):
        for k in range(1, 5):
            film = "n" + "pn" * (k + 1)
            G, R = contains_subword("p" * k, "np").minimal(), contains_subword("p" * (k + 1), "np")
            self.assertTrue(is_monotone(R))
            self.assertTrue(all(G.accepts(film[:i] + film[i + 1:]) for i in range(len(film))))
            self.assertEqual(len(critical(R, film)), k + 1)
            self.assertEqual(joint_memory(G, R) - G.size, 1)

    def test_bound_attained(self):
        G = contains_subword("s", "nps")
        for v, e in subword_endings(G, "npnsnpn").items():
            self.assertLessEqual(e["critical"] + 1, e["states"])
        self.assertEqual(subword_endings(G, "npnsnpn")["pp"]["critical"], 2)


class Loops(unittest.TestCase):
    def test_small(self):
        self.assertEqual(brute(2), 2)

    def test_against_integer_program(self):
        try:
            from cchu.loops import milp
            self.assertEqual(milp(2), (2, True))
        except ImportError:
            self.skipTest('scipy not installed')


if __name__ == "__main__":
    unittest.main()
