"""Deterministic traffic sequence model with integer millisecond time."""

from .spec import OUTPUTS, PHASES, Project

ALL_RED = {"a_red", "b_red"}
LAMPS = (
    ALL_RED,
    {"a_green", "b_red"},
    {"a_yellow", "b_red"},
    ALL_RED,
    {"a_red", "b_green"},
    {"a_red", "b_yellow"},
)


class Traffic:
    """Advance a held input over a time interval and return the end state."""

    def __init__(self, project: Project):
        self.project = project
        self.phase_index = 0
        self.elapsed_ms = 0
        self.state = "unpowered"
        self.durations = tuple(seconds * 1000 for seconds in project.presets_seconds)
        self.cycle_ms = sum(self.durations)

    def step(self, enabled: bool, milliseconds: int = 0, *, powered: bool = True) -> dict[str, bool]:
        if type(enabled) is not bool or type(powered) is not bool:
            raise ValueError("Enable and power must be booleans")
        if type(milliseconds) is not int or milliseconds < 0:
            raise ValueError("Elapsed milliseconds must be a nonnegative integer")
        if not powered or not enabled:
            self.phase_index = self.elapsed_ms = 0
            self.state = "disabled" if powered else "unpowered"
            active = ALL_RED if powered else set()
        else:
            remaining = self.elapsed_ms + milliseconds % self.cycle_ms
            while remaining >= self.durations[self.phase_index]:
                remaining -= self.durations[self.phase_index]
                self.phase_index = (self.phase_index + 1) % len(PHASES)
            self.elapsed_ms = remaining
            self.state = PHASES[self.phase_index]
            active = LAMPS[self.phase_index]
        return {address: name in active for name, address in zip(OUTPUTS, self.project.addresses)}
