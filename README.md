# Compositional Chu Spaces




**Governing Generative Work** · Mirco A. Mannucci · HoloMathics, LLC · v1.2.1

<p align="center">
  <img src="assets/piano.svg"
       alt="Compositional Chu — Many AI Agents. One Coherent Work."
       width="900">
</p>

[Read the paper](paper/Governing-Generative-Work.pdf) · [Try the example](examples/weekend.py) · [Explore the implementation](cchu/) · [Tests](https://github.com/Mircus/compositional-chu/actions/workflows/tests.yml) · [Citation](CITATION.cff) · [License](LICENSE)

**When can two agents act independently without closing off a future decision?**

On Friday, a director gives the picture editor and the composer freedom to revise the opening scene. On Monday she wants to screen two endings. In one, an old woman recognizes a piano phrase from her childhood. In the other, she walks past the house.

The editor cuts the child's hands from the shot. The composer obscures the phrase. Each change worked against Friday's cut. Together they remove the only clues that could make recognition plausible.

The director could approve either change individually. Could she authorize both collaborators to act without consulting each other? This repository turns that question into a computation.

## Start with the decision

In this model the director supplies a judgment for each possible pair of choices. The walk past the house always works. Recognition needs at least one cue.

| Recognition ending | Phrase obscured | Phrase audible |
|---|:---:|:---:|
| Hands cut | **Fails** | Works |
| Hands shown | Works | Works |

There are exactly two maximal independent assignments that keep both endings available.

| Assignment | Picture editor | Composer |
|---|---|---|
| Preserve the visual cue | Show the hands | Free |
| Preserve the musical cue | Free | Keep the phrase audible |

A third arrangement changes the workflow. The editor decides first and tells the composer whether the hands are visible. One bit of information lets the team use all three acceptable combinations.

## Run it in a minute

From the repository root, with Python 3.10 or newer, run the opening example. It needs only the standard library.

```sh
python examples/weekend.py
```

The last line identifies the failed renewal. The first zero means the hands are cut, the second means the phrase is obscured, and R identifies the promised ending.

```console
Failed renewal (editor, composer, ending): [(0, 0, 'R')]
```

To use the library from another project, install it from this checkout with `python -m pip install .`.

## Model your own delegation

Give each required context a name and a rectangular table of zeros and ones. Rows describe the first agent's choices. Columns describe the second agent's choices. Keep both orders fixed across all contexts. One means the pair is acceptable in that context.

```python
from cchu.delegation import maximal, survives, conflicts

old = {"walk": [[1, 1], [1, 1]]}
added = {"recognition": [[0, 1], [1, 1]]}
grant, = maximal(old)
assert grant == ((0, 1), (0, 1))
assert not survives(grant, added)
assert conflicts(grant, added) == [(0, 0, "recognition")]
assert maximal({**old, **added}) == [((0, 1), (1,)), ((1,), (0, 1))]
```

| Question | Function | Result |
|---|---|---|
| Can we keep the current permissions? | `survives(grant, contexts)` | Stops at the first failure |
| Which choices break the promise? | `conflicts(grant, contexts)` | Every failing row, column and context |
| What freedom can we grant independently? | `maximal(contexts)` | All inclusion-maximal safe assignments |

An assignment contains two nonempty groups of zero-based indices. Every combination of those choices must work under **every** required context. A maximal assignment cannot be enlarged on either side while remaining safe. Several incomparable assignments can coexist. Deciding which one best serves the project requires a preference or cost model.

If the old judgments still hold, check only the added contexts for renewal. If a previously accepted verdict changes, check the full revised brief. When action identities change, align them first. Matching dimensions alone cannot establish that two rows mean the same thing.

## Why Chu spaces?

A fragment occupies a row. A possible completion occupies a column. Their entry records the judgment on the completed work. Reading across tells us which futures a fragment permits. Reading down tells us which earlier choices a promised future requires.

For example, two openings that work equally well with the walk can become distinguishable when recognition is introduced. The old verdicts can all survive even as the earlier material acquires new significance.

The delegation calculation in [Section 5](cchu/delegation.py) takes the intersection of the required tables and finds its maximal all-one rectangles. This is the formal concept analysis construction used in Proposition 5.5. The additional structure in the paper explains how evaluations behave under composition and changes of brief.

## What happens after several revisions?

A project may protect all the judgments it currently considers indispensable and still lose its founding commitments. Theorem 6.8 constructs two revisions that demonstrate this failure. The example below reverses all four original verdicts. Protecting a named decision catches the change.

```python
from cchu.identity import core_preserving, erode, transport

start = [[1, 0], [0, 1]]
target = [[0, 1], [1, 0]]
middle, end = erode(start, target)
assert core_preserving(start, middle)
assert core_preserving(middle, end)
assert [row[:2] for row in end[:2]] == target

protected = transport(start, middle, {(0, 0)})
try:
    transport(middle, end, protected)
except ValueError as error:
    assert "changed protected verdict" in str(error)
else:
    raise AssertionError("The protected approval should have blocked revision two")
```

A project owner chooses which judgments are binding. The code checks whether those decisions persist under the supplied coordinate maps.

## When the division of work gets in the way

![Four pairs of piano passages reach twice or more. Once remains out of reach.](assets/piano.svg)

In Example 7.3 the new ending distinguishes one occurrence of a piano cue from two or more. Suppose two departments each have to retain at least one occurrence. All four refined pairs land on *twice or more*. The whole can have the meaning *once*, but this inherited division of work cannot produce it.

Section 7 calls the missing outcome **emergence** and the collapse of four combinations into one outcome **absorption**. The example gives one missing outcome and three excess combinations. The counts depend on the chosen split.

## Explore the research

| Paper | Question | Implementation |
|---|---|---|
| §§2–4 | Does a fragment still admit an acceptable completion? | [Automata](cchu/automata.py) |
| §5 | Which choices can be delegated or renewed? | [Delegation](cchu/delegation.py) · [Tables](cchu/table.py) |
| §6 | Can repeated revisions erase protected judgments? | [Identity](cchu/identity.py) |
| §7 | Which new meanings are unreachable through the old parts? | [Development](cchu/development.py) |
| §§8–9 | What coordination or additional memory does a brief require? | [Loops](cchu/loops.py) · [Endings](cchu/endings.py) |
| §10 | What can deletion and repetition reveal about a single work? | [Individual works](cchu/individual.py) |

- [Governing Generative Work](paper/Governing-Generative-Work.pdf) develops the governance question and the delegation result.
- [Compositional Chu Spaces](paper/Compositional-Chu.pdf) is the original working paper with the Example 7.3 correction from v1.1.1.

## Reproduce the computations

Use a fresh environment. The optional `loops` extra supplies NumPy and SciPy for the three-agent optimization problem.

```sh
python -m pip install ".[loops]"
python -m unittest discover -v
python examples/weekend.py
python examples/run_all.py
```

The [workflow](.github/workflows/tests.yml) runs the tests on Python 3.10–3.13 and checks both complete program outputs against reference digests. The [delegation tests](tests/test_delegation.py) compare the algorithm with independent enumeration for every 3×3 Boolean table and every pair of 2×2 tables.

## Scope and cost

This is research software for finite models. It assumes that someone has specified which combinations are acceptable. It cannot extract that judgment from footage, infer business policy from prose or establish the accuracy of an evaluator. The general delegation API covers two agents. The three-agent loop is a separate model.

For one approval, start with `survives`. For a grant with r rows, c columns and h contexts, checking a validated grant examines at most r × c × h entries. Input validation also reads the supplied tables. Listing all maximal grants may require exponential output. An 18×18 table with zeros on the diagonal and ones elsewhere has 262,142 nonempty maximal rectangles. The separate `is_unified` aspect search can take factorial time.

## Revisions

- **v1.2.1** updates the papers, documentation, licensing and automated checks.
- **v1.2.0** implements general two-agent delegation and renewal.
- **v1.1.1** corrects the no-theme row in Example 7.3 and the empty-table case.
- **v1.1.0** introduces the governance paper and the opening example.

## Citation and use

See [CITATION.cff](CITATION.cff) for citation metadata.

**Noncommercial research is free** under the [HoloMathics Noncommercial Research License](LICENSE). The license covers the software and README. The two papers are available separately for reading and citation.

**Commercial use requires a separate written license from HoloMathics, LLC.** For commercial product development, consulting, hosted services or internal business use, contact [mirco@holomathics.com](mailto:mirco@holomathics.com) before use.
