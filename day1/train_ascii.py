"""ASCII train drawing and animation for the Day 1 visualisations."""


LOCOMOTIVE_BODY: tuple[str, ...] = (
    " ____        ||    ",
    "|[] |________||__  ",
    "|   | {name:^10} |\\ ",
    "|___|____________|_\\",
    " (o)   (o)   (o)    ",
)
LOCOMOTIVE_SMOKE: tuple[str, ...] = ("   0  O  o  .       ", "  0  O  o  .        ")


def ascii_train(carriage_labels: list[tuple[str, str]], engine_name: str = "AoC") -> list[str]:
    """Draw a right-facing train as text rows (smoke, body, wheels).

    Each carriage carries two short label lines; the first carriage in the list
    sits directly behind the locomotive.
    """
    carriage_width = max(len(text) for label in carriage_labels for text in label) + 4
    carriages: list[list[str]] = [
        [
            " " + "_" * carriage_width + " ",
            "|" + f"  {top_line}".ljust(carriage_width) + "|",
            "|" + f"  {bottom_line}".ljust(carriage_width) + "|",
            "|" + "_" * carriage_width + "|",
            "  (o)".ljust(carriage_width - 3) + "(o)  ",
        ]
        for top_line, bottom_line in carriage_labels
    ]
    locomotive = [row.format(name=engine_name[:10]) for row in LOCOMOTIVE_BODY]

    pieces = [*reversed(carriages), locomotive]
    coupler_row = 3
    body_rows = [
        ("=" if row_index == coupler_row else " ").join(piece[row_index] for piece in pieces)
        for row_index in range(len(LOCOMOTIVE_BODY))
    ]
    smoke_indent = len(body_rows[0]) - len(locomotive[0])
    return [" " * smoke_indent + LOCOMOTIVE_SMOKE[0], *body_rows]


def ascii_train_frames(
    carriage_labels: list[tuple[str, str]],
    engine_name: str = "AoC",
    step: int = 2,
) -> list[str]:
    """Frames of the train pulling in from the left and stopping at the platform."""
    train_rows = ascii_train(carriage_labels, engine_name)
    train_width = max(len(row) for row in train_rows)
    scene_width = train_width + 4
    final_offset = 2
    smoke_column = train_width - len(LOCOMOTIVE_SMOKE[0])

    frames: list[str] = []
    offsets = [*range(-train_width, final_offset, step), final_offset]
    for frame_number, offset in enumerate(offsets):
        rows = list(train_rows)
        rows[0] = " " * smoke_column + LOCOMOTIVE_SMOKE[frame_number % 2]
        canvas = []
        for row in rows:
            padded = " " * max(offset, 0) + row[max(-offset, 0):]
            canvas.append(padded[:scene_width].ljust(scene_width))
        canvas.append("-+-" * (scene_width // 3) + "-" * (scene_width % 3))
        frames.append("\n".join(canvas))
    return frames


def show_ascii_animation(frames: list[str], seconds_per_frame: float = 0.05) -> None:
    """Play text frames in the harness UI once, with a button to replay them."""
    from nicegui import ui 

    scene = ui.label(frames[0]).classes(
        "w-full whitespace-pre font-mono text-xs leading-tight p-2 rounded bg-grey-2 "
        "overflow-x-auto"
    )
    frame_index = 0

    def show_next_frame() -> None:
        nonlocal frame_index
        if frame_index >= len(frames) - 1:
            timer.deactivate()
            return
        frame_index += 1
        scene.set_text(frames[frame_index])

    def replay() -> None:
        nonlocal frame_index
        frame_index = 0
        scene.set_text(frames[0])
        timer.activate()

    timer = ui.timer(seconds_per_frame, show_next_frame)
    ui.button("Replay", icon="replay", on_click=replay).props("flat dense")
