"""Unit tests for the independent verifier suite."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from quantum_fluctuation_lab import verifier


class TestVerifier(unittest.TestCase):
    def test_quick_suite_passes(self) -> None:
        checks = verifier.run_all(deep=False)
        self.assertGreater(len(checks), 0)
        failed = [c for c in checks if not c.ok]
        self.assertEqual(failed, [], f"Failed checks: {failed}")

    def test_summary_and_report_formatting(self) -> None:
        checks = verifier.verify_single(0.0, 0.0, 0.0)
        text = verifier.summary(checks)
        self.assertIn("independent checks passed", text)
        report = verifier.format_report(checks, deep=False)
        self.assertIn("QUANTUM FLUCTUATION LAB - VERIFICATION REPORT", report)
        self.assertIn("PASS", report)


if __name__ == "__main__":
    unittest.main()
