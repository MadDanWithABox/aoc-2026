"""Local Advent of Code harness.

Discovers `dayN/` folders, lets you edit or upload sample/full inputs, runs
`part1.py` / `part2.py` on demand, and shows the answer, captured `print()`
output, tracebacks, timing and any custom visualisation.

Run with:  uv run python main.py
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import time
import traceback
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Literal

from nicegui import events, run, ui

PROJECT_ROOT = Path(__file__).parent
DAY_FOLDER_PATTERN = re.compile(r"^day(\d+)$")

InputKind = Literal["sample", "full"]
PartName = Literal["part1", "part2"]
PART_NAMES: tuple[PartName, ...] = ("part1", "part2")

PART_TEMPLATE = '''"""Advent of Code 2026 - Day {day_number}, {part_title}."""

from aoc_utils import lines


def solve(raw_input: str) -> str | int:
    rows = lines(raw_input)
    return len(rows)


# Optional: build NiceGUI elements to visualise the puzzle. Called after a
# successful run, inside the result card, with the same input.
#
# from nicegui import ui
#
# def visualize(raw_input: str) -> None:
#     ui.label("Hello from {part_title}")
'''


# --- Day discovery & persistence ---------------------------------------------


def day_number(day_folder: Path) -> int:
    match = DAY_FOLDER_PATTERN.match(day_folder.name)
    return int(match.group(1)) if match else 0


def discover_days() -> list[Path]:
    """Return every `dayN/` folder in the project root, sorted by day number."""
    day_folders = [
        path
        for path in PROJECT_ROOT.iterdir()
        if path.is_dir() and DAY_FOLDER_PATTERN.match(path.name)
    ]
    return sorted(day_folders, key=day_number)


def input_path(day_folder: Path, input_kind: InputKind) -> Path:
    return day_folder / f"input_{input_kind}.txt"


def read_input(day_folder: Path, input_kind: InputKind) -> str:
    path = input_path(day_folder, input_kind)
    return path.read_text() if path.exists() else ""


def write_input(day_folder: Path, input_kind: InputKind, raw_input: str) -> None:
    input_path(day_folder, input_kind).write_text(raw_input)


def create_day(new_day_number: int) -> Path:
    """Scaffold a new `dayN/` folder with stub solutions and empty inputs."""
    day_folder = PROJECT_ROOT / f"day{new_day_number}"
    day_folder.mkdir(exist_ok=False)
    for part_name in PART_NAMES:
        part_title = part_name.replace("part", "Part ")
        (day_folder / f"{part_name}.py").write_text(
            PART_TEMPLATE.format(day_number=new_day_number, part_title=part_title)
        )
    for input_kind in ("sample", "full"):
        write_input(day_folder, input_kind, "")
    return day_folder


# --- Execution ---------------------------------------------------------------


@dataclass
class RunResult:
    answer: str | None
    printed_output: str
    error_traceback: str | None
    elapsed_seconds: float
    module: ModuleType | None


def load_part_module(day_folder: Path, part_name: PartName) -> ModuleType:
    """Import a part file fresh from disk so edits are picked up on every run."""
    module_path = day_folder / f"{part_name}.py"
    module_name = f"{day_folder.name}_{part_name}_{time.monotonic_ns()}"
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def execute_solve(day_folder: Path, part_name: PartName, raw_input: str) -> RunResult:
    """Load and run `solve`, capturing printed output, errors and timing."""
    printed_output = io.StringIO()
    answer: str | None = None
    error_traceback: str | None = None
    elapsed_seconds = 0.0
    module: ModuleType | None = None

    with contextlib.redirect_stdout(printed_output):
        try:
            module = load_part_module(day_folder, part_name)
            start_time = time.perf_counter()
            try:
                result = module.solve(raw_input)
            finally:
                elapsed_seconds = time.perf_counter() - start_time
            answer = None if result is None else str(result)
        except Exception:
            error_traceback = traceback.format_exc()

    return RunResult(
        answer=answer,
        printed_output=printed_output.getvalue(),
        error_traceback=error_traceback,
        elapsed_seconds=elapsed_seconds,
        module=module,
    )


def format_duration(elapsed_seconds: float) -> str:
    if elapsed_seconds < 1e-3:
        return f"{elapsed_seconds * 1e6:.0f} µs"
    if elapsed_seconds < 1:
        return f"{elapsed_seconds * 1e3:.1f} ms"
    return f"{elapsed_seconds:.2f} s"


# --- UI ----------------------------------------------------------------------

MONOSPACE_BLOCK = (
    "w-full whitespace-pre-wrap font-mono text-xs p-2 rounded bg-grey-2 "
    "max-h-64 overflow-auto"
)


class ResultPanel:
    """A card showing the outcome of running one part."""

    def __init__(self, part_name: PartName) -> None:
        self.answer: str | None = None
        self.current_raw_input = ""
        with ui.card().classes("w-full"):
            with ui.row().classes("w-full items-center"):
                ui.label(part_name.replace("part", "Part ")).classes(
                    "text-lg font-semibold"
                )
                self.status_label = ui.label("Not run").classes(
                    "ml-auto text-sm text-grey-7"
                )
            with ui.row().classes("items-center gap-1"):
                self.answer_label = ui.label("—").classes("font-mono text-2xl")
                self.copy_button = ui.button(
                    icon="content_copy", on_click=self.copy_answer
                ).props("flat dense round size=sm")
                self.copy_button.tooltip("Copy answer")
                self.copy_button.set_visibility(False)
            self.output_label = ui.label().classes(MONOSPACE_BLOCK)
            self.error_label = ui.label().classes(MONOSPACE_BLOCK + " text-negative")
            self.visualization_container = ui.column().classes("w-full")
        self.output_label.set_visibility(False)
        self.error_label.set_visibility(False)

    def show_running(self) -> None:
        self.status_label.set_text("Running…")
        self.visualization_container.clear()

    def show_result(self, result: RunResult) -> None:
        self.answer = result.answer
        succeeded = result.error_traceback is None
        status = "Failed" if not succeeded else "Done"
        self.status_label.set_text(f"{status} in {format_duration(result.elapsed_seconds)}")
        self.answer_label.set_text(result.answer if result.answer is not None else "—")
        self.copy_button.set_visibility(result.answer is not None)

        self.output_label.set_text(result.printed_output)
        self.output_label.set_visibility(bool(result.printed_output))
        self.error_label.set_text(result.error_traceback or "")
        self.error_label.set_visibility(not succeeded)

        if succeeded and result.module is not None:
            self.render_visualization(result.module)

    def render_visualization(self, module: ModuleType) -> None:
        visualize = getattr(module, "visualize", None)
        if visualize is None:
            return
        raw_input = self.current_raw_input
        with self.visualization_container:
            ui.separator()
            try:
                visualize(raw_input)
            except Exception:
                ui.label(traceback.format_exc()).classes(
                    MONOSPACE_BLOCK + " text-negative"
                )

    def copy_answer(self) -> None:
        if self.answer is not None:
            ui.clipboard.write(self.answer)
            ui.notify("Answer copied", type="positive")


class HarnessPage:
    """Per-client page state: selected day, input kind and the widgets showing them."""

    def __init__(self) -> None:
        self.days = discover_days()
        self.selected_day: Path | None = self.days[-1] if self.days else None
        self.input_kind: InputKind = "sample"
        self.result_panels: dict[PartName, ResultPanel] = {}
        self.editor: ui.codemirror | None = None
        self.build()

    def build(self) -> None:
        with ui.header().classes("items-center bg-grey-9"):
            ui.label("Advent of Code 2026").classes("text-xl font-bold")
            ui.space()
            ui.button("New day", icon="add", on_click=self.add_day).props(
                "flat color=white"
            )
        with ui.left_drawer(value=True).classes("bg-grey-1").props("width=160"):
            self.day_list()
        self.workspace()

    @ui.refreshable_method
    def day_list(self) -> None:
        ui.label("Days").classes("text-sm text-grey-7 uppercase")
        if not self.days:
            ui.label("No dayN/ folders yet").classes("text-grey-6")
        for day_folder in self.days:
            is_selected = day_folder == self.selected_day
            ui.button(
                f"Day {day_number(day_folder)}",
                on_click=lambda folder=day_folder: self.select_day(folder),
            ).props(f"{'unelevated' if is_selected else 'flat'} align=left no-caps").classes(
                "w-full"
            )

    @ui.refreshable_method
    def workspace(self) -> None:
        self.result_panels = {}
        if self.selected_day is None:
            ui.label("Click “New day” to scaffold day1/.").classes("text-grey-7")
            return

        day_folder = self.selected_day
        with ui.row().classes("w-full items-center gap-4"):
            ui.label(f"Day {day_number(day_folder)}").classes("text-2xl font-semibold")
            ui.toggle(
                {"sample": "Sample", "full": "Full"},
                value=self.input_kind,
                on_change=lambda event: self.select_input_kind(event.value),
            )
            ui.upload(
                label="Load input file", auto_upload=True, on_upload=self.handle_upload
            ).props("flat bordered dense accept=.txt").classes("w-56")
            ui.space()
            for part_name in PART_NAMES:
                ui.button(
                    f"Run {part_name.replace('part', 'Part ')}",
                    icon="play_arrow",
                    on_click=lambda name=part_name: self.run_part(name),
                )

        with ui.row().classes("w-full no-wrap items-start gap-4"):
            with ui.column().classes("w-1/2"):
                ui.label(input_path(day_folder, self.input_kind).name).classes(
                    "text-sm text-grey-7 font-mono"
                )
                self.editor = ui.codemirror(
                    read_input(day_folder, self.input_kind),
                    on_change=self.save_editor_input,
                ).classes("w-full h-[70vh] border rounded")
            with ui.column().classes("w-1/2"):
                for part_name in PART_NAMES:
                    self.result_panels[part_name] = ResultPanel(part_name)

    def select_day(self, day_folder: Path) -> None:
        self.selected_day = day_folder
        self.day_list.refresh()
        self.workspace.refresh()

    def select_input_kind(self, input_kind: InputKind) -> None:
        self.input_kind = input_kind
        self.workspace.refresh()

    def save_editor_input(self, event: events.ValueChangeEventArguments) -> None:
        if self.selected_day is not None:
            write_input(self.selected_day, self.input_kind, event.value)

    async def handle_upload(self, event: events.UploadEventArguments) -> None:
        if self.selected_day is None or self.editor is None:
            return
        raw_input = await event.file.text()
        write_input(self.selected_day, self.input_kind, raw_input)
        self.editor.set_value(raw_input)
        ui.notify(f"Loaded {event.file.name} as {self.input_kind} input")

    def add_day(self) -> None:
        self.days = discover_days()
        next_day_number = max((day_number(day) for day in self.days), default=0) + 1
        new_day_folder = create_day(next_day_number)
        self.days = discover_days()
        ui.notify(f"Created {new_day_folder.name}/", type="positive")
        self.select_day(new_day_folder)

    async def run_part(self, part_name: PartName) -> None:
        if self.selected_day is None or self.editor is None:
            return
        raw_input = self.editor.value
        result_panel = self.result_panels[part_name]
        result_panel.current_raw_input = raw_input
        result_panel.show_running()
        result = await run.io_bound(execute_solve, self.selected_day, part_name, raw_input)
        result_panel.show_result(result)


@ui.page("/")
def index_page() -> None:
    HarnessPage()


if __name__ in {"__main__", "__mp_main__"}:
    # Auto-reload is off: part files are re-imported on every run, and reloading
    # the server on each save would reset the page.
    ui.run(title="AoC 2026", reload=False)
