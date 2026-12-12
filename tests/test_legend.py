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
from style.plot_style import format_axes, place_legend, save_figure, validate_figure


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


if __name__ == "__main__":
    unittest.main()
