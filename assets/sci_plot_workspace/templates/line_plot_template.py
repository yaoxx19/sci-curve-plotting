"""Line plot template following the workspace SCI plotting rules."""

import argparse
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from style.plot_style import (  # noqa: E402
    check_font,
    format_axes,
    get_figsize,
    place_legend,
    save_figure,
    set_sci_style,
    validate_figure,
)


def load_data(demo: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Load raw data or create demo data, then save processed data."""
    raw_file = PROJECT_ROOT / "data" / "line_plot_data.csv"
    processed_dir = PROJECT_ROOT / "data" / ("processed_demo" if demo else "processed")
    processed_dir.mkdir(parents=True, exist_ok=True)

    if raw_file.exists() and not demo:
        data = np.genfromtxt(raw_file, delimiter=",", names=True, ndmin=1)
        x = np.asarray(data["s"], dtype=float)
        y1 = np.asarray(data["q_1"], dtype=float)
        y2 = np.asarray(data["q_2"], dtype=float)
        source = raw_file.name
    else:
        if not demo:
            raise FileNotFoundError(f"Missing real data: {raw_file}. Use --demo only for synthetic examples.")
        x = np.linspace(0, 10, 11)
        y1 = 32 + 16 * x + 8 * np.sin(x / 1.7)
        y2 = 24 + 14 * x + 10 * np.cos(x / 2.1)
        source = "demo data"

    valid = np.isfinite(x) & np.isfinite(y1) & np.isfinite(y2)
    if not np.any(valid):
        raise ValueError("No finite observations remain after data cleaning.")
    processed = np.column_stack([x[valid], y1[valid], y2[valid]])
    np.savetxt(
        processed_dir / "line_plot_processed.csv",
        processed,
        delimiter=",",
        header="s,q_1,q_2",
        comments="",
    )
    print(f"[data] Source: {source}; n={len(x)}; missing/invalid removed={np.count_nonzero(~valid)}")
    return x[valid], y1[valid], y2[valid]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use synthetic example data, never research results")
    demo = parser.parse_args().demo
    font_name = check_font("Times New Roman", allow_fallback=False)
    set_sci_style(font_name=font_name, font_size=11)

    x, y1, y2 = load_data(demo=demo)

    fig, ax = plt.subplots(figsize=get_figsize(width_cm=9.0, height_cm=5.2))
    ax.plot(x, y1, color="black", linewidth=1.3, linestyle="-", marker="o", markersize=4.2, label="Group 1")
    ax.plot(x, y2, color="0.35", linewidth=1.3, linestyle="--", marker="s", markersize=4.2, label="Group 2")

    ax.set_xlabel(r"$s$ (mm)")
    ax.set_ylabel(r"$q$ (kPa)")

    y_max = float(np.ceil(max(y1.max(), y2.max()) / 50.0) * 50.0)
    format_axes(
        ax,
        xlim=(0, 10),
        ylim=(0, y_max),
        xticks=np.arange(0, 10.1, 2),
        yticks=np.arange(0, y_max + 0.1, 50),
    )
    place_legend(ax, frameon=False)

    validate_figure(fig, ax, enforce_curve_height=True)
    save_figure(fig, ("demo_" if demo else "") + "fig_line_plot", out_dir=PROJECT_ROOT / "figures")
    plt.close(fig)


if __name__ == "__main__":
    main()
