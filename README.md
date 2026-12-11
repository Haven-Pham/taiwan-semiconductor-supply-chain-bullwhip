# Taiwan Semiconductor & Electronics Supply Chain: Bullwhip, Working Capital (CCC) & Monthly-Revenue Early Warning (2019–2026)

[![Reproducibility check](https://github.com/Haven-Pham/taiwan-semiconductor-supply-chain-bullwhip/actions/workflows/ci.yml/badge.svg)](https://github.com/Haven-Pham/taiwan-semiconductor-supply-chain-bullwhip/actions/workflows/ci.yml)
[![Dashboard](https://github.com/Haven-Pham/taiwan-semiconductor-supply-chain-bullwhip/actions/workflows/pages.yml/badge.svg)](https://haven-pham.github.io/taiwan-semiconductor-supply-chain-bullwhip/)
![100% Real Data](https://img.shields.io/badge/data-100%25_real_TWSE%2FMOPS%2FMOEA-0F766E)
![DuckDB SQL](https://img.shields.io/badge/DuckDB-SQL-FFF000?logoColor=black)
![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)

**[Open the interactive benchmark dashboard](https://haven-pham.github.io/taiwan-semiconductor-supply-chain-bullwhip/)** (English / 繁體中文, zero external CDN dependencies) · [繁體中文摘要](#繁體中文摘要)

## Overview

Taiwan sits at the centre of the global electronics supply chain and has a rare reporting rule: every listed and OTC company must disclose **monthly revenue (`月營收`)** by the 10th of the following month — 35 to 65 days before quarterly IFRS balance sheets arrive. This project combines **100% real official public data** (`35` flagship TWSE/TPEx companies across `5` supply-chain tiers, `1,085` company-quarters from `2019Q1` to `2026Q3`, `3,730` monthly revenue filings through `2026-10/11`, and official MOEA export orders and inventory ratios) to measure bullwhip amplification, working-capital power (`CCC = DIO + DSO − DPO`), whether monthly revenue gives a usable early warning of inventory overhangs, and how unevenly the 2024–2026 AI boom has been distributed.

**Data integrity & reconciliation.** Before analysis, all IFRS quarterly revenues are reconciled in DuckDB SQL against the sum of their three monthly `月營收` filings (`median absolute difference = 0.0000%`, `99.54%` within `1%`), and all `30` TWSE-listed firms are cross-checked directly against **TWSE OpenAPI (`t187ap05_L`)** for `2026-10` with **`0.0000%` maximum difference**. Two companies without physical product inventory — pure IP licensor `3529` eMemory and consignment wafer-tester `3264` Ardentec — are flagged and excluded from DIO/bullwhip calculations (`33` physical-inventory firms).

**Summary of results.** `30` of `33` physical-inventory firms (`90.9%`) have empirical bullwhip ratios above `1.0` (median `1.491`), so amplification is near-universal. It does **not**, however, rise cleanly tier by tier: tier medians run `2.23 / 1.33 / 1.71 / 1.49 / 1.27` from IC Design to ODM/EMS, and the gap is not statistically significant (Kruskal-Wallis `p = 0.25`). The robust tier pattern is the **2022–2023 inventory-glut DIO swing**, which falls tier by tier from **`+97.0 days`** in IC Design to **`+18.5 days`** in ODM/EMS (Spearman `ρ = −0.59`, **`p = 0.0003`**). Working capital also differs across tiers (`2026Q3` CCC Kruskal-Wallis `p = 0.030`): **Foundry & Memory** carries a `103.2-day` median CCC, while **ODM/EMS** runs a lean `41.5-day` CCC on `5.9%` gross margins. Tested strictly out-of-sample (`2024Q1–2026Q3`, `n = 363`), monthly revenue alone does **not** reliably rank risk: test AUC is `0.538–0.595` and every bootstrap 95% CI includes `0.5`. Its top-quartile DIO alerts were right `18/54` times (`33.3%` vs. a `16.5%` base rate, `2.02×` lift, 95% lower bound `1.35×`), so it works as a triage screen, not a forecast. Finally, firms labelled **AI-levered** (`n=16`) grew revenue **`+85.8%`** from 2023 to 2026 YTD versus **`+48.0%`** for **broad/mature peers** (`n=17`, Mann-Whitney `p = 0.024`). The labels were assigned in 2026, so this is descriptive: the result survives same-season and leave-one-out checks but is fragile to relabelling a single firm.

![Bullwhip amplification across 5 tiers](reports/figures/01_bullwhip_by_tier.png)

## Business Questions

1. **Bullwhip amplification:** Does the textbook bullwhip hold across Taiwan's 5 electronics tiers (IC Design, Foundry/Memory, OSAT/Equip, PCB/Components, ODM/EMS), and does it differ by tier?
2. **Working-capital power (`CCC`):** Which tier absorbs inventory (`DIO`), which extracts supplier credit (`DPO`), and how did CCC shift across `2019–2021`, `2022–2023`, and `2024–2026`?
3. **MOEA turning points:** How do official MOEA Electronics + ICT export orders lead or lag tier revenue and DIO?
4. **Monthly revenue (`月營收`) early warning:** Tested strictly out-of-sample (`2024–2026`), can mandatory monthly revenue predict quarterly DIO spikes and gross-margin compression before IFRS balance sheets are filed?
5. **AI divergence:** Is the 2024–2026 Taiwan electronics surge broad-based, or concentrated in names labelled AI-levered?
6. **Exchange reconciliation:** Do MOPS monthly revenues, MOPS quarterly IFRS filings, and direct TWSE OpenAPI feeds reconcile cleanly?

## Approach

- **5-Tier Universe (`35` companies, `7` per tier):**
  - *Tier 1 — IC Design:* MediaTek (`2454`), Novatek (`3034`), Realtek (`2379`), Alchip (`3661`), ASPEED (`5274`), eMemory (`3529`, excluded from DIO), Faraday (`3035`).
  - *Tier 2 — Foundry & Memory:* TSMC (`2330`), UMC (`2303`), VIS (`5347`), GlobalWafers (`6488`), Nanya Tech (`2408`), Winbond (`2344`), Macronix (`2337`).
  - *Tier 3 — OSAT & Equip/Tools:* ASE (`3711`), KYEC (`2449`), Powertech (`6239`), Ardentec (`3264`, excluded from DIO), ChipMOS (`8150`), Topoint (`8021`), Marketech (`6196`).
  - *Tier 4 — PCB & Components:* Unimicron (`3037`), Nan Ya PCB (`8046`), Kinsus (`3189`), EMC (`2383`), GCE (`2368`), Yageo (`2327`), Delta (`2308`).
  - *Tier 5 — ODM / EMS / IPC:* Hon Hai (`2317`), Quanta (`2382`), Wistron (`3231`), Wiwynn (`6669`), Inventec (`2356`), Pegatron (`4938`), Advantech (`2395`).
- **Empirical Bullwhip & Working Capital (IFRS average-balance standard):** Implied quarterly production $\text{Prod}_t = \text{COGS}_t + (\text{Inv}_t - \text{Inv}_{t-1})$; firm Bullwhip Ratio $= \text{Var}(\text{Prod YoY}) / \text{Var}(\text{COGS YoY})$. Average-balance `DIO`, `DSO`, `DPO` use `91.25` days/quarter and are recomputed independently in DuckDB SQL (`sql/02_working_capital_ccc.sql` via `LAG()` window functions) and reconciled row-by-row in `pytest`.
- **Tiers are a product grouping, not a strict material flow.** Fabless IC designers (Tier 1) buy wafers from Tier 2 foundries, so tier order is a stylised ladder from chip design to system assembly rather than literal upstream-to-downstream position.
- **Tier significance tests (`reports/tables/13_tier_significance_tests.csv`):** Kruskal-Wallis across the 5 tiers, Spearman rank correlation against tier rank, and a Tier 1 vs Tier 5 Mann-Whitney U for bullwhip ratio, DIO swing, latest DIO and latest CCC. With 6–7 firms per tier these tests have low power.
- **Leakage-free out-of-sample evaluation:** Monthly-revenue early-warning models (L2 logistic regression and a transparent `YoY < 0 & decelerating` rule) are trained solely on `2019Q1–2023Q4` (including outlier clipping and feature scaling fitted on train only) and evaluated on the frozen `2024Q1–2026Q3` window. Test AUC carries a firm-cluster bootstrap 95% CI (2,000 resamples, fixed seed) and alert precision carries a Wilson 95% CI.

## Key Findings

**1. Bullwhip is near-universal but flat across tiers; the 2022–23 inventory swing is what falls tier by tier.**

| Supply Chain Tier | Physical-Inv Firms | Median Bullwhip | Tier-Agg Bullwhip | 2022–23 DIO Swing | 2026Q3 DIO | 2026Q3 CCC | 2026Q3 Gross Margin |
|---|---:|---:|---:|---:|---:|---:|---:|
| **T1: IC Design** | 6 | **2.228** | **2.613** | **+97.0 d** | **98.0 d** | 83.7 d | 44.41% |
| **T2: Foundry & Memory** | 7 | 1.335 | 1.797 | +43.2 d | 95.6 d | **103.2 d** | **66.41%** |
| **T3: OSAT & Equip/Tools** | 6 | 1.708 | 1.694 | +21.8 d | 55.3 d | 69.7 d | 23.06% |
| **T4: PCB & Components** | 7 | 1.488 | 2.024 | +18.5 d | 61.0 d | 88.3 d | 34.08% |
| **T5: ODM / EMS / IPC** | 7 | **1.269** | **1.188** | **+18.5 d** | **51.2 d** | **41.5 d** | **5.90%** |

| Tier test (33 firms) | Kruskal-Wallis p | Spearman ρ vs tier | Spearman p | T1 vs T5 p |
|---|---:|---:|---:|---:|
| Median bullwhip ratio | 0.245 | −0.21 | 0.233 | 0.181 |
| **2022–23 DIO swing** | **0.005** | **−0.59** | **0.0003** | **0.001** |
| 2026Q3 DIO | 0.036 | −0.45 | 0.009 | 0.101 |
| 2026Q3 CCC | 0.030 | −0.34 | 0.052 | 0.445 |

The bullwhip ratio exceeds `1.0` in almost every firm, but the tier medians are not ordered (Tier 3 and Tier 4 sit above Tier 2) and the differences could be chance. What does separate the tiers is how much inventory they absorbed when the 2022–23 glut hit: IC Design's median DIO swing (`+97.0 d`) is about five times ODM/EMS's (`+18.5 d`), with a significant downward gradient across the five tiers. Tier 2's `66.41%` median gross margin is TSMC's own figure, inside a tier where three memory makers are at a 2026 cycle peak (Nanya `85.7%`, Winbond `70.6%`, Macronix `70.5%`), so read it as a cycle-peak value.

![Working capital CCC structure and DIO trajectory](reports/figures/02_ccc_working_capital_structure.png)

**2. Monthly revenue (`月營收`) is a weak, noisy downside screen, not a forecast.** Across the frozen `2024Q1–2026Q3` test window (`n = 363`, split strictly by outcome target quarter so zero `2024Q1` outcomes leak into training), test AUC is `0.546` for pre-filing DIO `+10d` jumps and `0.595` for gross-margin `−2pp` drops, and **all four firm-cluster bootstrap 95% CIs include `0.5`**. Part of the reason is that growing firms deliberately add buffer inventory during booms.

| OOS task | AUC [95% CI] | Model alerts right | Model lift (95% low) | Simple rule (YoY < 0 & decel) |
|---|---:|---:|---:|---:|
| Pre-filing DIO `+10d` | 0.546 [0.43, 0.65] | 18/54 = 33.3% | **2.02× (1.35×)** | 29.7%, 1.80× |
| Pre-filing GM `−2pp` | 0.595 [0.45, 0.73] | 32.1% | 1.34× (0.89×) | 27.0%, 1.13× |
| Next-quarter DIO `+10d` | 0.538 [0.43, 0.65] | 27.0% | 1.63× (1.06×) | **15/44 = 34.1%, 2.06× (1.32×)** |
| Next-quarter GM `−2pp` | 0.573 [0.45, 0.69] | 26.7% | 1.11× (0.75×) | 29.5%, 1.23× |

For both DIO tasks every alert's lift stays above `1×` at the 95% lower bound (`1.06×–1.35×`), so a top-quartile model alert or a "revenue down and decelerating" flag roughly doubles the hit rate, 35–65 days ahead of quarterly balance sheets. The counts are small (`37–75` alerts per task), and there is no evidence of a gross-margin signal.

![Monthly revenue early-warning out-of-sample evaluation](reports/figures/04_monthly_rev_early_warning.png)

**3. Firms labelled AI-levered grew faster (`+85.8%` vs. `+48.0%`, `p = 0.024`), but the test is descriptive.** Between the `2023` average and `2026` YTD, the AI-labelled group outpaced broad/mature peers by `+37.8 pp` in median revenue growth. The gap holds on a same-season basis (`2023Q1–Q3` vs `2026Q1–Q3`: `+85.6%` vs `+48.5%`, `p = 0.020`) and when any single firm is dropped (`p` between `0.008` and `0.040`). Two cautions: the AI labels were assigned in 2026 with the winners already visible, and flipping one firm's label pushes `p` above `0.05` in `39%` of cases. The 2026 DIO gap (`67.3d` vs. `75.4d`, `p = 0.097`) and the gross-margin recovery (`+4.80 pp` vs. `+3.95 pp`, `p = 0.90`) are not significant.

![AI divergence across 33 physical-inventory Taiwan firms](reports/figures/05_ai_divergence_2023_2026.png)

## Recommendations

| Finding | Decision it informs |
|---|---|
| IC Design absorbed a `+97d` DIO swing in the 2022–23 glut vs. `+18.5d` at ODM/EMS (gradient `p = 0.0003`); bullwhip ratios exceed `1.0` almost everywhere | S&OP teams should watch chip-design and foundry inventory days first when a cycle turns, and should not assume any tier is immune to amplification |
| Foundry/Memory CCC (`103.2d`) vs. ODM/EMS (`41.5d`) reflects structural credit asymmetry | Procurement teams at OEMs/ODMs should benchmark supplier DPO/CCC risk before tightening payment terms on capital-intensive Tier-2/3 vendors |
| Monthly revenue gives about `2×` lift on DIO-jump alerts (95% lower bounds `1.06×–1.35×`) but AUC CIs include `0.5` | Use `月營收` contraction + deceleration as a *triage trigger* for analyst review 35–65 days before quarterly filings, not as an automated forecast; do not use it for margin calls |
| AI-labelled revenue (`+85.8%`) outgrew mature peers (`+48.0%`, `p = 0.024`, labels set ex post) | Segment supplier capacity and price negotiations by AI vs. mature-node exposure rather than relying on headline Taiwan export growth, and re-test the split with labels fixed in advance |

## Limitations & Methodology Notes

- **Curated flagship universe (not all 1,800+ TWSE/TPEx firms):** The 35-company sample focuses on liquid, representative tier leaders with complete 2018–2026 IFRS histories; small-cap suppliers may carry higher volatility and tighter liquidity.
- **Bullwhip variance guard & balanced tier panels:** Firm-level bullwhip filters extreme `|YoY| >= 300%` quarters so a single low-base ASIC ramp (notably `3661` Alchip) does not distort variance ratios. Tier-aggregate bullwhip sums COGS and implied production across balanced quarters where every firm in the tier reports (avoiding artificial jumps from `3711` ASE Holding's `2018Q2` formation).
- **Small tiers, low power:** Each tier has 6–7 physical-inventory firms, so tier tests can miss real but modest differences. A non-significant bullwhip gap means the gap is not established, not that it is zero.
- **Ex-post AI classification:** `ai_exposure` labels were set when the project was built (2026). The pipeline therefore reports same-season, leave-one-out and single-label-flip checks (`summary_kpis.json → ai_divergence`) instead of treating `p = 0.024` as a confirmatory test.
- **Non-parametric AI comparison:** Because cyclical DRAM trough-to-peak rebounds create extreme right-tail outliers (e.g., `2408` Nanya Tech `+1,083%` from its 2023 cyclical trough), all cross-group tests report medians and two-sided Mann-Whitney U p-values rather than relying on raw means.
- **No IFRS inventory-subcomponent split in bulk API:** MOPS bulk balance sheets report total `Inventories` rather than raw-material vs. WIP vs. finished-goods splits; DIO therefore reflects total plant-to-warehouse inventory.
- **Consolidated vs. standalone reporting:** Consolidated IFRS filings include overseas subsidiaries (e.g., Hon Hai/Quanta global EMS plants), which is appropriate for global supply-chain benchmarking but differs from Taiwan-only customs statistics.

## Deliverables

- **[Interactive Benchmark Dashboard](https://haven-pham.github.io/taiwan-semiconductor-supply-chain-bullwhip/):** Bilingual EN / 繁體中文 dashboard (zero CDN) with regime CCC selector, 5-tier bullwhip & DIO charts, out-of-sample monthly signal scorecard, AI divergence, and searchable 35-company explorer.
- **[Executed Analysis Notebook](notebooks/taiwan_semiconductor_bullwhip.ipynb):** Full empirical analysis, DuckDB SQL queries, tables, and charts.
- **[Excel Benchmark Workbook](reports/Taiwan_Semiconductor_Bullwhip_Benchmark.xlsx):** 9 tabs (incl. `Tier_Significance`) with live cross-sheet Excel formulas (`COUNTA`, `COUNTIF`, `MEDIAN(IF())`, `MAX`, `MIN`, `INDEX`/`MATCH`, `CCC` identity check) and embedded hero chart.
- **[DuckDB SQL Layer](sql/):** 4 SQL scripts (`01_schema.sql` → `04_reconciliation_and_divergence.sql`) independently verified against Python in `pytest`.
- **[Figures](reports/figures/) and [13 Result Tables](reports/tables/)** (table 13 holds the tier significance tests).

## Reproducing

```bash
pip install -r requirements.txt
python -m pytest -q                     # 7 tests incl. DuckDB SQL, TWSE OpenAPI reconciliation & CI checks

python scripts/download_data.py         # optional: refresh 35-company MOPS + TWSE + MOEA raw data
python scripts/build_pipeline.py        # rebuild DuckDB warehouse & 13 CSV tables
python scripts/generate_figures.py      # 6 figures (300 DPI)
python scripts/run_notebook.py          # rebuild & execute notebook
python scripts/build_excel_report.py    # rebuild Excel Benchmark Workbook
python scripts/build_dashboard.py       # rebuild dashboard/data.json
```

## 繁體中文摘要

本專案以官方公開資料（MOPS 財報與月營收、TWSE OpenAPI、經濟部統計處）分析五個層級共 35 家台灣上市櫃半導體與電子公司（2019Q1–2026Q3）。

- **長鞭效應幾乎普遍，但層級差異不顯著：** 33 家有實體庫存的公司中有 30 家（90.9%）長鞭比率大於 1，各層級中位數差異未達顯著（Kruskal-Wallis p = 0.25）。
- **逐層遞減的是 2022–23 年的庫存擺幅：** IC 設計 DIO 增加 97.0 天，ODM/EMS 僅 18.5 天（Spearman ρ = −0.59，p = 0.0003）。
- **營運資金：** 2026Q3 晶圓代工與記憶體的現金轉換週期中位數最長（103.2 天），ODM/EMS 最短（41.5 天，毛利率 5.9%）。
- **月營收預警（2024–2026 嚴格樣本外）：** AUC 0.538–0.595，信賴區間皆包含 0.5；模型前四分之一警示命中 18/54（33.3%，基準 16.5%，提升 2.02 倍）。適合作為初步篩選，而非預測。
- **AI 分歧：** 被歸為 AI 相關的公司營收成長 +85.8%，成熟同業 +48.0%（p = 0.024）。分類為事後設定，屬描述性結果。
