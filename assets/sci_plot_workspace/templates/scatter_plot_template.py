"""Scatter plot template following the workspace SCI plotting rules."""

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
    raw_file = PROJECT_ROOT / "data" / "scatter_plot_data.csv"
    processed_dir = PROJECT_ROOT / "data" / ("processed_demo" if demo else "processed")
    processed_dir.mkdir(parents=True, exist_ok=True)

    if raw_file.exists() and not demo:
        data = np.genfromtxt(raw_file, delimiter=",", names=True, ndmin=1)
        x = np.asarray(data["s"], dtype=float)
        y = np.asarray(data["sigma_d"], dtype=float)
        group = np.asarray(data["group"], dtype=float)
        source = raw_file.name
    else:
        if not demo:
            raise FileNotFoundError(f"Missing real data: {raw_file}. Use --demo only for synthetic examples.")
        rng = np.random.default_rng(42)
        x = np.linspace(0, 10, 30)
        group = np.repeat([1, 2], 15)
        x = np.concatenate([x[:15], x[15:]])
        y = 38 + 17 * x + group * 12 + rng.normal(0, 6, size=x.size)
        source = "demo data"

    valid = np.isfinite(x) & np.isfinite(y) & np.isfinite(group)
    if not np.any(valid):
        raise ValueError("No finite observations remain after data cleaning.")
    processed = np.column_stack([x[valid], y[valid], group[valid]])
    np.savetxt(
        processed_dir / "scatter_plot_processed.csv",
        processed,
        delimiter=",",
        header="s,sigma_d,group",
        comments="",
    )
    print(f"[data] Source: {source}; n={len(x)}; missing/invalid removed={np.count_nonzero(~valid)}")
    return x[valid], y[valid], group[valid]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use synthetic example data, never research results")
    demo = parser.parse_args().demo
    font_name = check_font("Times New Roman", allow_fallback=False)
    set_sci_style(font_name=font_name, font_size=11)

    x, y, group = load_data(demo=demo)

    fig, ax = plt.subplots(figsize=get_figsize(width_cm=9.0, aspect=0.72))
    markers = {1: "o", 2: "s"}
    colors = {1: "black", 2: "0.45"}
    labels = {1: "Group 1", 2: "Group 2"}

    for group_id in sorted(np.unique(group.astype(int))):
        mask = group.astype(int) == group_id
        ax.scatter(
            x[mask],
            y[mask],
            s=18,
            marker=markers.get(group_id, "o"),
            facecolors="white",
            edgecolors=colors.get(group_id, "black"),
            linewidths=0.9,
            label=labels.get(group_id, f"Group {group_id}"),
        )

    ax.set_xlabel(r"$s$ (mm)")
    ax.set_ylabel(r"$\sigma_\mathrm{d}$ (kPa)")

    y_max = float(np.ceil(y.max() / 50.0) * 50.0)
    format_axes(
        ax,
        xlim=(0, 10),
        ylim=(0, y_max),
        xticks=np.arange(0, 10.1, 2),
        yticks=np.arange(0, y_max + 0.1, 50),
    )
    place_legend(ax, frameon=False)

    validate_figure(fig, ax)
    save_figure(fig, ("demo_" if demo else "") + "fig_scatter_plot", out_dir=PROJECT_ROOT / "figures")
    plt.close(fig)


if __name__ == "__main__":
    main()
