"""Advent of Code 2026 - Day 2, Part 1."""

from aoc_utils import chars
from day2.ring_animation import animate_program


def solve(raw_input: str) -> str | int:
    instructions = chars(raw_input)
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

def visualize(raw_input: str) -> None:
    """Reuse Part 2's ring animation, but with the program in its original order."""
    animate_program(chars(raw_input), title="Original program")
