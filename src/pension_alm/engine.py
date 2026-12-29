"""Defined-Benefit (DB) Pension Projected Unit Credit (PUC) Valuation & Stochastic Funding ALM."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class PensionMember:
    """Active DB pension plan participant."""

    age: int
    past_service_years: int
    current_salary: float
    accrual_rate: float = 0.02        # 2% of final salary per year of service
    retirement_age: int = 65
    salary_growth: float = 0.03


@dataclass(frozen=True)
class MemberValuation:
    """PUC Actuarial Accrued Liability (AAL) and Normal Cost (NC) for one member."""

    projected_final_salary: float
    accrued_annual_pension: float
    aal_puc: float
    normal_cost_puc: float


@dataclass(frozen=True)
class PensionALMReport:
    """Plan-level PUC valuation & 20-year stochastic funded-ratio fan simulation."""

    n_members: int
    total_aal: float
    total_normal_cost: float
    initial_assets: float
    initial_funded_ratio_pct: float
    horizon_years: int
    median_funded_ratio_path: list[float]
    p10_funded_ratio_path: list[float]
    p90_funded_ratio_path: list[float]
    prob_underfunded_below_80_pct: float


def value_member_puc(
    m: PensionMember,
    discount_rate: float = 0.048,
    annuity_factor_65: float = 13.5,
) -> MemberValuation:
    """Compute Projected Unit Credit (PUC) Actuarial Accrued Liability & Normal Cost."""
    if m.age >= m.retirement_age:
        raise ValueError("Active member age must be less than retirement_age.")
    yrs_to_ret = m.retirement_age - m.age
    final_sal = m.current_salary * ((1.0 + m.salary_growth) ** yrs_to_ret)
    # Survival & vesting discount factor to age 65 (simplified 0.35%/yr pre-retirement mortality)
    p_surv = math.exp(-0.0035 * yrs_to_ret)
    v_t = (1.0 + discount_rate) ** (-yrs_to_ret)

    accrued_ben = m.accrual_rate * m.past_service_years * final_sal
    incr_ben = m.accrual_rate * final_sal
    aal = accrued_ben * annuity_factor_65 * p_surv * v_t
    nc = incr_ben * annuity_factor_65 * p_surv * v_t

    return MemberValuation(
        projected_final_salary=round(final_sal, 2),
        accrued_annual_pension=round(accrued_ben, 2),
        aal_puc=round(aal, 2),
        normal_cost_puc=round(nc, 2),
    )


def build_sample_plan_roster() -> list[PensionMember]:
    """Realistic Canadian public-sector style DB pension plan roster."""
    return [
        PensionMember(32, 5, 78_000),
        PensionMember(41, 12, 102_000),
        PensionMember(48, 19, 118_000),
        PensionMember(55, 25, 134_000),
        PensionMember(60, 30, 145_000),
    ]


def simulate_pension_funding_alm(
    members: Sequence[PensionMember],
    initial_funded_ratio: float = 0.94,
    discount_rate: float = 0.048,
    equity_weight: float = 0.55,
    horizon_years: int = 20,
    n_sims: int = 400,
    seed: int = 42,
) -> PensionALMReport:
    """Simulate 20-year stochastic DB pension funded ratio (A_t / L_t) under a 60/40-style asset mix."""
    if not members or horizon_years < 1:
        raise ValueError("members must be non-empty and horizon_years >= 1.")

    vals = [value_member_puc(m, discount_rate=discount_rate) for m in members]
    tot_aal = sum(v.aal_puc for v in vals)
    tot_nc = sum(v.normal_cost_puc for v in vals)
    init_assets = tot_aal * initial_funded_ratio

    rng = random.Random(seed)
    bond_w = 1.0 - equity_weight
    paths: list[list[float]] = []
    ever_below_80 = 0

    for _ in range(n_sims):
        a = init_assets
        l = tot_aal
        fr_path = [round((a / l) * 100.0, 2)]
        breached = (a / l) < 0.80

        for _ in range(horizon_years):
            # Stochastic asset return (equity mu=7.5%, sig=16%; bonds mu=4.5%, sig=6%)
            r_eq = rng.gauss(0.075, 0.16)
            r_bd = rng.gauss(0.045, 0.06)
            r_port = equity_weight * r_eq + bond_w * r_bd

            # Liability grows at discount rate + normal cost - 4.5% annual benefit payouts
            benefit_out = l * 0.045
            deficit = max(0.0, l - a)
            # Amortization contribution: normal cost + 10% of any unfunded deficit
            contrib = tot_nc + 0.10 * deficit

            a = max(0.0, a * (1.0 + r_port) + contrib - benefit_out)
            l = max(1.0, l * (1.0 + discount_rate) + tot_nc - benefit_out)
            fr = a / l
            if fr < 0.80:
                breached = True
            fr_path.append(round(fr * 100.0, 2))

        if breached:
            ever_below_80 += 1
        paths.append(fr_path)

    med_p, p10_p, p90_p = [], [], []
    for t in range(horizon_years + 1):
        col = sorted(p[t] for p in paths)
        p10_p.append(col[int(0.10 * n_sims)])
        med_p.append(col[int(0.50 * n_sims)])
        p90_p.append(col[int(0.90 * n_sims)])

    return PensionALMReport(
        n_members=len(members),
        total_aal=round(tot_aal, 2),
        total_normal_cost=round(tot_nc, 2),
        initial_assets=round(init_assets, 2),
        initial_funded_ratio_pct=round(initial_funded_ratio * 100.0, 1),
        horizon_years=horizon_years,
        median_funded_ratio_path=med_p,
        p10_funded_ratio_path=p10_p,
        p90_funded_ratio_path=p90_p,
        prob_underfunded_below_80_pct=round((ever_below_80 / n_sims) * 100.0, 1),
    )
