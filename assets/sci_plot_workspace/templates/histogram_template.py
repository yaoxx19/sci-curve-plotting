"""Histogram template following the workspace SCI plotting rules."""

import argparse
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from style.plot_style import (  # noqa: E402
    add_zero_line,
    check_font,
    format_axes,
    get_figsize,
    save_figure,
    set_sci_style,
    validate_figure,
)


def load_data(demo: bool = False) -> np.ndarray:
    raw_file = PROJECT_ROOT / "data" / "histogram_data.csv"
    processed_dir = PROJECT_ROOT / "data" / ("processed_demo" if demo else "processed")
    processed_dir.mkdir(parents=True, exist_ok=True)

    if raw_file.exists() and not demo:
        data = np.genfromtxt(raw_file, delimiter=",", names=True, ndmin=1)
        residual = np.asarray(data["r"], dtype=float)
        source = raw_file.name
    else:
        if not demo:
            raise FileNotFoundError(f"Missing real data: {raw_file}. Use --demo only for synthetic examples.")
        rng = np.random.default_rng(42)
        residual = rng.normal(0, 1.0, size=120)
        source = "demo data"

    valid = np.isfinite(residual)
    if not np.any(valid):
        raise ValueError("No finite observations remain after data cleaning.")
    np.savetxt(
        processed_dir / "histogram_processed.csv",
        residual[valid],
        delimiter=",",
        header="r",
        comments="",
    )
    print(f"[data] Source: {source}; n={len(residual)}; missing/invalid removed={np.count_nonzero(~valid)}")
    return residual[valid]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use synthetic example data, never research results")
    demo = parser.parse_args().demo
    font_name = check_font("Times New Roman", allow_fallback=False)
    set_sci_style(font_name=font_name, font_size=11)

    residual = load_data(demo=demo)

    fig, ax = plt.subplots(figsize=get_figsize(width_cm=9.0, aspect=0.72))
    bins = np.linspace(-4, 4, 17)
    counts, _, _ = ax.hist(
        residual,
        bins=bins,
        color="0.82",
        edgecolor="black",
        linewidth=0.8,
    )
    add_zero_line(ax, axis="x")

    ax.set_xlabel(r"$r$")
    ax.set_ylabel(r"$n$")

    y_max = float(np.ceil(max(counts.max(), 1) / 5.0) * 5.0)
    format_axes(
        ax,
        xlim=(-4, 4),
        ylim=(0, y_max),
        xticks=np.arange(-4, 4.1, 2),
        yticks=np.arange(0, y_max + 0.1, 5),
    )

    validate_figure(fig, ax)
    save_figure(fig, ("demo_" if demo else "") + "fig_residual_histogram", out_dir=PROJECT_ROOT / "figures")
    plt.close(fig)


if __name__ == "__main__":
    main()
