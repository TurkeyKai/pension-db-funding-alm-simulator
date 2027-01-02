"""Zero-dependency local LM Studio client for DB Pension Funding ALM Simulator."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Tuple

from .engine import PensionALMReport

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"


def _offline_briefing(rep: PensionALMReport) -> str:
    return (
        "Offline Pension ALM Actuary Note (LM Studio not detected):\n"
        f"- Total PUC AAL=${rep.total_aal:,.0f} | Normal Cost=${rep.total_normal_cost:,.0f} | Start FR={rep.initial_funded_ratio_pct:.1f}%.\n"
        f"- End {rep.horizon_years}Y FR: P10={rep.p10_funded_ratio_path[-1]:.1f}%, Median={rep.median_funded_ratio_path[-1]:.1f}%, P90={rep.p90_funded_ratio_path[-1]:.1f}% | Prob(<80%)={rep.prob_underfunded_below_80_pct:.1f}%."
    )


def explain_pension_via_lm_studio(
    rep: PensionALMReport,
    base_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 15.0,
) -> Tuple[str, bool]:
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 300,
            "messages": [
                {"role": "system", "content": "You are a Pension Funding Actuary (FSA/FCIA). Summarize PUC AAL, 20Y funded-ratio fan spread, and <80% solvency risk in 3 crisp bullets."},
                {"role": "user", "content": f"AAL=${rep.total_aal:,.0f}, StartFR={rep.initial_funded_ratio_pct:.1f}%, EndP10={rep.p10_funded_ratio_path[-1]:.1f}%, EndMedian={rep.median_funded_ratio_path[-1]:.1f}%, ProbBelow80={rep.prob_underfunded_below_80_pct:.1f}%"},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(f"{base_url.rstrip('/')}/chat/completions", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return (text or _offline_briefing(rep), True)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return (_offline_briefing(rep), False)
