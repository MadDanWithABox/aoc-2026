"""Advent of Code 2026 - Day 2, Part 2."""

from aoc_utils import chars
from collections import Counter

def rearrange_instructions(instructions: list) -> list[str]:
    optimal_order = "rvbgyo" #because we start at r, want to do as many r-> r steps as poss, then the next largest span, which is r -> v, and so on.
    counts = Counter(instructions)
    new_instructions= ""
    for char in optimal_order:
        new_instructions += char * counts[char] 
    return list(new_instructions)


def solve(raw_input: str) -> str | int:
    original_instructions = chars(raw_input)
    instructions = rearrange_instructions(original_instructions)
    sequence = "roygbv"
    position = "r"
    total_steps_made = 0
    steps_made = 0
    for inst in instructions:
        while position!= inst or steps_made == 0:
            current_index = sequence.index(position)
            next_index = (current_index + 1) % len(sequence)
            position = sequence[next_index]
            steps_made+=1
        total_steps_made += steps_made
        steps_made=0
    return total_steps_made


# Optional: build NiceGUI elements to visualise the puzzle. Called after a
# successful run, inside the result card, with the same input.
#
# from nicegui import ui
#
# def visualize(raw_input: str) -> None:
#     ui.label("Hello from Part 2")
