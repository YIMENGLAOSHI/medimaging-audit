# -*- coding: utf-8 -*-
"""medimaging-audit 测量链验证测试（零依赖 unittest）。"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import spectral_ct_bench as bench


class TestSpectrum(unittest.TestCase):
    def test_spectrum_positive(self):
        spec = bench.spectrum(120.0)
        self.assertTrue(all(phi > 0 for _, phi in spec))
        self.assertTrue(all(0 < e <= 120.0 for e, _ in spec))

    def test_mu_decreases_with_energy(self):
        for mat in bench.MATERIALS:
            self.assertGreater(bench.mu(mat, 30.0), bench.mu(mat, 90.0))


class TestMeasurementChain(unittest.TestCase):
    """预注册判据 J1/J1b/J2/J3（docs/审计方法.md，阈值不许事后挪）。"""

    def test_j1_pc_iodine_z_rel_err(self):
        rng = random.Random(20261222)
        errs = []
        for _ in range(10):
            r = bench.measure_roi(rng, "iodine", mode="pc")
            self.assertEqual(r["status"], "OK")
            errs.append(r["z_rel_err"])
        mean = sum(errs) / len(errs)
        self.assertLessEqual(mean, bench.J1_Z_REL_ERR_MAX)

    def test_j1b_pc_three_class_accuracy(self):
        rng = random.Random(7)
        hits, total = 0, 0
        for mat in bench.CLASS_TARGETS:
            for _ in range(10):
                r = bench.measure_roi(rng, mat, mode="pc")
                total += 1
                if r["status"] == "OK" and bench._classify_from_z(r["z_est"]) == mat:
                    hits += 1
        self.assertGreaterEqual(hits / total, bench.J1B_CLASS_ACC_MIN)

    def test_j2_eig_negative_control_unresolved(self):
        """负对照：单能谱能量积分必须不可分（1 方程 2 未知数）。"""
        rng = random.Random(3)
        for _ in range(10):
            r = bench.measure_roi(rng, "iodine", mode="eig")
            self.assertEqual(r["status"], "UNRESOLVED")

    def test_j3_de_iodine_z_rel_err(self):
        rng = random.Random(11)
        errs = []
        for _ in range(10):
            r = bench.measure_roi(rng, "iodine", mode="de")
            self.assertEqual(r["status"], "OK")
            errs.append(r["z_rel_err"])
        mean = sum(errs) / len(errs)
        self.assertLessEqual(mean, bench.J3_Z_REL_ERR_MAX)

    def test_de_weaker_than_pc(self):
        """代际排序 sanity：PC 误差应不大于 DE（同 seed 对照）。"""
        rng1 = random.Random(5)
        rng2 = random.Random(5)
        pc = bench.measure_roi(rng1, "iodine", mode="pc")
        de = bench.measure_roi(rng2, "iodine", mode="de")
        self.assertLessEqual(pc["z_rel_err"], de["z_rel_err"] + 1e-9)


class TestPower(unittest.TestCase):
    def test_power_analysis_monotone(self):
        """功效分析：sigma 越大所需 n 越大（结构性质，不涉阈值）。"""
        p1 = bench.power_analysis(sigma_pct=1.0)
        p2 = bench.power_analysis(sigma_pct=6.0)
        self.assertGreater(p2["n_per_device"], p1["n_per_device"])

    def test_reproducible_same_seed(self):
        a = bench.run_trials(seed=42, trials=5)
        b = bench.run_trials(seed=42, trials=5)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
