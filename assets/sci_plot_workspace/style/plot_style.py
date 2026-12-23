"""Unified SCI plotting style for this workspace.

All figure scripts in this project should import this module instead of
setting Matplotlib style values independently.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, Sequence

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import colors as mcolors
from matplotlib import font_manager
from matplotlib.legend import Legend
from matplotlib.ticker import NullLocator, ScalarFormatter
import numpy as np


DEFAULT_WIDTH_CM = 9.0
WIDTH_TOLERANCE_CM = 0.05
WIDTH_RANGE_CM = (
    DEFAULT_WIDTH_CM - WIDTH_TOLERANCE_CM,
    DEFAULT_WIDTH_CM + WIDTH_TOLERANCE_CM,
)
DEFAULT_CURVE_HEIGHT_CM = 5.2
HEIGHT_TOLERANCE_CM = 0.05
DEFAULT_FONT_SIZE = 11
PNG_DPI = 600
FALLBACK_FONTS = ("Tinos", "Liberation Serif", "Nimbus Roman")

MISSING_TNR_MESSAGE = (
    "当前环境未检测到 Times New Roman。是否允许使用 Tinos / Liberation Serif 替代，"
    "或请在本地安装 Times New Roman 后运行？"
)


def _available_font_names() -> dict[str, str]:
    """Return available font names as a lower-case lookup map."""
    fonts = {font.name for font in font_manager.fontManager.ttflist}
    return {name.lower(): name for name in sorted(fonts)}


def check_font(required_font: str = "Times New Roman", allow_fallback: bool = False) -> str:
    """Check whether the required font is installed.

    Parameters
    ----------
    required_font:
        Required font name. The workspace default is Times New Roman.
    allow_fallback:
        If False, missing Times New Roman raises RuntimeError. If True, use the
        first available font among Tinos, Liberation Serif, and Nimbus Roman.

    Returns
    -------
    str
        The exact font name detected and approved for plotting.
    """
    font_lookup = _available_font_names()
    required_key = required_font.lower()

    print(f"[font-check] Detected {len(font_lookup)} font families.")

    if required_key in font_lookup:
        detected = font_lookup[required_key]
        print(f"[font-check] Required font found: {detected}")
        return detected

    print(f"[font-check] Required font not found: {required_font}")

    if not allow_fallback:
        raise RuntimeError(MISSING_TNR_MESSAGE)

    for fallback in FALLBACK_FONTS:
        fallback_key = fallback.lower()
        if fallback_key in font_lookup:
            detected = font_lookup[fallback_key]
            print(f"[font-check] Using approved fallback font: {detected}")
            return detected

    raise RuntimeError(
        "Times New Roman was not detected, and no approved fallback font "
        "(Tinos / Liberation Serif / Nimbus Roman) was detected."
    )


def set_sci_style(
    font_name: str = "Times New Roman",
    font_size: int | float = DEFAULT_FONT_SIZE,
) -> str:
    """Set global Matplotlib style for SCI manuscript figures."""
    detected_font = check_font(font_name, allow_fallback=False)

    style_params: dict[str, object] = {
            "font.family": "serif",
            "font.serif": [detected_font, "Times New Roman", "SimSun"],
            "font.size": font_size,
            "axes.labelsize": font_size,
            "axes.titlesize": font_size,
            "xtick.labelsize": font_size,
            "ytick.labelsize": font_size,
            "legend.fontsize": font_size,
            "axes.linewidth": 0.9,
            "axes.edgecolor": "black",
            "axes.labelcolor": "black",
            "xtick.color": "black",
            "ytick.color": "black",
            "xtick.direction": "in",
            "ytick.direction": "in",
            "xtick.top": False,
            "xtick.bottom": True,
            "ytick.right": False,
            "ytick.left": True,
            "xtick.major.width": 0.8,
            "ytick.major.width": 0.8,
            "xtick.major.size": 3.0,
            "ytick.major.size": 3.0,
            "xtick.minor.visible": False,
            "ytick.minor.visible": False,
            "axes.grid": False,
            "grid.alpha": 0.0,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "figure.dpi": 150,
            "savefig.dpi": PNG_DPI,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "mathtext.fontset": "custom",
            # Matplotlib's native math mode italicizes variables, not digits.
            "mathtext.default": mpl.rcParamsDefault["mathtext.default"],
            "font.style": "normal",
            "mathtext.rm": detected_font,
            "mathtext.it": f"{detected_font}:italic",
            "mathtext.bf": f"{detected_font}:bold",
            "mathtext.sf": detected_font,
            "mathtext.tt": detected_font,
            "mathtext.cal": detected_font,
            "mathtext.fallback": "stix",
            "legend.frameon": False,
            "legend.handlelength": 2.0,
            "legend.borderaxespad": 0.4,
            "axes.unicode_minus": False,
        }
    if "mathtext.bfit" in mpl.rcParams:
        style_params["mathtext.bfit"] = f"{detected_font}:bold:italic"
    mpl.rcParams.update(style_params)
    return detected_font


def get_figsize(
    width_cm: float = DEFAULT_WIDTH_CM,
    height_cm: float | None = None,
    aspect: float | None = None,
) -> tuple[float, float]:
    """Convert centimeters to inches; default to the standard curve height."""
    min_width, max_width = WIDTH_RANGE_CM
    if not min_width <= width_cm <= max_width:
        raise ValueError(
            f"Figure width must be {DEFAULT_WIDTH_CM:.1f} cm "
            f"(tolerance +/-{WIDTH_TOLERANCE_CM:.2f} cm), got {width_cm} cm."
        )

    if height_cm is not None and aspect is not None:
        raise ValueError("Specify either height_cm or aspect, not both.")

    if height_cm is None:
        height_cm = DEFAULT_CURVE_HEIGHT_CM if aspect is None else width_cm * aspect

    return width_cm / 2.54, height_cm / 2.54


def _as_tick_array(ticks: Sequence[float] | np.ndarray | None) -> np.ndarray | None:
    if ticks is None:
        return None
    return np.asarray(list(ticks), dtype=float)


def _uniform_ticks_from_limits(limits: tuple[float, float], count: int = 5) -> np.ndarray:
    start, end = float(limits[0]), float(limits[1])
    if np.isclose(start, end):
        delta = 0.5 if np.isclose(start, 0.0) else abs(start) * 0.05
        start -= delta
        end += delta
    return np.linspace(start, end, count)


def _ensure_endpoint_ticks(ticks: np.ndarray, limits: tuple[float, float]) -> np.ndarray:
    start, end = float(limits[0]), float(limits[1])
    all_ticks = np.concatenate(([start], ticks, [end]))
    rounded = np.round(all_ticks.astype(float), 12)
    _, unique_index = np.unique(rounded, return_index=True)
    ordered = all_ticks[np.sort(unique_index)]
    return ordered


class _ZeroCleanScalarFormatter(ScalarFormatter):
    """Use the normal scalar format except that zero is always rendered as 0."""

    def __call__(self, value: float, pos: int | None = None) -> str:
        if np.isclose(value, 0.0, atol=1e-12, rtol=0.0):
            return "0"
        return super().__call__(value, pos)


def format_axes(
    ax: plt.Axes,
    xlim: tuple[float, float] | None = None,
    ylim: tuple[float, float] | None = None,
    xticks: Sequence[float] | np.ndarray | None = None,
    yticks: Sequence[float] | np.ndarray | None = None,
) -> plt.Axes:
    """Apply SCI axis formatting and enforce visible endpoint ticks."""
    if xlim is not None:
        ax.set_xlim(xlim)
    if ylim is not None:
        ax.set_ylim(ylim)

    xtick_values = _as_tick_array(xticks)
    ytick_values = _as_tick_array(yticks)

    if xtick_values is None:
        xtick_values = _uniform_ticks_from_limits(ax.get_xlim())
    elif xlim is not None:
        xtick_values = _ensure_endpoint_ticks(xtick_values, ax.get_xlim())

    if ytick_values is None:
        ytick_values = _uniform_ticks_from_limits(ax.get_ylim())
    elif ylim is not None:
        ytick_values = _ensure_endpoint_ticks(ytick_values, ax.get_ylim())

    ax.set_xticks(xtick_values)
    ax.set_yticks(ytick_values)
    ax.xaxis.set_major_formatter(_ZeroCleanScalarFormatter())
    ax.yaxis.set_major_formatter(_ZeroCleanScalarFormatter())

    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("black")
        spine.set_linewidth(0.9)

    ax.tick_params(
        axis="both",
        which="major",
        direction="in",
        colors="black",
        width=0.8,
        length=3.0,
        top=False,
        right=False,
        bottom=True,
        left=True,
    )
    ax.tick_params(axis="both", which="minor", bottom=False, top=False, left=False, right=False)

    ax.xaxis.label.set_color("black")
    ax.yaxis.label.set_color("black")
    ax.grid(False)

    ax.minorticks_off()
    ax.xaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_minor_locator(NullLocator())

    return ax


def add_zero_line(ax: plt.Axes, axis: str = "y") -> plt.Line2D:
    """Add a thin dashed reference line at y=0 or x=0."""
    if axis == "y":
        line = ax.axhline(0, color="0.25", linewidth=0.7, linestyle=(0, (3, 3)), zorder=0)
    elif axis == "x":
        line = ax.axvline(0, color="0.25", linewidth=0.7, linestyle=(0, (3, 3)), zorder=0)
    else:
        raise ValueError("axis must be 'x' or 'y'.")

    line.set_gid("sci_zero_line")
    line.set_label("_zero_line")
    return line


def _normalize_axes(ax: plt.Axes | Iterable[plt.Axes]) -> list[plt.Axes]:
    if isinstance(ax, np.ndarray):
        return [item for item in ax.ravel().tolist() if item is not None]
    if isinstance(ax, (list, tuple)):
        axes: list[plt.Axes] = []
        for item in ax:
            axes.extend(_normalize_axes(item))
        return axes
    return [ax]


def _color_is_black(color: object) -> bool:
    try:
        rgba = mcolors.to_rgba(color)
    except ValueError:
        return False
    return np.allclose(rgba[:3], (0.0, 0.0, 0.0), atol=1e-6)


def _axis_has_visible_grid(ax: plt.Axes) -> bool:
    gridlines = list(ax.get_xgridlines()) + list(ax.get_ygridlines())
    return any(line.get_visible() and line.get_linewidth() > 0 and line.get_alpha() != 0 for line in gridlines)


def _forbidden_tick_visibility(ax: plt.Axes) -> tuple[bool, bool, bool]:
    """Return whether top, right, or minor tick marks are visible."""
    top_visible = any(tick.tick2line.get_visible() for tick in ax.xaxis.get_major_ticks())
    right_visible = any(tick.tick2line.get_visible() for tick in ax.yaxis.get_major_ticks())
    minor_visible = any(
        tick.tick1line.get_visible() or tick.tick2line.get_visible()
        for axis in (ax.xaxis, ax.yaxis)
        for tick in axis.get_minor_ticks()
    )
    return top_visible, right_visible, minor_visible


def _zero_tick_labels_are_clean(ax: plt.Axes) -> bool:
    """Reject decimal or negative-zero labels while ignoring categorical text."""
    for axis in (ax.xaxis, ax.yaxis):
        locations = axis.get_majorticklocs()
        labels = axis.get_majorticklabels()
        for location, label in zip(locations, labels, strict=False):
            if not np.isclose(location, 0.0, atol=1e-12, rtol=0.0) or not label.get_visible():
                continue
            text = label.get_text().strip().replace("−", "-")
            math_match = re.fullmatch(r"\$\\mathdefault\{([^{}]+)\}\$", text)
            numeric_text = math_match.group(1) if math_match else text
            try:
                numeric_value = float(numeric_text)
            except ValueError:
                continue
            if np.isclose(numeric_value, 0.0, atol=1e-12, rtol=0.0) and numeric_text != "0":
                return False
    return True


def _ticks_cover_limits(ticks: np.ndarray, limits: tuple[float, float]) -> bool:
    if ticks.size == 0:
        return False
    low, high = sorted((float(limits[0]), float(limits[1])))
    span = max(abs(high - low), 1.0)
    tol = span * 1e-6
    visible_ticks = ticks[(ticks >= low - tol) & (ticks <= high + tol)]
    if visible_ticks.size == 0:
        return False
    has_low = np.any(np.isclose(visible_ticks, low, rtol=1e-6, atol=tol))
    has_high = np.any(np.isclose(visible_ticks, high, rtol=1e-6, atol=tol))
    return bool(has_low and has_high)


def _label_has_valid_variable_unit_format(label: str) -> bool:
    """Accept '$variable$' or '$variable$ (unit)', but never empty/(-) units."""
    variable_only = re.match(r"^\s*\$[^$]+\$\s*$", label)
    variable_with_unit = re.match(r"^\s*\$[^$]+\$\s+\((?!\s*-\s*\))[^()]+\)\s*$", label)
    return bool(variable_only or variable_with_unit)


def _visible_text_sizes(ax: plt.Axes) -> list[float]:
    texts = [ax.xaxis.label, ax.yaxis.label]
    texts.extend(ax.get_xticklabels())
    texts.extend(ax.get_yticklabels())

    for legend in _get_legends(ax):
        texts.extend(legend.get_texts())
        texts.append(legend.get_title())

    sizes: list[float] = []
    for text in texts:
        if text.get_visible() and text.get_text():
            sizes.append(float(text.get_fontsize()))
    return sizes


def _data_lines(ax: plt.Axes) -> list[plt.Line2D]:
    lines: list[plt.Line2D] = []
    for line in ax.lines:
        if line.get_gid() == "sci_zero_line":
            continue
        if not line.get_visible():
            continue
        lines.append(line)
    return lines


def _get_legends(ax: plt.Axes) -> list[Legend]:
    legends: list[Legend] = []
    active = ax.get_legend()
    if active is not None:
        legends.append(active)
    legends.extend(artist for artist in ax.artists if isinstance(artist, Legend))

    unique: list[Legend] = []
    seen: set[int] = set()
    for legend in legends:
        if id(legend) not in seen and legend.get_visible():
            unique.append(legend)
            seen.add(id(legend))
    return unique


def _points_inside_bbox(points: np.ndarray, bbox: mpl.transforms.Bbox) -> int:
    if points.size == 0:
        return 0
    inside = (
        (points[:, 0] >= bbox.x0)
        & (points[:, 0] <= bbox.x1)
        & (points[:, 1] >= bbox.y0)
        & (points[:, 1] <= bbox.y1)
    )
    return int(np.count_nonzero(inside))


def _bbox_overlap_area(first: mpl.transforms.Bbox, second: mpl.transforms.Bbox) -> float:
    width = max(0.0, min(first.x1, second.x1) - max(first.x0, second.x0))
    height = max(0.0, min(first.y1, second.y1) - max(first.y0, second.y0))
    return width * height


def _legend_fits(ax, legend, renderer, others=()):
    """Compare rendered rectangles in display coordinates, including label extents."""
    frame = ax.get_window_extent(renderer)
    box = legend.get_window_extent(renderer)
    if not (frame.contains(*box.min) and frame.contains(*box.max)):
        return False
    area = box.padded(renderer.points_to_pixels(1.0))
    for line in _data_lines(ax):
        path = line.get_transform().transform_path(line.get_path())
        if line.get_linestyle() not in (None, "None", "none", "", " "):
            if path.intersects_bbox(area.padded(renderer.points_to_pixels(line.get_linewidth()/2)), filled=False):
                return False
        if line.get_marker() not in (None, "None", "none", "", " "):
            radius = renderer.points_to_pixels((line.get_markersize()+line.get_markeredgewidth())/2)
            if _points_inside_bbox(path.vertices, area.padded(radius)):
                return False
    for collection in ax.collections:
        if not collection.get_visible():
            continue
        if isinstance(collection, mpl.collections.PathCollection):
            offsets = np.ma.asarray(collection.get_offsets(), dtype=float).filled(np.nan)
            points = collection.get_offset_transform().transform(offsets)
            sizes = collection.get_sizes()
            radius = renderer.points_to_pixels(np.sqrt(max(sizes, default=0))/2)
            if _points_inside_bbox(points, area.padded(radius)):
                return False
        else:
            filled = len(collection.get_facecolors()) > 0
            for path in collection.get_paths():
                if collection.get_transform().transform_path(path).intersects_bbox(area, filled=filled):
                    return False
    for obj in [*ax.patches, *ax.texts, *others]:
        if obj is not legend and obj.get_visible() and _bbox_overlap_area(area, obj.get_window_extent(renderer)):
            return False
    return True


def _enforce_legend_text_style(legend: Legend) -> Legend:
    """Keep legend prose and numbers upright while math variables retain math styling."""
    for text in legend.get_texts():
        text.set_fontstyle("normal")
        text.set_fontweight("normal")
    legend.get_title().set_fontstyle("normal")
    legend.get_title().set_fontweight("normal")
    return legend


def _numbers_are_upright(text) -> bool:
    """Check the actual math glyphs, including subscripts and exponents."""
    from matplotlib.mathtext import MathTextParser

    for line in text.get_text().splitlines():
        if not any(c.isdigit() for c in line):
            continue
        if text.get_parse_math() and mpl.cbook.is_math_text(line) and not text.get_usetex():
            glyphs = MathTextParser("path").parse(line, prop=text.get_fontproperties()).glyphs
            for face, _, code, *_ in glyphs:
                if chr(code).isdigit() and re.search("italic|oblique", face.style_name, re.I):
                    return False
        elif text.get_fontstyle() != "normal":
            return False
    return True


def _number_errors(fig):
    """Visit visible text only, including annotations and custom legend cells."""
    def visible_text(artist):
        if not artist.get_visible():
            return
        if isinstance(artist, mpl.text.Text):
            yield artist
        else:
            for child in artist.get_children():
                yield from visible_text(child)

    return [f"Use upright digits in {text.get_text()!r}. Use math mode for variables "
            r"and \mathrm{...} for numeric parts."
            for text in visible_text(fig) if not _numbers_are_upright(text)]


def _legend_numbers_are_upright(ax: plt.Axes) -> bool:
    return all(_numbers_are_upright(text) for legend in _get_legends(ax)
               for text in legend.findobj(mpl.text.Text) if text.get_visible())


def _legend_case(label, preserve_case):
    """Lowercase prose only. Keep math, units, identifiers and named exceptions."""
    if label in preserve_case:
        return label
    acronyms = {"DEM", "FEM", "FDM", "CFD", "CPT", "SPT"}
    units = {"Pa", "Hz", "N", "J", "W", "V", "K", "A", "L", "Bq", "Gy", "Sv", "Wh", "Nm"}
    words = {"test", "tests", "experiment", "experimental", "simulation", "model",
             "prediction", "measured", "predicted", "data", "group", "case", "fit"}

    def word(match):
        token = match.group()
        if token in preserve_case or token in units or len(token) == 1:
            return token
        if token.upper() in acronyms:
            return token.upper()
        if token.lower() in words or token.istitle():
            return token.lower()
        return token  # Other acronyms and mixed-case symbols such as kPa and MPa.

    parts = re.split(r"((?<!\\)\$(?:\\\$|[^$])*\$)", str(label))
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"[A-Za-z]+", word, parts[i])
    return "".join(parts)


def place_legend(
    ax: plt.Axes,
    handles: Sequence[object] | None = None,
    labels: Sequence[str] | None = None,
    candidate_locs: Sequence[str | tuple[float, float]] | None = None,
    allow_outside: bool = False,
    outside_loc=None,
    outside_bbox_to_anchor=None,
    expand_canvas_for_outside=False,
    outside_pad_inches=None,
    *,
    preferred_loc: str | None = None,
    preserve_case: Sequence[str] = (),
    **legend_kwargs: object,
) -> Legend:
    """Find a clear interior placement. Pass proper names in preserve_case."""
    if "loc" in legend_kwargs:
        if candidate_locs is not None:
            raise ValueError("Use either loc or candidate_locs.")
        candidate_locs = [legend_kwargs.pop("loc")]
    if candidate_locs is not None and not candidate_locs:
        raise ValueError("Provide at least one candidate location.")
    if handles is None or labels is None:
        automatic, names = ax.get_legend_handles_labels()
        if handles is None:
            handles = automatic
        if labels is None:
            labels = names if handles is automatic else [h.get_label() for h in handles]
    if not labels or len(labels) != len(handles):
        raise ValueError("Provide matching handles and non-empty labels.")
    labels = [_legend_case(label, preserve_case) for label in labels]
    if legend_kwargs.get("title"):
        legend_kwargs["title"] = _legend_case(legend_kwargs["title"], preserve_case)
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    others = [item for item in _get_legends(ax) if item is not ax.get_legend()]
    preferred = ("upper right", "upper left", "lower left", "lower right",
                 "center left", "center right", "upper center", "lower center", "center")

    def positions():
        if candidate_locs is not None:
            yield from candidate_locs
            return
        if preferred_loc is not None:
            yield preferred_loc
        yield from (loc for loc in preferred if loc != preferred_loc)
        # Search gaps between named locations using the measured legend size.
        probe = Legend(ax, handles, labels, loc="center", **legend_kwargs)
        size = _enforce_legend_text_style(probe).get_window_extent(renderer)
        frame = ax.get_window_extent(renderer)
        right, top = 1 - size.width / frame.width, 1 - size.height / frame.height
        if min(right, top) >= 0.02:
            for y in np.linspace(top - 0.01, 0.01, 9):
                for x in np.linspace(0.01, right - 0.01, 9):
                    yield (float(x), float(y))

    for location in positions():
        probe = Legend(ax, handles, labels, loc=location, **legend_kwargs)
        if _legend_fits(ax, _enforce_legend_text_style(probe), renderer, others):
            legend = ax.legend(handles, labels, loc=location, **legend_kwargs)
            legend.set_gid("sci_auto_legend")
            _enforce_legend_text_style(legend)
            fig.canvas.draw()
            if _legend_fits(ax, legend, fig.canvas.get_renderer(), others):
                print(f"[legend-placement] inside axes at {location}")
                return legend
            legend.remove()
    raise ValueError("No clear legend position inside the axes. Shorten labels, change ncols or split panels.")


class _LegendRow:
    """A row of method symbols, or the header if cells is None."""

    def __init__(self, cells):
        self.cells = cells


class _RowHandler:
    """Lay out symbols in physical points so the columns survive vector export."""

    def __init__(self, methods, widths, gap, heading_indent):
        self.methods = methods
        self.widths = widths
        self.gap = gap
        self.heading_indent = heading_indent

    def legend_artist(self, legend, row, fontsize, handlebox):
        from matplotlib.text import Text

        transform = handlebox.get_transform()
        x = 0.0
        for index, width in enumerate(self.widths):
            if row.cells is None:
                artist = Text(x + width / 2, 0, self.methods[index], ha="center",
                              va="baseline", fontproperties=legend.prop, transform=transform)
                handlebox.add_artist(artist)
            else:
                handle = row.cells[index]
                handler = Legend.get_legend_handler(legend.get_legend_handler_map(), handle)
                length = min(width, 1.65 * fontsize)
                symbols = handler.create_artists(
                    legend, handle, -(x + (width - length) / 2), 0, length,
                    handlebox.height, fontsize, transform,
                )
                for artist in symbols:
                    handlebox.add_artist(artist)
            x += width + self.gap
        if row.cells is None:
            # Center the parameter heading over the widest value.
            handlebox.width += self.heading_indent
        return handlebox.get_children()[0]


def place_table_legend(
    ax: plt.Axes,
    rows: Sequence[tuple],
    *,
    methods: Sequence[str],
    parameter: str,
    preserve_case: Sequence[str] = (),
    candidate_locs: Sequence[str | tuple[float, float]] | None = None,
) -> Legend:
    """Place a frameless comparison legend. Each row is (*artists, condition_label).

    Pass the actual plot/scatter artists in method order. Use consistent units
    and short single-line labels. The parameter header may use mathtext.
    Pass case-sensitive names in preserve_case, e.g. ("Toyoura",).
    """
    from matplotlib.collections import PathCollection
    from matplotlib.font_manager import FontProperties
    from matplotlib.text import Text

    if isinstance(methods, str) or len(methods) < 2 or not len(rows):
        raise ValueError("Supply at least two method headings and one condition row.")
    if any(len(row) != len(methods) + 1 for row in rows):
        raise ValueError("Each row needs one artist per method, followed by a condition label.")
    labels = [row[-1] for row in rows]
    if any(not isinstance(s, str) or not s.strip() or "\n" in s
           for s in [*methods, parameter, *labels]):
        raise ValueError("Headings and condition labels must be non-empty single-line strings.")
    for row in rows:
        for artist in row[:-1]:
            if not isinstance(artist, (plt.Line2D, PathCollection)) or artist.axes is not ax:
                raise ValueError("Use the corresponding plot or scatter artist from this axes.")

    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    font = FontProperties(size=mpl.rcParams["font.size"], weight="normal", style="normal")
    size = font.get_size_in_points()

    def width(text):
        item = Text(text=text, fontproperties=font)
        item.set_figure(fig)
        return item.get_window_extent(renderer).width / renderer.points_to_pixels(1)

    methods = [_legend_case(name, preserve_case) for name in methods]
    labels = [_legend_case(label, preserve_case) for label in labels]
    parameter = _legend_case(parameter, preserve_case)
    widths = [max(width(name), 1.65 * size) for name in methods]
    gap = 0.33 * size
    indent = max(0, (max(map(width, labels)) - width(parameter)) / 2)
    handler = _RowHandler(methods, widths, gap, indent)
    entries = [_LegendRow(None), *(_LegendRow(row[:-1]) for row in rows)]
    return place_legend(
        ax, entries, [parameter, *labels], candidate_locs=candidate_locs, preferred_loc="upper left",
        preserve_case=preserve_case, handler_map={_LegendRow: handler}, prop=font, frameon=False,
        handlelength=(sum(widths) + gap * (len(widths) - 1)) / size,
        handletextpad=0.24, labelspacing=0.10, borderpad=0.12,
        borderaxespad=0.25, numpoints=1, scatterpoints=1, scatteryoffsets=[0.5],
    )


def _legend_errors(fig):
    """Recheck all visible legends after layout, including manually placed ones."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    legends = [(ax, leg) for ax in fig.axes for leg in _get_legends(ax)]
    legends.extend((None, leg) for leg in fig.legends if leg.get_visible())
    errors = []
    for owner, legend in legends:
        others = [leg for _, leg in legends if leg is not legend]
        axes = [owner] if owner is not None else fig.axes
        if not any(_legend_fits(ax, legend, renderer, others) for ax in axes):
            errors.append("Legend must fit entirely inside the axes without obscuring data, text or other legends.")
    return errors


def _line_styles_are_distinct(ax: plt.Axes) -> bool:
    lines = _data_lines(ax)
    if len(lines) <= 1:
        return True

    style_pairs = []
    for line in lines:
        linestyle = line.get_linestyle()
        marker = line.get_marker()
        marker = "" if marker in (None, "None", "none", " ") else marker
        style_pairs.append((linestyle, marker))

    return len(set(style_pairs)) > 1


def validate_figure(
    fig: plt.Figure,
    ax: plt.Axes | Iterable[plt.Axes],
    *,
    enforce_curve_height: bool = False,
    height_adjustment_reason: str | None = None,
) -> dict[str, object]:
    """Validate key SCI plotting requirements before saving."""
    fig.canvas.draw()
    axes = _normalize_axes(ax)
    errors: list[str] = []
    warnings_list: list[str] = []

    width_cm = fig.get_size_inches()[0] * 2.54
    height_cm = fig.get_size_inches()[1] * 2.54
    uses_standard_curve_height = np.isclose(
        height_cm,
        DEFAULT_CURVE_HEIGHT_CM,
        atol=HEIGHT_TOLERANCE_CM,
        rtol=0.0,
    )
    font_size = float(mpl.rcParams.get("font.size", DEFAULT_FONT_SIZE))
    active_font = mpl.rcParams.get("font.serif", [""])[0]
    effective_height_reason = (height_adjustment_reason or "").strip() or None
    legend_errors = _legend_errors(fig)
    errors.extend(legend_errors)
    number_errors = _number_errors(fig)
    errors.extend(number_errors)

    try:
        detected_font = check_font(active_font, allow_fallback=False)
    except RuntimeError as exc:
        errors.append(str(exc))
        detected_font = active_font

    if not WIDTH_RANGE_CM[0] <= width_cm <= WIDTH_RANGE_CM[1]:
        errors.append(
            f"Figure width is {width_cm:.2f} cm; required width is "
            f"{DEFAULT_WIDTH_CM:.1f} cm (+/-{WIDTH_TOLERANCE_CM:.2f} cm)."
        )

    if enforce_curve_height and not uses_standard_curve_height:
        if not effective_height_reason:
            errors.append(
                f"Curve figure height is {height_cm:.2f} cm; use "
                f"{DEFAULT_CURVE_HEIGHT_CM:.1f} cm or provide height_adjustment_reason."
            )
        else:
            warnings_list.append(
                f"Curve figure height adjusted from {DEFAULT_CURVE_HEIGHT_CM:.1f} cm "
                f"to {height_cm:.2f} cm: {effective_height_reason}"
            )

    if fig._suptitle is not None and fig._suptitle.get_text():
        errors.append("Figure suptitle is not allowed.")

    for index, item in enumerate(axes, start=1):
        prefix = f"Axis {index}"

        if item.get_title():
            errors.append(f"{prefix}: title is not allowed.")

        if _axis_has_visible_grid(item):
            errors.append(f"{prefix}: gridlines are enabled.")

        xlabel = item.get_xlabel()
        ylabel = item.get_ylabel()
        if not xlabel or not ylabel:
            errors.append(f"{prefix}: x/y axis labels must not be empty.")
        else:
            if not _label_has_valid_variable_unit_format(xlabel):
                errors.append(
                    f"{prefix}: x label must use '$variable$' when dimensionless or "
                    f"'$variable$ (unit)' when a unit exists: {xlabel}"
                )
            if not _label_has_valid_variable_unit_format(ylabel):
                errors.append(
                    f"{prefix}: y label must use '$variable$' when dimensionless or "
                    f"'$variable$ (unit)' when a unit exists: {ylabel}"
                )

        xticks = np.asarray(item.get_xticks(), dtype=float)
        yticks = np.asarray(item.get_yticks(), dtype=float)
        if not _ticks_cover_limits(xticks, item.get_xlim()):
            errors.append(f"{prefix}: x-axis endpoints must have major ticks.")
        if not _ticks_cover_limits(yticks, item.get_ylim()):
            errors.append(f"{prefix}: y-axis endpoints must have major ticks.")

        if not _zero_tick_labels_are_clean(item):
            errors.append(f"{prefix}: zero tick labels must be displayed as '0', not a decimal or negative zero.")

        top_ticks, right_ticks, minor_ticks = _forbidden_tick_visibility(item)
        if top_ticks:
            errors.append(f"{prefix}: top major tick marks must be hidden.")
        if right_ticks:
            errors.append(f"{prefix}: right major tick marks must be hidden.")
        if minor_ticks:
            errors.append(f"{prefix}: minor tick marks must be disabled.")

        if not _line_styles_are_distinct(item):
            errors.append(f"{prefix}: multiple curves must differ by linestyle and/or marker, not color alone.")

        for spine_name, spine in item.spines.items():
            if not _color_is_black(spine.get_edgecolor()):
                errors.append(f"{prefix}: {spine_name} spine is not black.")

        if not _color_is_black(item.xaxis.label.get_color()) or not _color_is_black(item.yaxis.label.get_color()):
            errors.append(f"{prefix}: axis label color must be black.")

        tick_colors_ok = all(
            _color_is_black(label.get_color())
            for label in list(item.get_xticklabels()) + list(item.get_yticklabels())
            if label.get_visible()
        )
        if not tick_colors_ok:
            errors.append(f"{prefix}: tick label color must be black.")

        sizes = _visible_text_sizes(item)
        if any(not np.isclose(size, font_size, atol=0.1) for size in sizes):
            errors.append(f"{prefix}: visible font sizes must be {font_size:g} pt.")

    report = {
        "font": detected_font,
        "font_size_pt": font_size,
        "width_cm": width_cm,
        "height_cm": height_cm,
        "standard_curve_height_cm": DEFAULT_CURVE_HEIGHT_CM,
        "uses_standard_curve_height": bool(uses_standard_curve_height),
        "height_adjustment_reason": effective_height_reason,
        "legends_inside_and_clear": not legend_errors,
        "no_title": not any(axis.get_title() for axis in axes) and fig._suptitle is None,
        "no_grid": not any(_axis_has_visible_grid(axis) for axis in axes),
        "major_ticks_left_bottom_only": not any(
            any(_forbidden_tick_visibility(axis)) for axis in axes
        ),
        "zero_ticks_clean": all(_zero_tick_labels_are_clean(axis) for axis in axes),
        "all_numbers_upright": not number_errors,
        "legend_numbers_upright": all(_legend_numbers_are_upright(axis) for axis in axes),
        "errors": errors,
        "warnings": warnings_list,
    }

    print("[sci-figure-check]")
    print(f"  Font: {detected_font}")
    print(f"  Font size: {font_size:g} pt")
    print(f"  Figure width: {width_cm:.2f} cm")
    print(f"  Figure height: {height_cm:.2f} cm")
    if enforce_curve_height:
        print(
            "  Standard curve height: "
            f"{'yes' if uses_standard_curve_height else 'adjusted with reason' if effective_height_reason else 'no'}"
        )
    print(f"  Legends inside axes and clear: {not legend_errors}")
    print(f"  No title: {'yes' if report['no_title'] else 'no'}")
    print(f"  No grid: {'yes' if report['no_grid'] else 'no'}")
    print(
        "  Major ticks on left/bottom only: "
        f"{'yes' if report['major_ticks_left_bottom_only'] else 'no'}"
    )
    print(f"  Zero tick labels use '0': {'yes' if report['zero_ticks_clean'] else 'no'}")
    print(
        "  All numbers upright: "
        f"{'yes' if report['all_numbers_upright'] else 'no'}"
    )
    print(f"  Axis count: {len(axes)}")

    if warnings_list:
        print("  Warnings:")
        for item in warnings_list:
            print(f"    - {item}")

    if errors:
        print("  Result: failed")
        for item in errors:
            print(f"    - {item}")
        raise ValueError("SCI figure validation failed.")

    print("  Result: passed")
    return report


def save_figure(fig: plt.Figure, filename: str, out_dir: str | Path = "figures") -> dict[str, Path]:
    """Save a figure as PNG, PDF, and SVG with SCI output settings."""
    errors = _legend_errors(fig) + _number_errors(fig)
    if errors:
        raise ValueError(errors[0])
    out_root = Path(out_dir)
    base_name = Path(filename).stem

    output_paths = {
        "png": out_root / "png" / f"{base_name}.png",
        "pdf": out_root / "pdf" / f"{base_name}.pdf",
        "svg": out_root / "svg" / f"{base_name}.svg",
    }

    for path in output_paths.values():
        path.parent.mkdir(parents=True, exist_ok=True)

    fig.savefig(output_paths["png"], dpi=PNG_DPI, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_paths["pdf"], bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_paths["svg"], bbox_inches="tight", pad_inches=0.03)

    missing = [suffix for suffix, path in output_paths.items() if not path.exists() or path.stat().st_size == 0]
    if missing:
        raise RuntimeError(f"Failed to create output formats: {', '.join(missing)}")

    print("[sci-save]")
    print(f"  PNG: {output_paths['png']} ({PNG_DPI} dpi)")
    print(f"  PDF: {output_paths['pdf']}")
    print(f"  SVG: {output_paths['svg']}")
    print("  bbox_inches: tight")
    print("  pad_inches: 0.03")

    return output_paths
