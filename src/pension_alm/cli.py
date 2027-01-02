"""CLI entrypoint for DB Pension Funding ALM Simulator."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import build_sample_plan_roster, simulate_pension_funding_alm
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_pension_via_lm_studio
from .report import render_pension_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pension-alm", description="Zero-dependency DB Pension PUC & Funding ALM Simulator.")
    parser.add_argument("--funded-ratio", type=float, default=0.94)
    parser.add_argument("--equity-weight", type=float, default=0.55)
    parser.add_argument("--horizon", type=int, default=20)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", default=None)
    args = parser.parse_args(argv)

    rep = simulate_pension_funding_alm(
        build_sample_plan_roster(),
        initial_funded_ratio=args.funded_ratio,
        equity_weight=args.equity_weight,
        horizon_years=args.horizon,
    )
    print(f"=== DB Pension PUC Valuation & {rep.horizon_years}Y ALM ===")
    print(f"AAL=${rep.total_aal:,.0f} | Normal Cost=${rep.total_normal_cost:,.0f} | Start FR={rep.initial_funded_ratio_pct:.1f}%")
    print(f"End FR: P10={rep.p10_funded_ratio_path[-1]:.1f}% | Median={rep.median_funded_ratio_path[-1]:.1f}% | P90={rep.p90_funded_ratio_path[-1]:.1f}% | Prob(<80%)={rep.prob_underfunded_below_80_pct:.1f}%")
    brief, live = (None, False)
    if args.lm_studio:
        brief, live = explain_pension_via_lm_studio(rep, base_url=args.lm_studio_url, model=args.model)
        print(f"\n{brief}")
    if args.report:
        render_pension_report_html(rep, args.report, briefing=brief, used_lm_studio=live)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
