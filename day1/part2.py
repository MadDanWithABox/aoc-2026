"""Advent of Code 2026 - Day 1, Part 2."""

from aoc_utils import lines
from collections import Counter

def solve(raw_input: str) -> str | int:
    rows = lines(raw_input)
    counts = Counter(rows)
    most_common = Counter(counts).most_common()
    most_common.reverse()
    print(most_common)
    first = most_common[0]
    second = most_common[1]
    third = most_common[2]
    ans = int(first[0])*int(second[0])*int(third[0])
    return ans

# Optional: build NiceGUI elements to visualise the puzzle. Called after a
# successful run, inside the result card, with the same input.
#
# from nicegui import ui
#
# def visualize(raw_input: str) -> None:
#     ui.label("Hello from Part 2")
