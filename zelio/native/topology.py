"""Read-only semantics for a constrained native discrete LD cell grid."""

from collections import defaultdict, deque
from dataclasses import dataclass

from .environment import NativeError


@dataclass(frozen=True)
class Cell:
    wire: bool = False
    contact: str | None = None
    inverse: bool = False
    north: bool = False
    south: bool = False


def validate_grid(rows, coils):
    if not 1 <= len(rows) <= 240 or any(len(row) != 5 for row in rows):
        raise NativeError("unsupported_grid", "Expected a bounded five-column contact grid")
    if not coils or len(set(coils.values())) != len(coils) or any(row not in range(len(rows)) for row in coils):
        raise NativeError("unsupported_grid", "Expected unique direct output coils on valid grid rows")
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            if cell.wire and cell.contact is not None:
                raise NativeError("unsupported_grid", "Ambiguous contact cell")
            if cell.north and (r == 0 or not rows[r - 1][c].south):
                raise NativeError("unsupported_grid", "Unpaired north routing")
            if cell.south and (r + 1 == len(rows) or not rows[r + 1][c].north):
                raise NativeError("unsupported_grid", "Unpaired south routing")
            if cell.south and r == 119:
                raise NativeError("unsupported_grid", "Vertical routing crosses the editor page boundary")


def evaluate_grid(rows, coils, inputs):
    """Evaluate reachability from the left rail under stable Boolean inputs."""
    validate_grid(rows, coils)
    connections = defaultdict(list)
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            if cell.wire or (cell.contact is not None and inputs.get(cell.contact, False) != cell.inverse):
                connections[r, c].append((r, c + 1))
            if cell.south:
                top, bottom = (r, c + 1), (r + 1, c + 1)
                connections[top].append(bottom)
                connections[bottom].append(top)
    reached = {(r, 0) for r in range(len(rows))}
    pending = deque(reached)
    while pending:
        for destination in connections[pending.popleft()]:
            if destination not in reached:
                reached.add(destination)
                pending.append(destination)
    return {name: (r, 5) in reached for r, name in coils.items()}
