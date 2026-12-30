import unittest
from itertools import product
from cchu.automata import DFA, contains_subword
from cchu.development import Development
from cchu.identity import erode as erosion, founding, transport
from cchu.individual import self_table, is_tight as tight
from cchu.table import concepts, core, boolean_rank


def increase(k):
    old = contains_subword("p"*k,"px")
    new = DFA("pxC",(0,0),lambda s,a:(min(k+1,s[0]+(a=="p")),int(s[1] or a=="C")),
              lambda s:s[0]>=k+s[1])
    return Development(old,new)


class DevelopmentChecks(unittest.TestCase):
    def test_erosion_exhaustive(self):
        tables = [[list(x[:2]),list(x[2:])] for x in product((0,1),repeat=4)]
        for M,T in product(tables,repeat=2):
            B,C = erosion(M,T)
            self.assertEqual([r[:2] for r in C[:2]],T)
            self.assertTrue(all(i>=2 for i in core(B)[0]))
            transport(M,B,product(range(2),repeat=2))
            transport(B,C,founding(B))

    def test_founding(self):
        M = [[int(i==j) for j in range(3)] for i in range(3)]
        B,C = erosion(M,[[1-x for x in r] for r in M])
        self.assertEqual((len(concepts(M)),len(concepts(C))),(5,16))
        for cum in (False,True):
            P = transport(M,B,founding(M),cumulative=cum)
            with self.assertRaises(ValueError):
                transport(B,C,P)

    def test_warrior(self):
        G = DFA("ftw",0,lambda q,a: q if q else {"t":1,"w":2,"f":0}[a],lambda q:q==1)
        self.assertNotIn(G.run("fw"),G.live())
        self.assertTrue(G.accepts("tfw"))

    def test_defects(self):
        self.assertEqual(increase(1).defects()[("p","p")],(1,3,4,2))

    def test_once_and_again_table(self):
        """The table printed in Example 7.3."""
        G = DFA("pxC",(0,0),lambda s,a:(min(2,s[0]+(a=="p")),int(s[1] or a=="C")),
                lambda s:s[0]>=1+s[1])
        rows = {w:[int(G.accepts(w+end)) for end in ("","p","C","pC")] for w in ("","p","pp")}
        self.assertEqual(rows,{"":[0,1,0,0],"p":[1,1,0,1],"pp":[1,1,1,1]})

    def test_generators(self):
        for k in range(1,6):
            D = increase(k)
            self.assertEqual(bool(list(D.generator_witnesses())),bool(D.failures()[0]))
        D = increase(3)
        self.assertTrue(list(D.generator_witnesses()))
        self.assertFalse(any(a=="p" and b=="p" for a,b,_ in D.failures()[0]))

    def test_tight(self):
        w = "psp"
        G = contains_subword(w,"ps")
        self.assertTrue(tight(G,w))
        self.assertEqual(boolean_rank(self_table(G,w)),4)
        self.assertFalse(tight(DFA("ps",0,lambda q,a:1-q,bool),w))

    def test_same_self_table(self):
        for n in range(1,6):
            G = DFA("ps",0,lambda q,a,n=n:min(n,q+1),lambda q,n=n:q==n)
            for w in product("ps",repeat=n):
                self.assertTrue(tight(G,w))
                self.assertEqual(self_table(G,w),[[int(i>=j) for j in range(n+1)] for i in range(n+1)])
