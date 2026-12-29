"""Unit tests for DB Pension PUC Valuation & Stochastic ALM Simulator."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from pension_alm import (
    PensionMember,
    build_sample_plan_roster,
    render_pension_report_html,
    simulate_pension_funding_alm,
    value_member_puc,
)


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


if __name__ == "__main__":
    unittest.main()
