"""Shared helpers for Advent of Code solutions: parsing, grids and graphs."""

from __future__ import annotations

import heapq
import re
from collections.abc import Callable, Hashable, Iterable, Iterator
from typing import TypeVar

Node = TypeVar("Node", bound=Hashable)

Point = tuple[int, int]
Grid = dict[Point, str]

ORTHOGONAL_DIRECTIONS: tuple[Point, ...] = ((0, -1), (1, 0), (0, 1), (-1, 0))
DIAGONAL_DIRECTIONS: tuple[Point, ...] = ((1, -1), (1, 1), (-1, 1), (-1, -1))
ALL_DIRECTIONS: tuple[Point, ...] = ORTHOGONAL_DIRECTIONS + DIAGONAL_DIRECTIONS

INTEGER_PATTERN = re.compile(r"-?\d+")


# --- Parsing -----------------------------------------------------------------


def lines(raw_input: str) -> list[str]:
    """Split input into lines, dropping the trailing newline."""
    return raw_input.strip("\n").splitlines()


def paragraphs(raw_input: str) -> list[list[str]]:
    """Split input into blank-line separated blocks, each a list of lines."""
    return [block.splitlines() for block in raw_input.strip("\n").split("\n\n")]


def integers(text: str) -> list[int]:
    """Extract every (optionally negative) integer from a string."""
    return [int(match) for match in INTEGER_PATTERN.findall(text)]

def chars(raw_input: str) -> list[str]:
    """split raw input into unique characters"""
    return list(raw_input)

# --- Grids -------------------------------------------------------------------


def parse_grid(raw_input: str) -> Grid:
    """Parse a character grid into a mapping of (x, y) -> character."""
    return {
        (x, y): character
        for y, row in enumerate(lines(raw_input))
        for x, character in enumerate(row)
    }


def grid_bounds(grid: Grid) -> tuple[int, int]:
    """Return (width, height) of a grid parsed with `parse_grid`."""
    width = max(x for x, _ in grid) + 1
    height = max(y for _, y in grid) + 1
    return width, height


def find_in_grid(grid: Grid, target: str) -> list[Point]:
    """Return every position holding the target character."""
    return [position for position, character in grid.items() if character == target]


def neighbours(
    position: Point, directions: Iterable[Point] = ORTHOGONAL_DIRECTIONS
) -> Iterator[Point]:
    """Yield adjacent positions in the given directions."""
    x, y = position
    for delta_x, delta_y in directions:
        yield x + delta_x, y + delta_y


def render_grid(grid: Grid, empty: str = ".") -> str:
    """Render a grid back into a multi-line string (handy for print debugging)."""
    width, height = grid_bounds(grid)
    return "\n".join(
        "".join(grid.get((x, y), empty) for x in range(width)) for y in range(height)
    )


# --- Graphs ------------------------------------------------------------------


def dijkstra(
    start: Node,
    get_edges: Callable[[Node], Iterable[tuple[Node, int]]],
) -> dict[Node, int]:
    """Shortest distances from `start`, where `get_edges(node)` yields (neighbour, cost)."""
    distances: dict[Node, int] = {start: 0}
    queue: list[tuple[int, int, Node]] = [(0, 0, start)]
    tie_breaker = 0
    while queue:
        distance, _, node = heapq.heappop(queue)
        if distance > distances.get(node, distance):
            continue
        for neighbour, cost in get_edges(node):
            new_distance = distance + cost
            if new_distance < distances.get(neighbour, new_distance + 1):
                distances[neighbour] = new_distance
                tie_breaker += 1
                heapq.heappush(queue, (new_distance, tie_breaker, neighbour))
    return distances
