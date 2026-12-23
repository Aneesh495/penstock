import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "python"))
from penstock.visualizer import render_ascii_oscilloscope, render_hgl_profile


class OscilloscopeRenderingTest(unittest.TestCase):
    def rows(self, plot):
        return [line.split("|") for line in plot.splitlines() if "|" in line]

    def test_single_column_renders_first_sample(self):
        rows = self.rows(render_ascii_oscilloscope([0, 10], width=1, height=2))
        self.assertEqual([row[1].strip() for row in rows], ["", "#"])

    def test_single_row_renders_all_columns(self):
        rows = self.rows(render_ascii_oscilloscope([0, 10], width=3, height=1))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1].strip(), "###")

    def test_constant_trace_does_not_invent_head_variation(self):
        rows = self.rows(render_ascii_oscilloscope([80, 80], width=3, height=3))
        self.assertEqual([row[0].strip() for row in rows], ["80.0 m"] * 3)
        self.assertEqual([row[1].strip() for row in rows], ["", "###", ""])

    def test_normal_plot_preserves_extrema(self):
        rows = self.rows(render_ascii_oscilloscope([0, 2], width=2, height=3))
        self.assertEqual([row[0].strip() for row in rows], ["2.0 m", "1.0 m", "0.0 m"])
        self.assertEqual([row[1][1:-1] for row in rows], [" #", "  ", "# "])

    def test_hydraulic_profile_rejects_mismatched_nodes_and_heads(self):
        for nodes, heads in ((["A", "B"], [35.0]), (["A"], [35.0, 40.0])):
            with self.subTest(nodes=nodes, heads=heads):
                with self.assertRaisesRegex(ValueError, "node and head counts"):
                    render_hgl_profile(nodes, heads)
        self.assertIn("B", render_hgl_profile(["A", "B"], [35.0, 40.0]))

    def test_nonfinite_values_are_rejected_before_rendering(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            for trace in ([value], [10.0, value], [value, 10.0]):
                with self.subTest(trace=trace), self.assertRaisesRegex(ValueError, "finite"):
                    render_ascii_oscilloscope(trace, width=2, height=2)
            with self.assertRaisesRegex(ValueError, "finite"):
                render_hgl_profile(["A"], [value])

    def test_plot_rejects_invalid_canvas_size(self):
        for width, height in ((0, 2), (2, 0), (-1, 2), (2, -1), (True, 2), (2, 1.5)):
            with self.subTest(width=width, height=height):
                with self.assertRaisesRegex(ValueError, "positive integer"):
                    render_ascii_oscilloscope([1, 2], width=width, height=height)
        self.assertEqual(render_ascii_oscilloscope([], width=2, height=2), "")
