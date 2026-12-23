"""Regression checks for placement and the final export guard."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assets/sci_plot_workspace"))
from style.plot_style import format_axes, place_legend, place_table_legend, save_figure, validate_figure


class TestLegend(unittest.TestCase):
    def setUp(self):
        self.fig, self.ax = plt.subplots(figsize=(3.54, 2.05))
        self.ax.set(xlim=(0, 1), ylim=(0, 1))
        self.ax.plot([0, 1], [0, 1], label="A")
        self.addCleanup(plt.close, self.fig)

    def test_chooses_clear_interior_even_with_legacy_options(self):
        size = self.fig.get_size_inches().copy()
        legend = place_legend(self.ax, allow_outside=True)
        box = legend.get_window_extent()
        self.assertTrue(self.ax.bbox.contains(*box.min) and self.ax.bbox.contains(*box.max))
        diagonal = self.ax.transData.transform_path(self.ax.lines[0].get_path())
        self.assertFalse(diagonal.intersects_bbox(box, filled=False))
        np.testing.assert_allclose(self.fig.get_size_inches(), size)

    def test_cannot_fit(self):
        with self.assertRaisesRegex(ValueError, "inside"):
            place_legend(self.ax, labels=["X" * 100])
        self.assertIsNone(self.ax.get_legend())

    def test_dense_data_has_no_outside_fallback(self):
        for y in np.linspace(0, 1, 24):
            self.ax.plot([0, 1], [y, y])
        with self.assertRaisesRegex(ValueError, "inside"):
            place_legend(self.ax, allow_outside=True)
        self.assertIsNone(self.ax.get_legend())

    def test_moved_after_placement(self):
        self.ax.set(xlabel="$x$", ylabel="$y$")
        format_axes(self.ax, xlim=(0, 1), ylim=(0, 1))
        legend = place_legend(self.ax)
        self.assertTrue(validate_figure(self.fig, self.ax)["legends_inside_and_clear"])
        legend.set_bbox_to_anchor((1.5, 1.5))
        with self.assertRaisesRegex(ValueError, "validation failed"):
            validate_figure(self.fig, self.ax)
        with TemporaryDirectory() as dest:
            with self.assertRaisesRegex(ValueError, "inside"):
                save_figure(self.fig, "bad", dest)
            self.assertFalse(list(Path(dest).iterdir()))

    def test_figure_level_legend_outside(self):
        self.fig.legend(loc="upper left", bbox_to_anchor=(1.1, 1))
        with TemporaryDirectory() as dest:
            with self.assertRaisesRegex(ValueError, "inside"):
                save_figure(self.fig, "bad", dest)


class TestTypography(unittest.TestCase):
    def setUp(self):
        from style.plot_style import set_sci_style

        context = matplotlib.rc_context()
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)
        set_sci_style("DejaVu Serif")
        self.fig, self.ax = plt.subplots(figsize=(3.54, 2.05))
        self.addCleanup(plt.close, self.fig)
        self.fig.subplots_adjust(left=0.18, right=0.98)
        self.ax.set(xlabel=r"$x_3$", ylabel=r"$y^{2}$")
        format_axes(self.ax, xlim=(0, 1), ylim=(0, 1))
        self.line, = self.ax.plot([0, 1], [.1, .1], label="Test 1")

    def test_legend_case_and_exceptions(self):
        legend = place_legend(self.ax, title="Results")
        self.assertEqual(legend.get_title().get_text(), "results")
        self.assertEqual(legend.get_texts()[0].get_text(), "test 1")
        self.assertEqual(self.line.get_label(), "Test 1")
        for original, expected in [
            ("TEST DEM", "test DEM"), ("Model 1 kPa", "model 1 kPa"),
            ("Toyoura Sand", "Toyoura sand"), ("Group A", "group A"),
            ("Test 5 Pa", "test 5 Pa"), ("FEM Fit", "FEM fit"),
            (r"$E_{50}$ (MPa)", r"$E_{50}$ (MPa)"),
        ]:
            leg = place_legend(self.ax, labels=[original], preserve_case=("Toyoura",))
            self.assertEqual(leg.get_texts()[0].get_text(), expected)

    def test_table_case_and_upright_glyphs(self):
        from matplotlib.mathtext import MathTextParser

        marker = self.ax.scatter([0.5], [0.1])
        legend = place_table_legend(self.ax, [(marker, self.line, "Case 1")],
                                    methods=("Test", "DEM"), parameter=r"$\sigma_3$")
        cells = [t.get_text() for t in legend.findobj(matplotlib.text.Text)]
        for label in ("test", "DEM", "case 1", r"$\sigma_3$"):
            self.assertIn(label, cells)
        formula = r"$x_3=1.2\times10^{-2}$"
        self.ax.text(0.5, 0.3, formula)
        report = validate_figure(self.fig, self.ax)
        self.assertTrue(report["all_numbers_upright"])
        glyphs = MathTextParser("path").parse(formula).glyphs
        styles = {chr(code): face.style_name.lower() for face, _, code, *_ in glyphs}
        self.assertIn("italic", styles["x"])
        for digit in "0123":
            self.assertNotIn("italic", styles[digit])

    def test_no_slanted_digits_in_export(self):
        note = self.ax.annotate("1.2", (.1, .4))
        tick = self.ax.get_xticklabels()[0]
        with TemporaryDirectory() as dest:
            for text, style in [(note, "italic"), (tick, "oblique"),
                                (self.fig.text(.4, .7, "2"), "italic")]:
                text.set_fontstyle(style)
                with self.assertRaisesRegex(ValueError, "upright digits"):
                    save_figure(self.fig, "bad", dest)
                text.set_fontstyle("normal")
            self.assertFalse(list(Path(dest).iterdir()))


class TestTableLegend(unittest.TestCase):
    def setUp(self):
        self.fig, self.ax = plt.subplots(figsize=(3.54, 2.05))
        self.addCleanup(plt.close, self.fig)
        self.ax.set(xlabel="$x$", ylabel="$y$")
        self.rows = []
        for i, (color, marker, line) in enumerate([("green", "o", "-"), ("blue", "x", "--")]):
            y = 0.1 + i * 0.2
            points = self.ax.scatter([0.2, 0.7], [y, y], color=color, marker=marker)
            model, = self.ax.plot([0, 1], [y, y], color=color, ls=line)
            self.rows.append((points, model, f"{i + 1} kPa"))
        format_axes(self.ax, xlim=(0, 1), ylim=(0, 1))

    def table(self):
        return place_table_legend(self.ax, self.rows, methods=("test", "model"), parameter="$p$")

    def test_table_uses_real_styles_and_one_label_per_row(self):
        legend = self.table()
        self.assertTrue(validate_figure(self.fig, self.ax)["legends_inside_and_clear"])
        box = legend.get_window_extent()
        self.assertLess(box.x0, self.ax.bbox.x0 + 15)
        self.assertGreater(box.y1, self.ax.bbox.y1 - 15)
        self.assertEqual([t.get_text() for t in legend.get_texts()], ["$p$", "1 kPa", "2 kPa"])
        headings = {t.get_text(): t for t in legend.findobj(matplotlib.text.Text)}
        symbols = legend.findobj(matplotlib.collections.PathCollection)
        lines = legend.findobj(plt.Line2D)
        self.assertEqual((len(symbols), len(lines)), (2, 2))
        for (points, model, label), symbol, line in zip(self.rows, symbols, lines):
            self.assertEqual(line.get_linestyle(), model.get_linestyle())
            self.assertEqual(line.get_color(), model.get_color())
            np.testing.assert_allclose(symbol.get_paths()[0].vertices, points.get_paths()[0].vertices)
            x, y = symbol.get_offset_transform().transform(symbol.get_offsets())[0]
            self.assertAlmostEqual(x, headings["test"].get_window_extent().get_points()[:, 0].mean())
            line_box = line.get_window_extent()
            self.assertAlmostEqual(line_box.y0, y)
            self.assertAlmostEqual(line_box.get_points()[:, 0].mean(),
                                   headings["model"].get_window_extent().get_points()[:, 0].mean())
            self.assertTrue(headings[label].get_window_extent().containsy(y))
        # Match the SCI style's editable SVG export without requiring OS fonts in CI.
        with TemporaryDirectory() as output, matplotlib.rc_context({"svg.fonttype": "none"}):
            paths = save_figure(self.fig, "table", output)
            svg = paths["svg"].read_text(encoding="utf-8")
            for value in ("test", "model", "1 kPa", "2 kPa"):
                self.assertEqual(svg.count(">" + value + "</text>"), 1)

    def test_obstruction_moves_the_whole_table(self):
        self.ax.text(0.05, 0.92, "(a)")
        legend = self.table()
        self.assertGreater(legend.get_window_extent().x0, self.ax.texts[0].get_window_extent().x1)
        legend.set_bbox_to_anchor((2, 2))
        with TemporaryDirectory() as output:
            with self.assertRaisesRegex(ValueError, "inside"):
                save_figure(self.fig, "outside", output)
            self.assertFalse(list(Path(output).iterdir()))

    def test_incomplete_row_is_not_silently_mislabelled(self):
        self.rows[1] = self.rows[1][1:]
        with self.assertRaisesRegex(ValueError, "one artist per method"):
            self.table()


if __name__ == "__main__":
    unittest.main()
