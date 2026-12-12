"""Multi-panel figure template following the workspace SCI plotting rules."""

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
    save_figure,
    set_sci_style,
    validate_figure,
)


def load_data(demo: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    raw_file = PROJECT_ROOT / "data" / "multi_panel_data.csv"
    processed_dir = PROJECT_ROOT / "data" / ("processed_demo" if demo else "processed")
    processed_dir.mkdir(parents=True, exist_ok=True)

    if raw_file.exists() and not demo:
        data = np.genfromtxt(raw_file, delimiter=",", names=True, ndmin=1)
        x = np.asarray(data["s"], dtype=float)
        y1 = np.asarray(data["sigma_d"], dtype=float)
        y2 = np.asarray(data["epsilon_p"], dtype=float)
        source = raw_file.name
    else:
        if not demo:
            raise FileNotFoundError(f"Missing real data: {raw_file}. Use --demo only for synthetic examples.")
        x = np.linspace(0, 10, 21)
        y1 = 40 + 16 * x + 8 * np.sin(x / 2)
        y2 = 0.05 + 0.025 * x + 0.015 * np.cos(x / 2)
        source = "demo data"

    valid = np.isfinite(x) & np.isfinite(y1) & np.isfinite(y2)
    if not np.any(valid):
        raise ValueError("No finite observations remain after data cleaning.")
    processed = np.column_stack([x[valid], y1[valid], y2[valid]])
    np.savetxt(
        processed_dir / "multi_panel_processed.csv",
        processed,
        delimiter=",",
        header="s,sigma_d,epsilon_p",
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

    fig, axes = plt.subplots(2, 2, figsize=get_figsize(width_cm=9.0, aspect=1.0))
    axes = axes.ravel()

    panel_data = [
        (y1, r"$\sigma_\mathrm{d}$ (kPa)", "(a)"),
        (y2, r"$\varepsilon_\mathrm{p}$ (%)", "(b)"),
        (y1 / np.maximum(y1.max(), 1), r"$r$", "(c)"),
        (y2 / np.maximum(y2.max(), 1), r"$r$", "(d)"),
    ]

    for ax, (y, ylabel, panel_label) in zip(axes, panel_data):
        ax.plot(x, y, color="black", linewidth=1.25, linestyle="-", marker="o", markersize=3.5)
        ax.text(0.04, 0.92, panel_label, transform=ax.transAxes, ha="left", va="top", fontsize=11)
        ax.set_xlabel(r"$s$ (mm)")
        ax.set_ylabel(ylabel)

        y_min = 0 if np.nanmin(y) >= 0 else float(np.floor(np.nanmin(y)))
        if np.nanmax(y) <= 1.2:
            y_max = 1.0
            yticks = np.arange(0, 1.01, 0.25)
        else:
            y_max = float(np.ceil(np.nanmax(y) / 50.0) * 50.0)
            yticks = np.arange(0, y_max + 0.1, 50)

        format_axes(
            ax,
            xlim=(0, 10),
            ylim=(y_min, y_max),
            xticks=np.arange(0, 10.1, 5),
            yticks=yticks,
        )

    fig.subplots_adjust(left=0.12, right=0.98, bottom=0.10, top=0.98, wspace=0.48, hspace=0.55)

    validate_figure(fig, axes, enforce_curve_height=True, height_adjustment_reason="Four panels require a taller canvas")
    save_figure(fig, ("demo_" if demo else "") + "fig_multi_panel", out_dir=PROJECT_ROOT / "figures")
    plt.close(fig)


if __name__ == "__main__":
    main()
