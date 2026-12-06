"""Advent of Code 2026 - Day 3, Part 1."""

from aoc_utils import parse_grid, find_in_grid, grid_bounds


def solve(raw_input: str) -> str | int:
    grid = parse_grid(raw_input)

    max_width, max_height = grid_bounds(grid)
    trees = find_in_grid(grid, "#")
    tree_positions = {t for t in trees}
    square_count=0
    
    for x, y in tree_positions:
        limit = min((max_width - x - 1), (max_height - y - 1))
        for n in range(1, limit + 1):
            top_right = (x + n, y)
            bottom_left = (x, y + n)
            bottom_right = (x + n, y + n)

            if (
                top_right in tree_positions
                and bottom_left in tree_positions
                and bottom_right in tree_positions
            ):
                square_count += 1

    return square_count


# Optional: build NiceGUI elements to visualise the puzzle. Called after a
# successful run, inside the result card, with the same input.
#
# from nicegui import ui
#
# def visualize(raw_input: str) -> None:
#     ui.label("Hello from Part 1")
