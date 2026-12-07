"""Advent of Code 2026 - Day 3, Part 2."""

from aoc_utils import parse_grid, find_in_grid, grid_bounds


def solve(raw_input: str) -> str | int:
    grid = parse_grid(raw_input)
    trees = find_in_grid(grid, "#")
    tree_positions = {t for t in trees}
    square_count=0
    
    for tree_a in tree_positions:
        for tree_b in tree_positions:
            if tree_a == tree_b:
                continue
            ax, ay = tree_a
            bx, by = tree_b

            a = bx - ax       #(steps across)
            b = by - ay       #(steps down)

            c = (bx - b, by + a)
            d = (ax - b, ay + a)

            if c in tree_positions and d in tree_positions:
                square_count +=1

    # we now know how many trees make valid squares, but each is counted 4 times

    return square_count // 4


# Optional: build NiceGUI elements to visualise the puzzle. Called after a
# successful run, inside the result card, with the same input.
#
# from nicegui import ui
#
# def visualize(raw_input: str) -> None:
#     ui.label("Hello from Part 1")
