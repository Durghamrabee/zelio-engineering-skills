"""Read the observed English ZelioSoft2 5.4.3 clock panel layout.

This is a diagnostic for a fixed screenshot geometry. The displayed clock
has whole-second resolution, and the display refresh delay is separate.
"""

from datetime import datetime, timedelta
from math import isfinite


_DIGITS = {
    "01110/10001/10011/10101/11001/10001/01110": "0",
    "00100/01100/00100/00100/00100/00100/01110": "1",
    "01110/10001/00001/00010/00100/01000/11111": "2",
    "01110/10001/00001/00110/00001/10001/01110": "3",
    "00010/00110/01010/10010/11111/00010/00010": "4",
    "11111/10000/11110/00001/00001/10001/01110": "5",
    "01110/10001/10000/11110/10001/10001/01110": "6",
    "11111/00001/00001/00010/00100/00100/00100": "7",
    "01110/10001/10001/01110/10001/10001/01110": "8",
    "01110/10001/10001/01111/00001/10001/01110": "9",
}
_DIGIT_X = (26, 42, 74, 90, 122, 138, 154, 170, 202, 218, 250, 266, 298, 314)


def decode_clock(size, pixel):
    """Return a naive simulator datetime, or None for an unrecognized frame."""
    if size != (631, 194):
        return None
    digits = []
    for left in _DIGIT_X:
        rows = []
        for y in range(152, 171, 3):
            row = [pixel((left + col * 3, y)) for col in range(5)]
            if any(color not in {(0, 255, 0), (0, 132, 0)} for color in row):
                return None
            rows.append("".join("1" if color[1] == 255 else "0" for color in row))
        digit = _DIGITS.get("/".join(rows))
        if digit is None:
            return None
        digits.append(digit)
    try:
        return datetime.strptime("".join(digits), "%d%m%Y%H%M%S")
    except ValueError:
        return None


def elapsed_bounds(anchor, observation):
    """Bound elapsed display time from two ordered before/after clock pairs.

    Allow one second at either end for quantization. These bounds exclude
    repaint lag and require no acceleration estimate.
    """
    if any(value is None for value in (*anchor, *observation)):
        return None
    first, last = anchor
    before, after = observation
    if not first <= last <= before <= after:
        return None
    tick = timedelta(seconds=1)
    return (max(0.0, (before - last - 2 * tick).total_seconds()),
            (after - first + 2 * tick).total_seconds())


def classify_elapsed(bounds, lower, upper):
    """Compare an inclusive uncertainty interval with a half-open phase."""
    if bounds is None:
        return "inconclusive"
    first, last = bounds
    if first >= lower and last < upper:
        return "consistent"
    if last < lower or first >= upper:
        return "outside"
    return "inconclusive"

def qualify_phase(anchor, observation, lower, upper, *, max_repaint_lag_seconds=None):
    """Classify a phase only with a measured bound on repaint/read skew.

    The caller supplies the shared maximum age for both ordered pairs. An
    unqualified display interval remains available for diagnostics.
    """
    if not (isfinite(lower) and isfinite(upper) and 0 <= lower < upper):
        raise ValueError("Expected a finite nonempty phase interval")
    lag = max_repaint_lag_seconds
    if lag is not None and (type(lag) not in (int, float) or not isfinite(lag) or lag < 0):
        raise ValueError("Repaint lag bound must be finite and nonnegative")
    display = elapsed_bounds(anchor, observation)
    qualified = None if display is None or lag is None else (max(0.0, display[0] - lag), display[1] + lag)
    return {"display_seconds": display, "qualified_seconds": qualified,
            "classification": classify_elapsed(qualified, lower, upper)}
