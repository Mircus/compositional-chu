"""Figure 1 and Proposition 5.5. Run with python examples/weekend.py."""
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cchu import delegation

OPTIONS = (0, 1)
# Rows: gesture cut/shown. Columns: phrase obscured/heard.
ENDINGS = {"W": [[1, 1], [1, 1]], "R": [[0, 1], [1, 1]]}


def conflicts(editor, composer, endings):
    return delegation.conflicts((editor, composer), {k: ENDINGS[k] for k in endings})


def maximal(endings):
    return delegation.maximal({k: ENDINGS[k] for k in endings})


if __name__ == "__main__":
    print("0 = cut or obscured, 1 = shown or heard")
    print("Walking past only:", maximal("W"))
    print("Both endings:", maximal("WR"))
    print("Failed renewal (editor, composer, ending):",
          conflicts(OPTIONS, OPTIONS, "WR"))
