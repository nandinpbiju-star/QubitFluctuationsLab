"""Unit tests for the physics core."""

from __future__ import annotations

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from quantum_fluctuation_lab import physics as phys
from quantum_fluctuation_lab.paths import asset_path


class TestPhysicsCore(unittest.TestCase):
    def test_vacuum_and_thermal_nbar(self) -> None:
        self.assertEqual(phys.vacuum_variance(), 0.5)
        self.assertEqual(phys.thermal_nbar(0.0), 0.0)
        self.assertEqual(phys.thermal_nbar(-1.0), 0.0)
        self.assertEqual(phys.thermal_nbar(1e-4), 0.0)
        self.assertAlmostEqual(phys.thermal_nbar(1.0), 1.0 / np.expm1(1.0), places=12)

    def test_single_mode_vacuum_and_squeezing(self) -> None:
        vac = phys.compute_single(0.0, 0.0, 0.0)
        self.assertEqual(vac["kind"], "vacuum")
        self.assertTrue(vac["unc_ok"])
        self.assertFalse(vac["below"])
        np.testing.assert_allclose(vac["V"], 0.5 * np.eye(2), atol=1e-12)

        sq = phys.compute_single(0.0, 0.8, 0.4)
        self.assertEqual(sq["kind"], "squeezed_vacuum")
        self.assertTrue(sq["unc_ok"])
        self.assertTrue(sq["below"])
        self.assertAlmostEqual(sq["det"], 0.25, places=10)

    def test_entangled_modes_threshold_and_ring_cap(self) -> None:
        ent = phys.compute_entangled(0.8, 0.0, 4)
        self.assertTrue(ent["entangled"])
        self.assertGreater(ent["log_neg"], 0.0)
        self.assertTrue(ent["capped"])
        self.assertGreaterEqual(float(np.linalg.eigvalsh(ent["corr"])[0]), -1e-10)

        sep = phys.compute_entangled(0.2, 1.0, 3)
        self.assertFalse(sep["entangled"])
        self.assertEqual(sep["log_neg"], 0.0)
        self.assertEqual(sep["strength"], 0.0)

    def test_qubit_register_states(self) -> None:
        prod = phys.compute_qubits(3, "Product |0…0⟩")
        self.assertAlmostEqual(prod["entropy"], 0.0, places=12)
        self.assertAlmostEqual(prod["purity"], 1.0, places=12)

        ghz = phys.compute_qubits(3, "GHZ")
        self.assertAlmostEqual(ghz["entropy"], 1.0, places=12)
        self.assertAlmostEqual(ghz["purity"], 0.5, places=12)
        self.assertEqual([ghz["labels"][i] for i in ghz["inds"]], ["000", "111"])

    def test_encoding_and_teleportation(self) -> None:
        enc = phys.compute_encoding(1.5, 0.5, 0.05)
        self.assertEqual(enc["level"], "easy")
        self.assertTrue(0.0 <= enc["bayes_error"] <= 0.5)

        cv_cl = phys.compute_teleport(0.0, 0.0)
        self.assertAlmostEqual(cv_cl["F"], 0.5, places=12)
        self.assertFalse(cv_cl["beats"])

        cv_q = phys.compute_teleport(1.0, 0.0)
        self.assertTrue(cv_q["beats"])

        qb_ok = phys.compute_qtele(0.2)
        self.assertTrue(qb_ok["beats"])
        qb_bad = phys.compute_qtele(0.8)
        self.assertFalse(qb_bad["beats"])

    def test_asset_path_resolution(self) -> None:
        self.assertTrue(os.path.isfile(asset_path("icon.ico")))
        self.assertTrue(os.path.isfile(asset_path("logo.png")))
        self.assertTrue(os.path.isfile(asset_path("logo_small.png")))


if __name__ == "__main__":
    unittest.main()
