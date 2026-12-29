import unittest
from examples.weekend import OPTIONS, conflicts, maximal


class Weekend(unittest.TestCase):
    def test_walk(self):
        self.assertEqual(maximal("W"), [(OPTIONS, OPTIONS)])

    def test_both(self):
        self.assertCountEqual(maximal("WR"), [((1,), OPTIONS), (OPTIONS, (1,))])

    def test_renewal(self):
        self.assertEqual(conflicts(OPTIONS, OPTIONS, "WR"), [(0, 0, "R")])
