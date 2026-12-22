# -*- coding: utf-8 -*-
"""台账审计器测试。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import claims_audit

LEDGER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ledger", "claims.csv")


class TestClaimsAudit(unittest.TestCase):
    def test_ledger_parses_and_counts(self):
        out = claims_audit.audit_file(LEDGER)
        self.assertEqual(out["n"], 11)
        self.assertEqual(sum(out["counts"].values()), 11)

    def test_missing_key_field_forces_e0(self):
        row = {"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
               "metric": "m", "scope": "s", "value": "", "evidence": "E2",
               "dose_reference": "不适用"}
        r = claims_audit.audit_row(row)
        self.assertEqual(r["grade"], "E0")
        self.assertTrue(any("关键字段缺失" in v for v in r["violations"]))

    def test_dose_claim_without_reference_flagged(self):
        row = {"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
               "metric": "剂量", "scope": "s", "value": "90", "evidence": "E2",
               "dose_reference": ""}
        r = claims_audit.audit_row(row)
        self.assertTrue(any("跨口径不可比" in v for v in r["violations"]))

    def test_dose_claim_with_reference_clean(self):
        row = {"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
               "metric": "剂量", "scope": "s", "value": "70", "evidence": "E2",
               "dose_reference": "vs 传统 CT"}
        r = claims_audit.audit_row(row)
        self.assertEqual(r["violations"], [])

    def test_benchmark_missing_allows_empty_value(self):
        row = {"id": "X", "vendor": "v", "claim": "c", "claim_type": "benchmark_missing",
               "metric": "m", "scope": "s", "value": "", "evidence": "E0",
               "dose_reference": "不适用"}
        r = claims_audit.audit_row(row)
        self.assertEqual(r["grade"], "E0")
        self.assertEqual(r["violations"], [])

    def test_m01_m03_flagged_in_real_ledger(self):
        out = claims_audit.audit_file(LEDGER)
        flagged = {v["id"] for v in out["violations"]}
        self.assertIn("M-01", flagged)
        self.assertIn("M-03", flagged)
        self.assertNotIn("M-04", flagged)


if __name__ == "__main__":
    unittest.main()
