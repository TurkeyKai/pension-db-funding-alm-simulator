# Defined-Benefit (DB) Pension PUC Valuation & Funding ALM Simulator

[![CI](https://github.com/TurkeyKai/pension-db-funding-alm-simulator/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/pension-db-funding-alm-simulator/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Pension Actuarial Valuation (Projected Unit Credit) & 20-Year Stochastic Solvency Lab (English + 中文详解)**  
> Built for Canadian pension actuaries (OTPP, CPP, HOOPP, OMERS style DB plans): computes **Projected Unit Credit (PUC)** Actuarial Accrued Liability (`AAL`) & Normal Cost (`NC`), models deficit amortization contributions, compares **LDI (Liability-Driven Investing)** vs equity-heavy allocations across 400 stochastic 20-year paths, and exports warm SVG funded-ratio fan charts.  
> 专为北美待遇确定型（DB）养老金精算打造：零第三方依赖计算 **预计单位贷记法（PUC）精算应计负债（AAL）与正常成本（NC）**，模拟 20 年随机资产负债资助率（Funded Ratio）扇形图与跌破 80% 偿付能力红线的概率。

---

## Quick Start | 快速开始
```bash
PYTHONPATH=src python3 -m pension_alm --funded-ratio 0.94 --equity-weight 0.55 --report docs/sample_pension_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
