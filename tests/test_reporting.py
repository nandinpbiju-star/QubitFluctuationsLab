"""Unit tests for text and HTML report formatting."""

from __future__ import annotations

import datetime
import os
import sys
import unittest

from matplotlib.figure import Figure

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from quantum_fluctuation_lab.gui.reporting import format_html_report, format_text_report


class TestReporting(unittest.TestCase):
    def setUp(self) -> None:
        self.stamp = datetime.datetime(2026, 12, 11, 16, 30, 0)
        self.parts = {
            0: {
                "heading": "Single oscillator mode",
                "params": [("Temperature T", "0.00"), ("Squeezing r", "0.50")],
                "headline": "Squeezed vacuum: one direction is quieter than vacuum.",
                "paras": ["Test explanation paragraph <with> special & characters."],
                "details": "det(V) = 0.250000",
            }
        }

    def test_text_report(self) -> None:
        txt = format_text_report("Single oscillator mode", self.parts, self.stamp)
        self.assertIn("QUANTUM FLUCTUATION LAB", txt)
        self.assertIn("Temperature T: 0.00", txt)
        self.assertIn("det(V) = 0.250000", txt)

    def test_html_report(self) -> None:
        fig = Figure(figsize=(3, 2))
        ax = fig.add_subplot(111)
        ax.plot([0, 1], [0, 1])
        doc = format_html_report("Single oscillator mode", self.parts, fig, self.stamp)
        self.assertIn("<!doctype html>", doc)
        self.assertIn("data:image/png;base64,", doc)
        self.assertIn("&lt;with&gt; special &amp; characters", doc)


if __name__ == "__main__":
    unittest.main()
