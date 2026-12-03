# Advent of Code 2026

A local, browser-based harness for running Advent of Code solutions.

## Running

Requires [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 and dependencies for you).

```sh
uv run python main.py
```

Then open <http://localhost:8080>.

## Usage

- Pick a day from the sidebar, or click **New day** to scaffold the next `dayN/` folder.
- Choose **Sample** or **Full** input, then paste it into the editor or load a file. Inputs are
  saved automatically to `dayN/input_sample.txt` and `dayN/input_full.txt`.
- Click **Run Part 1** or **Run Part 2**. The answer, any `print()` output, tracebacks and the
  run time are shown alongside the input. Solution files are reloaded on every run, so there is
  no need to restart the app after editing them.

## Writing a solution

Each `dayN/part1.py` and `dayN/part2.py` exposes:

```python
def solve(raw_input: str) -> str | int: ...
```

Optionally, add `visualize(raw_input: str) -> None` and create NiceGUI elements inside it
(`from nicegui import ui`); they are rendered under that part's result after a successful run.

Shared helpers for parsing, grids and graphs live in `aoc_utils.py`.

Full puzzle inputs (`input_full.txt`) are git-ignored, as Advent of Code asks that they are not
shared publicly.
