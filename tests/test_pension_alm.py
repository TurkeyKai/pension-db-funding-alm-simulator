"""Unit tests for DB Pension PUC Valuation & Stochastic ALM Simulator."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from pension_alm import (
    PensionMember,
    build_sample_plan_roster,
    explain_pension_via_lm_studio,
    render_pension_report_html,
    simulate_pension_funding_alm,
    value_member_puc,
)
from pension_alm.cli import main as cli_main


class TestPensionALM(unittest.TestCase):
    def test_puc_aal_equals_past_service_times_normal_cost(self) -> None:
        m = PensionMember(age=45, past_service_years=15, current_salary=100_000)
        v = value_member_puc(m, discount_rate=0.05)
        self.assertAlmostEqual(v.aal_puc, 15.0 * v.normal_cost_puc, places=1)

    def test_higher_discount_rate_reduces_accrued_liability(self) -> None:
        m = PensionMember(age=40, past_service_years=10, current_salary=90_000)
        low_r = value_member_puc(m, discount_rate=0.035)
        hi_r = value_member_puc(m, discount_rate=0.060)
        self.assertGreater(low_r.aal_puc, hi_r.aal_puc)

    def test_retired_member_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            value_member_puc(PensionMember(age=65, past_service_years=30, current_salary=100_000))

    def test_fan_chart_ordering_p10_le_median_le_p90(self) -> None:
        rep = simulate_pension_funding_alm(build_sample_plan_roster(), horizon_years=15, n_sims=200, seed=7)
        for p10, med, p90 in zip(rep.p10_funded_ratio_path, rep.median_funded_ratio_path, rep.p90_funded_ratio_path):
            self.assertLessEqual(p10, med)
            self.assertLessEqual(med, p90)

    def test_higher_equity_allocation_increases_funded_ratio_dispersion(self) -> None:
        roster = build_sample_plan_roster()
        ldi = simulate_pension_funding_alm(roster, equity_weight=0.15, n_sims=300, seed=42)
        agg = simulate_pension_funding_alm(roster, equity_weight=0.80, n_sims=300, seed=42)
        spread_ldi = ldi.p90_funded_ratio_path[-1] - ldi.p10_funded_ratio_path[-1]
        spread_agg = agg.p90_funded_ratio_path[-1] - agg.p10_funded_ratio_path[-1]
        self.assertGreater(spread_agg, spread_ldi)

    def test_warm_svg_pension_report_generation(self) -> None:
        rep = simulate_pension_funding_alm(build_sample_plan_roster(), n_sims=200, seed=42)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pension.html"
            html = render_pension_report_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)
            self.assertIn("Funded Ratio", html)

    def test_lm_studio_offline_fallback(self) -> None:
        rep = simulate_pension_funding_alm(build_sample_plan_roster(), n_sims=100, seed=42)
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            txt, live = explain_pension_via_lm_studio(rep)
        self.assertFalse(live)
        self.assertIn("Offline Pension ALM Actuary Note", txt)

    def test_lm_studio_live_mock(self) -> None:
        rep = simulate_pension_funding_alm(build_sample_plan_roster(), n_sims=100, seed=42)
        class _R(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return None
        with patch("urllib.request.urlopen", return_value=_R(json.dumps({"choices": [{"message": {"content": "LDI glidepath lowers sub-80% solvency risk."}}]}).encode())):
            txt, live = explain_pension_via_lm_studio(rep)
        self.assertTrue(live)
        self.assertIn("solvency risk", txt)

    def test_cli_with_lm_studio_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pension_cli.html"
            with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
                rc = cli_main(["--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            self.assertIn("Pension ALM Actuary Memo", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
