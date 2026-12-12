"""Boxplot template following the workspace SCI plotting rules."""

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


def load_data(demo: bool = False) -> tuple[list[np.ndarray], list[int]]:
    raw_file = PROJECT_ROOT / "data" / "boxplot_data.csv"
    processed_dir = PROJECT_ROOT / "data" / ("processed_demo" if demo else "processed")
    processed_dir.mkdir(parents=True, exist_ok=True)

    if raw_file.exists() and not demo:
        data = np.genfromtxt(raw_file, delimiter=",", names=True, ndmin=1)
        group_values = np.asarray(data["p_c"], dtype=float)
        response = np.asarray(data["epsilon_p"], dtype=float)
        source = raw_file.name
    else:
        if not demo:
            raise FileNotFoundError(f"Missing real data: {raw_file}. Use --demo only for synthetic examples.")
        rng = np.random.default_rng(42)
        group_values = np.repeat([100, 200, 300], 24)
        response = np.concatenate(
            [
                rng.normal(0.12, 0.025, 24),
                rng.normal(0.18, 0.030, 24),
                rng.normal(0.25, 0.035, 24),
            ]
        )
        source = "demo data"

    valid = np.isfinite(group_values) & np.isfinite(response)
    if not np.any(valid):
        raise ValueError("No finite observations remain after data cleaning.")
    group_values = group_values[valid]
    response = response[valid]
    groups = sorted(np.unique(group_values).astype(int).tolist())
    data_groups = [response[group_values == item] for item in groups]

    processed = np.column_stack([group_values, response])
    np.savetxt(
        processed_dir / "boxplot_processed.csv",
        processed,
        delimiter=",",
        header="p_c,epsilon_p",
        comments="",
    )
    print(f"[data] Source: {source}; n={len(valid)}; missing/invalid removed={np.count_nonzero(~valid)}")
    return data_groups, groups


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use synthetic example data, never research results")
    demo = parser.parse_args().demo
    font_name = check_font("Times New Roman", allow_fallback=False)
    set_sci_style(font_name=font_name, font_size=11)

    data_groups, groups = load_data(demo=demo)

    fig, ax = plt.subplots(figsize=get_figsize(width_cm=9.0, aspect=0.72))
    ax.boxplot(
        data_groups,
        widths=0.55,
        patch_artist=True,
        boxprops={"facecolor": "0.86", "edgecolor": "black", "linewidth": 0.9},
        medianprops={"color": "black", "linewidth": 1.1},
        whiskerprops={"color": "black", "linewidth": 0.9},
        capprops={"color": "black", "linewidth": 0.9},
        flierprops={
            "marker": "o",
            "markerfacecolor": "white",
            "markeredgecolor": "black",
            "markersize": 3.5,
            "linestyle": "none",
        },
    )

    ax.set_xlabel(r"$p_\mathrm{c}$ (kPa)")
    ax.set_ylabel(r"$\varepsilon_\mathrm{p}$ (%)")
    category_positions = np.arange(1, len(groups) + 1)
    ax.set_xticks(category_positions)
    ax.set_xticklabels([str(item) for item in groups])

    y_max = float(np.ceil(max(max(item) for item in data_groups) / 0.1) * 0.1)
    format_axes(
        ax,
        xlim=(0.5, len(groups) + 0.5),
        ylim=(0, y_max),
        xticks=category_positions,
        yticks=np.arange(0, y_max + 0.001, 0.1),
    )
    labels = []
    for tick in ax.get_xticks():
        if np.any(np.isclose(tick, category_positions)):
            labels.append(str(groups[int(np.where(np.isclose(category_positions, tick))[0][0])]))
        else:
            labels.append("")
    ax.set_xticklabels(labels)

    validate_figure(fig, ax)
    save_figure(fig, ("demo_" if demo else "") + "fig_boxplot", out_dir=PROJECT_ROOT / "figures")
    plt.close(fig)


if __name__ == "__main__":
    main()
