"""Figure 1 and Section 5. Run with python examples/weekend.py."""
from itertools import product, combinations

OPTIONS = (0, 1)


def conflicts(editor, composer, endings):
    """0 means gesture cut or phrase obscured. R requires at least one cue."""
    return [(x, y, k) for x, y, k in product(editor, composer, endings)
            if k == "R" and not (x or y)]


def maximal(endings):
    grants = [a for n in (1, 2) for a in combinations(OPTIONS, n)]
    safe = [(a, b) for a, b in product(grants, repeat=2)
            if not conflicts(a, b, endings)]
    return [(a, b) for a, b in safe if not any(
        (a, b) != (c, d) and set(a) <= set(c) and set(b) <= set(d)
        for c, d in safe)]


if __name__ == "__main__":
    print("0 = cut or obscured, 1 = shown or heard")
    print("Walking past only:", maximal("W"))
    print("Both endings:", maximal("WR"))
    print("Failed renewal (editor, composer, ending):",
          conflicts(OPTIONS, OPTIONS, "WR"))
