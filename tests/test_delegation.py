from itertools import combinations, product
from unittest import TestCase
from cchu.delegation import maximal, survives, conflicts


def subsets(n):
    return [s for k in range(1, n+1) for s in combinations(range(n), k)]


def brute(tables, m, n):
    allowed = [(a, b) for a, b in product(subsets(m), subsets(n))
               if all(t[i][j] for t in tables for i, j in product(a, b))]
    return sorted((a, b) for a, b in allowed if not any(
        (x, y) != (a, b) and set(a) <= set(x) and set(b) <= set(y)
        for x, y in allowed))


class Delegation(TestCase):
    def test_every_three_by_three(self):
        for bits in product((0, 1), repeat=9):
            t = [bits[i:i+3] for i in range(0, 9, 3)]
            self.assertEqual(maximal({"one": t}), brute([t], 3, 3))

    def test_all_pairs_of_two_by_two(self):
        tables = [(b[:2], b[2:]) for b in product((0, 1), repeat=4)]
        for old, new in product(tables, repeat=2):
            actual = maximal({"old": old, "new": new})
            self.assertEqual(actual, brute([old, new], 2, 2))
            for grant in maximal({"old": old}):
                expected = [(i, j, "new") for i, j in product(*grant) if not new[i][j]]
                self.assertEqual(conflicts(grant, {"new": new}), expected)
                self.assertEqual(survives(grant, {"new": new}), not expected)
                if not expected:
                    self.assertIn(grant, actual)

    def test_rectangular_and_multiple_failures(self):
        t = {"A": [[1,0,1],[0,1,0]], "B": [[1,0,0],[0,1,1]]}
        self.assertEqual(maximal(t), [((0,), (0,)), ((1,), (1,))])
        self.assertEqual(conflicts(((0,), (1,2)), t),
                         [(0,1,"A"), (0,1,"B"), (0,2,"B")])

    def test_bad_tables(self):
        for t in ({}, {"a":[]}, {"a":[[]]}, {"a":[[0],[1,0]]},
                  {"a":[[1]],"b":[[1,0]]}, {"a":[[2]]}, {"a":[["0"]]}):
            with self.assertRaises(ValueError):
                maximal(t)

    def test_bad_choices(self):
        for bad in ([], [-1], [1], [False], ["a"]):
            with self.assertRaises(ValueError):
                survives((bad,[0]), {"a":[[1]]})

    def test_unknown_letter(self):
        from cchu.automata import contains_subword
        with self.assertRaisesRegex(ValueError, "unknown letter"):
            contains_subword("p", "px").run("pC")
