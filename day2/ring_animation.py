"""Animated ring of coloured waypoints for Day 2, shared by both parts."""

import math
from dataclasses import dataclass

from nicegui import ui

TRACK = "roygbv"
TRACK_COLOURS = {
    "r": "#e53935",
    "o": "#fb8c00",
    "y": "#fdd835",
    "g": "#43a047",
    "b": "#1e88e5",
    "v": "#8e24aa",
}
RING_CENTRE = 150
RING_RADIUS = 105
ROBOT_ORBIT_RADIUS = 70
WAYPOINT_RADIUS = 20
TICK_SECONDS = 0.05
DEFAULT_STEPS_PER_SECOND = 10
STRIP_WINDOW = 30
MAX_BAR_HEIGHT = 36


@dataclass
class Move:
    instruction: str
    start_index: int
    distance: int
    total_before: int


def plan_moves(program: list[str]) -> list[Move]:
    """Work out every move up front: where it starts, where it goes and how far it is."""
    moves: list[Move] = []
    track_index = 0
    total_distance = 0
    for instruction in program:
        target_index = TRACK.index(instruction)
        # Always move at least one step, so landing on the same colour costs a full lap of 6.
        distance = (target_index - track_index - 1) % len(TRACK) + 1
        moves.append(Move(instruction, track_index, distance, total_distance))
        track_index = target_index
        total_distance += distance
    return moves


def point_on_ring(track_position: float, radius: float = RING_RADIUS) -> tuple[float, float]:
    """Turn a (possibly fractional) track position into x, y. Red is at the top, going clockwise."""
    angle = 2 * math.pi * track_position / len(TRACK) - math.pi / 2
    return RING_CENTRE + radius * math.cos(angle), RING_CENTRE + radius * math.sin(angle)


def trail_path(start_position: float, end_position: float) -> str:
    """An SVG path that follows the ring clockwise from one track position to another."""
    sample_count = max(2, int((end_position - start_position) * 12) + 1)
    commands = []
    for sample in range(sample_count):
        position = start_position + (end_position - start_position) * sample / (sample_count - 1)
        x, y = point_on_ring(position)
        commands.append(f"{'M' if sample == 0 else 'L'}{x:.1f},{y:.1f}")
    return " ".join(commands)


def render_ring(move: Move, progress: float) -> str:
    """Draw the ring, the trail of the current move, its target and the robot."""
    size = RING_CENTRE * 2
    target_index = TRACK.index(move.instruction)
    move_colour = TRACK_COLOURS[move.instruction]
    shapes = [
        f'<circle cx="{RING_CENTRE}" cy="{RING_CENTRE}" r="{RING_RADIUS}" '
        'fill="none" stroke="#bbb" stroke-width="2" stroke-dasharray="4 4"/>'
    ]
    if progress > 0:
        trail = trail_path(move.start_index, move.start_index + progress)
        shapes.append(
            f'<path d="{trail}" fill="none" stroke="{move_colour}" stroke-width="14" '
            'stroke-linecap="round" stroke-opacity="0.45"/>'
        )
    for track_index, letter in enumerate(TRACK):
        x, y = point_on_ring(track_index)
        if track_index == target_index:
            shapes.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{WAYPOINT_RADIUS + 7}" fill="none" '
                f'stroke="{move_colour}" stroke-width="3" stroke-dasharray="5 3"/>'
            )
        shapes.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{WAYPOINT_RADIUS}" '
            f'fill="{TRACK_COLOURS[letter]}" stroke="#333" stroke-width="1"/>'
        )
        shapes.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="15" font-weight="bold" fill="white" '
            f'text-anchor="middle" dominant-baseline="central">{letter}</text>'
        )
    robot_x, robot_y = point_on_ring(move.start_index + progress, ROBOT_ORBIT_RADIUS)
    shapes.append(
        f'<text x="{robot_x:.1f}" y="{robot_y:.1f}" font-size="26" '
        'text-anchor="middle" dominant-baseline="central">🤖</text>'
    )
    steps_this_move = int(progress)
    shapes.append(
        f'<text x="{RING_CENTRE}" y="{RING_CENTRE - 6}" font-size="30" font-weight="bold" '
        f'text-anchor="middle" dominant-baseline="central">{move.total_before + steps_this_move}</text>'
    )
    shapes.append(
        f'<text x="{RING_CENTRE}" y="{RING_CENTRE + 20}" font-size="13" fill="{move_colour}" '
        f'font-weight="bold" text-anchor="middle" dominant-baseline="central">'
        f"+{steps_this_move} of {move.distance}</text>"
    )
    return f'<svg width="{size}" height="{size}">{"".join(shapes)}</svg>'


def render_strip(moves: list[Move], move_number: int, progress: float) -> str:
    """A window of the program: one tile per instruction, with a bar showing how far it went."""
    first_visible = max(0, move_number - STRIP_WINDOW // 3)
    tiles = []
    for index in range(first_visible, min(len(moves), first_visible + STRIP_WINDOW)):
        move = moves[index]
        colour = TRACK_COLOURS[move.instruction]
        if index < move_number:
            travelled, opacity = move.distance, 0.6
        elif index == move_number:
            travelled, opacity = progress, 1.0
        else:
            travelled, opacity = 0, 0.3
        bar_height = MAX_BAR_HEIGHT * travelled / len(TRACK)
        border = "2px solid #222" if index == move_number else "2px solid transparent"
        tiles.append(
            f'<div style="display:flex;flex-direction:column;align-items:center;gap:2px;opacity:{opacity}">'
            f'<div style="height:{MAX_BAR_HEIGHT}px;width:14px;display:flex;align-items:flex-end">'
            f'<div style="height:{bar_height:.0f}px;width:100%;background:{colour};border-radius:2px"></div>'
            "</div>"
            f'<div style="width:16px;height:16px;background:{colour};border:{border};border-radius:3px"></div>'
            "</div>"
        )
    return f'<div style="display:flex;gap:3px">{"".join(tiles)}</div>'


def animate_program(program: list[str], title: str = "Program") -> None:
    """Animate the robot following `program` around the ring."""
    moves = plan_moves([instruction for instruction in program if instruction in TRACK])
    if not moves:
        ui.label("Nothing to animate.")
        return
    move_number = 0
    progress = 0.0
    playing = True

    def is_finished() -> bool:
        return move_number == len(moves) - 1 and progress >= moves[-1].distance

    def redraw() -> None:
        move = moves[move_number]
        ring.content = render_ring(move, progress)
        strip.content = render_strip(moves, move_number, progress)
        moves_completed = move_number + (1 if progress >= move.distance else 0)
        if moves_completed:
            last_completed = moves[moves_completed - 1]
            average = (last_completed.total_before + last_completed.distance) / moves_completed
            average_text = f"average move {average:.2f} (best possible is 6)"
        else:
            average_text = "average move -"
        stats.set_text(
            f"Move {move_number + 1} of {len(moves)}: head to '{move.instruction}', "
            f"{move.distance} steps · {average_text}"
        )
        play_button.set_text("Replay" if is_finished() else "Pause" if playing else "Play")

    def tick() -> None:
        nonlocal move_number, progress, playing
        if not playing:
            return
        move = moves[move_number]
        if is_finished():
            playing = False
        elif progress >= move.distance:
            # Arrived: the next tick starts the next move, so each arrival pauses briefly.
            move_number += 1
            progress = 0.0
        else:
            progress = min(move.distance, progress + speed.value * TICK_SECONDS)
        redraw()

    def toggle_play() -> None:
        nonlocal move_number, progress, playing
        if is_finished():
            move_number, progress = 0, 0.0
            playing = True
        else:
            playing = not playing
        redraw()

    def skip_to_end() -> None:
        nonlocal move_number, progress, playing
        move_number = len(moves) - 1
        progress = float(moves[-1].distance)
        playing = False
        redraw()

    ui.label(f"{title}: {len(moves)} moves").classes("text-bold")
    with ui.row().classes("items-center gap-8"):
        ring = ui.html("", sanitize=False)
        with ui.column().classes("gap-3"):
            stats = ui.label()
            strip = ui.html("", sanitize=False)
            with ui.row().classes("items-center"):
                play_button = ui.button("Pause", on_click=toggle_play)
                ui.button("Skip to end", on_click=skip_to_end).props("outline")
            ui.label("Speed (steps per second)").classes("text-caption")
            speed = ui.slider(min=1, max=300, value=DEFAULT_STEPS_PER_SECOND).props("label").classes("w-64")

    redraw()
    ui.timer(TICK_SECONDS, tick)
