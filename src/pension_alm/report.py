"""Warm editorial HTML & inline SVG fan-chart report for DB Pension Funding ALM Simulator."""

from __future__ import annotations

from pathlib import Path

from .engine import PensionALMReport


def render_pension_report_html(
    rep: PensionALMReport,
    output_path: str | Path | None = None,
    briefing: str | None = None,
    used_lm_studio: bool = False,
) -> str:
    """Render warm editorial HTML with 20-year Funded Ratio Stochastic Fan SVG."""
    all_v = rep.p10_funded_ratio_path + rep.p90_funded_ratio_path + [80.0, 100.0]
    lo, hi = max(40.0, min(all_v) - 5.0), max(all_v) + 5.0
    span = max(hi - lo, 1e-6)
    w, h = 860, 220
    pl, pr, pt, pb = 54, 22, 26, 28
    pw, ph = w - pl - pr, h - pt - pb
    n = len(rep.median_funded_ratio_path)

    def sx(i: int) -> float:
        return pl + (i / max(1, n - 1)) * pw

    def sy(v: float) -> float:
        return pt + (1.0 - (v - lo) / span) * ph

    poly_fan = " ".join(
        [f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(rep.p90_funded_ratio_path)]
        + [f"{sx(i):.1f},{sy(v):.1f}" for i, v in reversed(list(enumerate(rep.p10_funded_ratio_path)))]
    )
    med_pts = " ".join(f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(rep.median_funded_ratio_path))
    y100 = sy(100.0)
    y80 = sy(80.0)

    svg = (
        f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;background:#fffdf9;border:1px solid #f0dfd0;border-radius:12px">'
        f'<text x="{pl}" y="18" font-size="13" font-weight="700" fill="#7c2d12">DB Pension Funded Ratio (A_t / L_t %) — Median &amp; 10th–90th Percentile Fan</text>'
        f'<polygon points="{poly_fan}" fill="#fed7aa" opacity="0.65"/>'
        f'<line x1="{pl}" y1="{y100:.1f}" x2="{w - pr}" y2="{y100:.1f}" stroke="#15803d" stroke-dasharray="4 4"/>'
        f'<line x1="{pl}" y1="{y80:.1f}" x2="{w - pr}" y2="{y80:.1f}" stroke="#b91c1c" stroke-dasharray="4 4"/>'
        f'<polyline fill="none" stroke="#c2410c" stroke-width="2.5" points="{med_pts}"/>'
        f'<text x="8" y="{pt + 8}" font-size="10" fill="#8b6b58">{hi:.0f}%</text>'
        f'<text x="8" y="{h - pb}" font-size="10" fill="#8b6b58">{lo:.0f}%</text>'
        f'<text x="{w - pr - 4}" y="{y100 - 4:.1f}" text-anchor="end" font-size="10" fill="#15803d">100% Fully Funded</text>'
        f'<text x="{w - pr - 4}" y="{y80 - 4:.1f}" text-anchor="end" font-size="10" fill="#b91c1c">80% Solvency Trigger</text>'
        "</svg>"
    )

    brief_card = ""
    if briefing:
        src = "Local LM Studio Live" if used_lm_studio else "Offline Deterministic Fallback"
        brief_card = f'<div class="card"><h2 style="margin:0 0 8px;font-size:16px;color:#7c2d12">Pension ALM Actuary Memo ({src})</h2><pre style="white-space:pre-wrap;font-family:inherit;margin:0;font-size:13px;">{briefing}</pre></div>'

    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Defined-Benefit (DB) Pension Funding &amp; ALM Simulator</title>
<style>
body{{margin:0;padding:28px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
background:linear-gradient(155deg,#fdfaf5 0%,#fff4e6 55%,#fae8d0 100%);color:#3d2b1f}}
.wrap{{max-width:960px;margin:0 auto}}.card{{background:#fffcf8;border:1px solid #efd8c2;border-radius:16px;
padding:20px 22px;margin-bottom:18px;box-shadow:0 8px 24px rgba(124,45,18,.06)}}
h1{{margin:0 0 6px;color:#7c2d12;font-size:26px}}.sub{{color:#785a46;font-size:14px;margin:0 0 14px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:12px 14px}}
.kpi .lbl{{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#9a3412}}
.kpi .val{{font-size:20px;font-weight:700;color:#431407;margin-top:4px}}
</style></head><body><div class="wrap">
<div class="card">
  <h1>Defined-Benefit (DB) Pension PUC Valuation &amp; ALM Simulator</h1>
  <p class="sub">{rep.n_members} active members · {rep.horizon_years}Y stochastic funding projection · <b>pension-db-funding-alm-simulator</b></p>
  <div class="kpis">
    <div class="kpi"><div class="lbl">Total PUC Liability (AAL)</div><div class="val">${rep.total_aal:,.0f}</div></div>
    <div class="kpi"><div class="lbl">Annual Normal Cost</div><div class="val">${rep.total_normal_cost:,.0f}</div></div>
    <div class="kpi"><div class="lbl">Start → Median End FR</div><div class="val">{rep.initial_funded_ratio_pct:.1f}% → {rep.median_funded_ratio_path[-1]:.1f}%</div></div>
    <div class="kpi"><div class="lbl">10th Pct Tail End FR</div><div class="val">{rep.p10_funded_ratio_path[-1]:.1f}%</div></div>
    <div class="kpi"><div class="lbl">Prob(Ever &lt; 80% Funded)</div><div class="val">{rep.prob_underfunded_below_80_pct:.1f}%</div></div>
  </div>
</div>
<div class="card">{svg}</div>
{brief_card}
</div></body></html>"""

    if output_path is not None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")
    return html
