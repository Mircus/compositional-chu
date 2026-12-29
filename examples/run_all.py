"""Run the eleven companion examples from the repository root."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cchu.table import *
from cchu.automata import DFA, contains_subword
from cchu.development import Development
from cchu.endings import *
from cchu.automata import compose
from cchu.identity import *
from cchu.individual import *


def show(t): print("\n== " + t + " ==")


show("1. The warrior: usable but not continuable")
# f frightened scene, t trial, w warrior scene.  A warrior scene must come after a trial.
arc = DFA("ftw", "afraid", lambda q, a: "dead" if q == "dead" or (q == "afraid" and a == "w") else ("tried" if a == "t" or q == "tried" else "afraid"),
          lambda q: q == "tried").minimal()
usable = lambda f: any(arc.run(f,q) in arc.live() for q in range(arc.size))
for film in ("f", "ff", "ft", "ftw", "fw", "fwt"):
    print(f"{film:4} usable={usable(film)} continuable={arc.run(film) in arc.live()} accepted={arc.accepts(film)}")

show("2. Ending and score")
M = [[1, 0], [0, 1]]
print("coupled", is_coupled(M), "| least shared values", boolean_rank(M))

show("3. Sixty seconds")
duration = [[int(a + b == 60) for b in (20, 30, 40)] for a in (20, 30, 40)]
both = kron(duration, M)
print("meanings", meanings(both), "| coupled", is_coupled(both), "| unified", is_unified(both), "| split", aspect_split(both))
ring = [[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1], [1, 0, 0, 1]]
print("ring table: meanings", meanings(ring), "| unified", is_unified(ring), "| least shared values", boolean_rank(ring))

show("4. Core of a judgment table")
T = [[1, 0, 0, 0], [1, 1, 0, 0], [0, 1, 1, 0], [1, 1, 1, 1]]
print("core rows, columns", core(T), "| concepts", len(concepts(T)), "| concepts of core", len(concepts(submatrix(T, *core(T)))))
I = [[int(i == j) for j in range(3)] for i in range(3)]
print("three private endings:", len(concepts(I)), "concepts; every verdict reversed:", len(concepts([[1 - x for x in r] for r in I])))
random.seed(1)
base = ring
for p in (0, .01, .05):
    tot = 0
    for _ in range(200):
        A = [[base[i % 4][j % 4] ^ int(random.random() < p) for j in range(20)] for i in range(20)]
        tot += len(core(A)[0])
    print(f"20x20 table, noise {p:.0%}: mean core rows {tot / 200:.1f}")

show("5. The piano: once and again")
old = contains_subword("p", "px")
new = DFA("pxC", (0, 0), lambda s, a: (min(2, s[0] + (a == "p")), int(s[1] or a == "C")), lambda s: s[0] >= (2 if s[1] else 1))
D = Development(old, new)
print("conservative", D.conservative(), "| distinctions kept", D.keeps_distinctions())
for m, ns in D.fibres().items():
    print("old meaning of", D.name(m), "-> new meanings of", [D.name(m, n) for n in ns])
em, ab = D.failures()
print("emergent (m, n, new whole):", em)
print("absorbed (m, n, new whole, number of part-pairs):", ab)
print("(E, A, part-pairs, new meanings of the whole) at (p, p):", D.defects()["p", "p"])

show("6. Which ending?")
film = "npnsnpn"      # n quiet scene, p piano, s storm
G = contains_subword("s", "nps").minimal()
print("film", film, "| idle scenes", [i for i in range(len(film)) if G.accepts(film[:i] + film[i + 1:])])
E = subword_endings(G, film)
for v in ("p", "pp", "ps", "psp", "nn", film):
    e = E[v]
    print(f"pattern {v:8} memory {e['states']} | critical {e['critical']} | idle scenes redeemed {len(e['redeemed'])} | new meanings {e['new_meanings']}")
best = {}
for v, e in E.items():
    k = e["new_meanings"]
    if len(e["redeemed"]) > best.get(k, (-1,))[0]:
        best[k] = (len(e["redeemed"]), v)
print("best by new meanings", dict(sorted(best.items())))
for k in (2, 3):
    mono = free = tried = 0
    for R in all_dfas("nps", k):
        tried += 1
        c = critical(R, film)
        if c is None:
            continue
        free = max(free, len(c))
        if len(c) > mono and is_monotone(R):
            mono = len(c)
    print(f"all {tried} endings given by {k}-state automata: most critical scenes, unrestricted {free}, monotone {mono}")
parity = DFA("nps", 0, lambda q, a: 1 - q, lambda q: q == len(film) % 2)
print("scene-count parity: memory", parity.size, "critical", len(critical(parity, film)), "monotone", is_monotone(parity), "new meanings", joint_memory(G, parity) - G.size)

show("7. The reprise: raising the stakes on a thread the film already tracks")
for k in (1, 2, 3, 4):
    theme = "n" + "pn" * (k + 1)
    G, R = contains_subword("p" * k, "np").minimal(), contains_subword("p" * (k + 1), "np")
    crit = critical(R, theme)
    idle = [i for i in range(len(theme)) if G.accepts(theme[:i] + theme[i + 1:])]
    print(f"film {theme:12} asks {k}, ending asks {k + 1}: redeemed {len(set(crit) & set(idle))}, new meanings {joint_memory(G, R) - G.size}")

show("8. Counting only pairs of single scenes misses emergence")
three = contains_subword("ppp", "p")
four = DFA("pC", (0, 0), lambda s, a: (min(4, s[0] + (a == "p")), int(s[1] or a == "C")), lambda s: s[0] >= (4 if s[1] else 3))
D = Development(three, four)
i = D.letters()
S = D.fibres()
print("conservative", D.conservative(), "| emergence-free on pairs of single scenes",
      all({compose(a, b) for a in S[m] for b in S[n]} == set(S[compose(m, n)]) for m in i for n in i),
      "| on (any meaning, single scene)", D.emergence_free(i), "| on all pairs", D.emergence_free())
print("emergent:", D.failures()[0])

show("9. Identity eroded in two legitimate steps")
A = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
B = A + [[1, 1, 0], [1, 0, 1]]
C = [[0, 0, 0]] + B[1:]
print("reviewer's example: A->B", core_preserving(A, B), "| B->C", core_preserving(B, C), "| A->C", core_preserving(A, C), "| persistent A->B", persistent(A, B))
flip = [[1 - x for x in r] for r in A]
B, C = erode(A, flip)
print("every verdict reversed: A->B", conservative(A, B), "| B->C", core_preserving(B, C), "| old parts now", [r[:3] for r in C[:3]], "| lattice sizes", len(concepts(A)), len(concepts(B)), len(concepts(C)))

show("10. Two films under one intention")
for name, G, film in [("storm", contains_subword("s", "nps"), "npnsnpn"), ("storm", contains_subword("s", "nps"), "sps"),
                      ("piano, storm, piano", contains_subword("psp", "nps"), "psp"),
                      ("scene-count parity", DFA("nps", 0, lambda q, a: 1 - q, lambda q: q == 1), "psp")]:
    T = self_table(G, film)
    print(name, "|", film, "| tight", is_tight(G, film), "| memory", opening_meanings(G), "| scenes", len(film), "| cuttable passages", len(cuttable(G, film)))
    if len(film) == 3:
        for r in T: print("   ", *r)

show("11. Three agents in a loop")
from cchu.loops import brute, milp
print("exhaustive, n = 2:", brute(2))
try:
    for n in (2, 3, 4, 5):
        value, proved = milp(n)
        print(f"n = {n}: {value} themes (proved optimal: {proved}), cut bound {n * n}")
except ImportError:
    print("install numpy and scipy for n = 3, 4, 5")
