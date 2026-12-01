"""One plotting style for every EDA notebook.

Palette: validated 5-slot categorical set (dataviz method -- adjacent-pair
CVD dE 24.2, lightness band pass). Aqua and yellow sit below 3:1 contrast on
white, so segment identity is ALWAYS carried by a legend or direct label,
never color alone. Segment->color is a fixed mapping, never a cycle: a filter
that drops segments must not repaint the survivors.
"""

from __future__ import annotations

import matplotlib as mpl

# Fixed segment -> color mapping (validated categorical slots 1-5, light mode).
SEGMENT_COLORS: dict[str, str] = {
    "evergreen": "#2a78d6",  # blue
    "seasonal": "#1baf7a",  # aqua
    "news": "#eda100",  # yellow
    "entertainment": "#008300",  # green
    "long-tail": "#4a3aa7",  # violet
}
SEGMENT_ORDER = list(SEGMENT_COLORS)

# Sequential ramp (single hue, light->dark) for magnitude encodings/heatmaps.
SEQUENTIAL = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

INK = "#0b0b0b"
INK_SECONDARY = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
SURFACE = "#fcfcfb"


def apply_style() -> None:
    """Apply the shared style. Call once at the top of every notebook."""
    mpl.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "figure.figsize": (9, 4),
            "figure.dpi": 110,
            "axes.edgecolor": GRID,
            "axes.linewidth": 0.8,
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 0.6,
            "axes.axisbelow": True,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titlecolor": INK,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.labelcolor": INK_SECONDARY,
            "axes.labelsize": 9,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "lines.linewidth": 1.6,
            "legend.frameon": False,
            "legend.fontsize": 8,
            "font.family": "sans-serif",
        }
    )
