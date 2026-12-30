# Governing Generative Work

**Delegation, Revision and Compositional Chu Spaces** · Mirco A. Mannucci · v1.1.1

[Read the paper](paper/Governing-Generative-Work.pdf) · [LaTeX](paper/Governing-Generative-Work.tex) · [Run the opening example](examples/weekend.py) · [Test results](results/tests.txt)

Can a director let two agents work independently and still leave both endings open?

The editor wants to cut the child's hands from the shot. The composer wants to obscure the piano phrase. Either change works alone. Together they remove the cue that makes the recognition scene possible.

Run `python examples/weekend.py` with no dependencies. It enumerates the maximal permissions for the table in Figure 1 and identifies the exact combination that defeats renewal.

| Promise | Editor | Composer |
|---|---|---|
| Keep the walk past the house | Free | Free |
| Keep both endings, first option | Show the hands | Free |
| Keep both endings, second option | Free | Keep the phrase audible |

[Check the output](results/weekend.txt) · [Eleven further examples](examples/run_all.py) · [Original paper](paper/Compositional-Chu.pdf)

## When an ending changes the past

![Compositional Chu — four ways to combine two piano passages, one unreachable outcome](assets/piano.svg)

**Can a new ending change what an earlier scene means while preserving every judgment about the old films?**

Imagine a film assembled by a picture editor, a composer and a writing agent. The original brief asks for a piano cue. One occurrence and two are interchangeable in every old context. A new ending asks the audience to recognize a return. For films with that ending the piano must sound at least twice. The distinction now matters, even though the old films keep their verdicts.

The code follows four questions from the paper.

| Question | Paper | Start here |
|---|---|---|
| Can the fragments be joined at their interfaces? | §3 · Consistency | [Composition and contexts](paper/Governing-Generative-Work.pdf) |
| Can the assembled prefix still reach an acceptable ending? | §4 · Coherence | [Automata](cchu/automata.py) |
| Can apparently linked choices be separated into independent aspects? | §5 · Unity | [Judgment tables](cchu/table.py) |
| Which distinctions and commitments survive a change of brief? | §§6–7 · Extensibility | [Development](cchu/development.py) and [identity](cchu/identity.py) |

## Read the diagram

Take two passages that each contain piano. After the new ending is admitted, each passage can mean *once* or *twice or more*. All four combinations land on *twice or more*. Three distinctions disappear in composition (**absorption**). The old whole also admits a refinement to *once*, unreachable through this particular split (**emergence**). These counts depend on the inherited factors.

Run this from the repository root with Python, using only the standard library.

```python
from cchu.automata import DFA, contains_subword
from cchu.development import Development

old = contains_subword("p", "px")  # p = piano, x = another scene
def step(state, scene):
    count, special = state
    return min(2, count + (scene == "p")), special or scene == "C"

new = DFA("pxC", (0, False), step,
          lambda s: s[0] >= (2 if s[1] else 1))
change = Development(old, new)
assert change.conservative() and change.keeps_distinctions()
assert change.defects()["p", "p"] == (1, 3, 4, 2)
# emergence, absorption, pairs of parts, refined meanings of the whole
```

## Reproduce the paper

Use Python 3.12 in a fresh environment. NumPy and SciPy support the mixed-integer solver for the three-agent loop.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -v
python examples/run_all.py
```

Compare with the [test log](results/tests.txt) and [example transcript](results/examples.txt). Example 6 searches for [endings](cchu/endings.py), example 10 examines [individual works](cchu/individual.py), and example 11 solves the [loop problem](cchu/loops.py). The example transcript was recorded with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, and the v1.1.1 test log with Python 3.13.18, NumPy 2.5.3 and SciPy 1.18.1.

To rebuild the paper with a full TeX Live distribution including TikZ, run the following twice from the paper directory.

```sh
pdflatex -halt-on-error Governing-Generative-Work.tex
```

## Limits

The examples use explicit Boolean judgments and single-character scenes. They cannot infer artistic intent from media. The exhaustive searches are for small instances.
