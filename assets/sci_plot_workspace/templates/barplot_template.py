"""Bar plot template following the workspace SCI plotting rules."""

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
    raw_file = PROJECT_ROOT / "data" / "barplot_data.csv"
    processed_dir = PROJECT_ROOT / "data" / ("processed_demo" if demo else "processed")
    processed_dir.mkdir(parents=True, exist_ok=True)

    if raw_file.exists() and not demo:
        data = np.genfromtxt(raw_file, delimiter=",", names=True, ndmin=1)
        pressure = np.asarray(data["p_c"], dtype=float)
        mean_value = np.asarray(data["E_d"], dtype=float)
        error_value = np.asarray(data["sd"], dtype=float)
        source = raw_file.name
    else:
        if not demo:
            raise FileNotFoundError(f"Missing real data: {raw_file}. Use --demo only for synthetic examples.")
        pressure = np.asarray([100, 200, 300], dtype=float)
        mean_value = np.asarray([18.2, 25.4, 31.6], dtype=float)
        error_value = np.asarray([1.6, 1.9, 2.1], dtype=float)
        source = "demo data"

    valid = np.isfinite(pressure) & np.isfinite(mean_value) & np.isfinite(error_value)
    if not np.any(valid):
        raise ValueError("No finite observations remain after data cleaning.")
    processed = np.column_stack([pressure[valid], mean_value[valid], error_value[valid]])
    np.savetxt(
        processed_dir / "barplot_processed.csv",
        processed,
        delimiter=",",
        header="p_c,E_d,sd",
        comments="",
    )
    print(f"[data] Source: {source}; n={len(pressure)}; missing/invalid removed={np.count_nonzero(~valid)}")
    return pressure[valid], mean_value[valid], error_value[valid]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use synthetic example data, never research results")
    demo = parser.parse_args().demo
    font_name = check_font("Times New Roman", allow_fallback=False)
    set_sci_style(font_name=font_name, font_size=11)

    pressure, mean_value, error_value = load_data(demo=demo)
    positions = np.arange(len(pressure))

    fig, ax = plt.subplots(figsize=get_figsize(width_cm=9.0, aspect=0.72))
    ax.bar(
        positions,
        mean_value,
        yerr=error_value,
        width=0.55,
        color="0.82",
        edgecolor="black",
        linewidth=0.9,
        # Uncapped error bars preserve the interval; the shared curve-style
        # validator otherwise treats the two cap artists as separate curves.
        error_kw={"elinewidth": 0.8, "ecolor": "black", "capsize": 0},
    )

    ax.set_xlabel(r"$p_\mathrm{c}$ (kPa)")
    ax.set_ylabel(r"$E_\mathrm{d}$ (MPa)")
    ax.set_xticks(positions)
    ax.set_xticklabels([f"{item:g}" for item in pressure])

    y_max = float(np.ceil((mean_value + error_value).max() / 10.0) * 10.0)
    format_axes(
        ax,
        xlim=(-0.5, len(pressure) - 0.5),
        ylim=(0, y_max),
        xticks=positions,
        yticks=np.arange(0, y_max + 0.1, 10),
    )
    labels = []
    for tick in ax.get_xticks():
        if np.any(np.isclose(tick, positions)):
            labels.append(f"{pressure[int(np.where(np.isclose(positions, tick))[0][0])]:g}")
        else:
            labels.append("")
    ax.set_xticklabels(labels)

    validate_figure(fig, ax)
    save_figure(fig, ("demo_" if demo else "") + "fig_barplot", out_dir=PROJECT_ROOT / "figures")
    plt.close(fig)


if __name__ == "__main__":
    main()
