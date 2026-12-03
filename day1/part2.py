"""Advent of Code 2026 - Day 1, Part 2."""

import math
from collections import Counter

from nicegui import ui

from aoc_utils import lines
from day1.train_ascii import ascii_train_frames, show_ascii_animation

def solve(raw_input: str) -> str | int:
    rows = lines(raw_input)
    counts = Counter(rows)
    most_common = Counter(counts).most_common()
    most_common.reverse()

    first = most_common[0]
    second = most_common[1]
    third = most_common[2]
    ans = int(first[0])*int(second[0])*int(third[0])
    return ans

def visualize(raw_input: str) -> None:
    """The three least common values trundle in on the stopping service."""
    picks = Counter(lines(raw_input)).most_common()[::-1][:3]
    carriage_labels = [
        (f"#{rank}: {value}", f"seen {count}x")
        for rank, (value, count) in enumerate(picks, start=1)
    ]
    frames = ascii_train_frames(carriage_labels, engine_name="STOPPING")
    show_ascii_animation(frames)

    product = math.prod(int(value) for value, _ in picks)
    ui.label(f"Least common: {' × '.join(value for value, _ in picks)} = {product}")
