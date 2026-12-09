# Agent Handoff — Project B (`taiwan-semiconductor-supply-chain-bullwhip`)

**Prepared for:** Claude (Code Review, Git Commit & Push / GitHub Pages Deploy) — ✅ done, see §5–§6
**Prepared by:** Antigravity (`/build-qa` full cycle completed)
**Repository:** `c:\Users\haven\OneDrive\Documents\GitHub\taiwan-semiconductor-supply-chain-bullwhip`
**Git State:** Committed and pushed by Claude on branch `main` (`https://github.com/Haven-Pham/taiwan-semiconductor-supply-chain-bullwhip`).
**Live Dashboard:** `https://haven-pham.github.io/taiwan-semiconductor-supply-chain-bullwhip/`
**Last revised:** 2026-12-09 (Claude, post-release audit of README, notebook and Excel, §7).

---

## 1. Project Summary

A **100% real official public data** Taiwan Semiconductor & Electronics Supply Chain portfolio project covering **35 flagship TWSE/TPEx companies across 5 supply-chain tiers** (`2019Q1–2026Q3`, monthly revenue through `2026-10/11`):

- **Sources (all real, SHA-256 hashed in `data/raw/manifest.json`):**
  - MOPS IFRS Quarterly Balance Sheets (`11,789` rows) & Income Statements (`7,338` rows) + Mandatory Monthly Revenue `月營收` (`3,764` raw / `3,730` active rows) via FinMind public MOPS endpoints.
  - Direct **TWSE OpenAPI** cross-check (`t187ap05_L`, `t187ap07_L_ci`, `t187ap06_L_ci`).
  - Official **MOEA Department of Statistics** open-data CSVs (`16361`, `16362`, `16367`, `16368`).
- **Universe Hygiene:** `30` TWSE + `5` TPEx companies. Two firms without physical product inventory or standard trade payables — `3529` eMemory (pure IP licensing) and `3264` Ardentec (consignment wafer testing) — are cleanly flagged and excluded from DIO/DPO/CCC/bullwhip (`33` physical-inventory firms).

---

## 2. Final Verified Numbers (`data/processed/summary_kpis.json`)

- **Exchange Reconciliation:**
  - MOPS 3-month sum vs. IFRS quarterly `Revenue`: **`1,085`** matched company-quarters, median abs diff = **`0.0000%`**, **`99.54%`** within `1%`.
  - Direct TWSE OpenAPI (`t187ap05_L`, `2026-10`) across all **`30`** TWSE firms: **`0.0000%`** max abs diff.
- **5-Tier Empirical Bullwhip & 2026Q3 Working Capital (`reports/tables/03_tier_bullwhip_ccc_summary.csv`):**
  - `30/33` (`90.9%`) firms have Bullwhip Ratio `> 1.0` (overall median `1.491`).
  - **Tier significance (`reports/tables/13_tier_significance_tests.csv`):** bullwhip ratio does **not** differ significantly by tier (Kruskal-Wallis `p = 0.245`, Spearman vs tier `ρ = −0.21`, `p = 0.233`, non-monotonic). The **2022–23 DIO swing does** (KW `p = 0.005`, Spearman `ρ = −0.59`, `p = 0.0003`, T1 vs T5 `p = 0.001`). 2026Q3 CCC differs across tiers (KW `p = 0.030`).
  - `T1_IC_Design` (`n=6`): median BW `2.228`, balanced tier-agg `2.613`, 2022–23 DIO swing `+97.0d`, 2026Q3 DIO `98.0d`, CCC `83.7d`, GM `44.41%`.
  - `T2_Foundry_Memory` (`n=7`): median BW `1.335`, balanced tier-agg `1.797`, DIO swing `+43.2d`, 2026Q3 DIO `95.6d`, CCC **`103.2d`** (heaviest), GM `66.41%` (TSMC's value; memory peers Nanya/Winbond/Macronix at a 2026 cycle peak of `70–86%`).
  - `T3_OSAT_Equip` (`n=6`): median BW `1.708`, balanced tier-agg `1.694`, DIO swing `+21.8d`, 2026Q3 DIO `55.3d`, CCC `69.7d`, GM `23.06%`.
  - `T4_PCB_Components` (`n=7`): median BW `1.488`, balanced tier-agg `2.024`, DIO swing `+18.5d`, 2026Q3 DIO `61.0d`, CCC `88.3d`, GM `34.08%`.
  - `T5_ODM_EMS_IPC` (`n=7`): median BW `1.269`, balanced tier-agg `1.188`, DIO swing `+18.5d`, 2026Q3 DIO `51.2d`, CCC **`41.5d`** (leanest), GM `5.90%`.
- **Monthly Revenue (`月營收`) Early Warning (Strictly OOS `2024Q1–2026Q3`, `test_n = 363`, zero target-quarter boundary leakage):**
  - All four test AUCs carry a firm-cluster bootstrap 95% CI that **includes 0.5**; precision carries a Wilson 95% CI.
  - `PreFiling_Nowcast_DIO_Jump_10d`: AUC `0.546` [`0.434`, `0.647`], model alerts `18/54` = `33.33%` vs `16.53%` base (`2.02×` lift, 95% low `1.35×`); simple rule `29.73%` (`1.80×`).
  - `PreFiling_Nowcast_GM_Drop_2pp`: AUC `0.595` [`0.450`, `0.728`], model precision `32.14%` vs `23.97%` base (`1.34×`, 95% low `0.89×`).
  - `NextQuarter_Forecast_DIO_Jump_10d`: AUC `0.538` [`0.433`, `0.646`], model `26.98%` (`1.63×`, 95% low `1.06×`); simple rule (`YoY < 0 & decel`) `15/44` = `34.09%` (`2.06×`, 95% low `1.32×`).
  - `NextQuarter_Forecast_GM_Drop_2pp`: AUC `0.573` [`0.445`, `0.691`], model `26.67%` (`1.11×`, 95% low `0.75×`), simple rule `29.55%` (`1.23×`).
- **2024–2026 AI Divergence (`2023 avg → 2026 YTD`):**
  - AI-Levered (`n=16`) median revenue growth **`+85.8%`** vs. Broad/Mature (`n=17`) **`+48.0%`** (Mann-Whitney **`p = 0.024`**).
  - 2026 median DIO `67.3d` vs. `75.4d` (`p = 0.097`); GM rebound `+4.80 pp` vs. `+3.95 pp` (`p = 0.90`).
  - `ai_exposure` labels were assigned **ex post (2026)**, so the test is descriptive. Robustness: same-season (`2023Q1–Q3` vs `2026Q1–Q3`) `+85.6%` vs `+48.5%`, `p = 0.020`; leave-one-out `p` range `0.008–0.040`; a single label flip pushes `p > 0.05` in `39.4%` of cases.

---

## 3. Dual-Stream `/build-qa` Verification Summary

All findings from the independent QA Auditor subagent and live headless Chrome CDP verification were fixed and re-verified to 100% green:

1. **Critical UI crash fixed:** `stock_id` now forced to `str` in `scripts/build_dashboard.py` + defensive `String()` cast in `dashboard/app.js`; inline SVG favicon added (`0` page errors, `0` console errors, `0` failed network requests).
2. **Zero boundary leakage enforced:** `NextQuarter` OOS tasks split strictly by `next_q_end` (`max_train_target_date <= 2023-12-31`, `min_test_target_date >= 2024-01-01`), locked by `test_monthly_revenue_early_warning_zero_boundary_leakage`.
3. **Independent DuckDB SQL verification:** `fact_quarterly_ifrs` loads `2018Q1+` raw IFRS rows (no precomputed `prev_inventory_ntd`); `sql/02_working_capital_ccc.sql` computes all 3 `LAG()` windows independently and matches Python across all `1,085/1,085` rows (`test_duckdb_sql_exact_reconciliation_all_1085_rows`).
4. **Balanced tier-aggregate bullwhip:** Filters to quarters where all tier firms report, preventing `3711` ASE's `2018Q2` formation from distorting `T3` aggregate variance.
5. **Visual, Accessibility & Localization Polish:** Fixed WCAG contrast pills on CCC markers, negative AI bar label placement, CJK font fallback in matplotlib figures, `3264` Ardentec null-payable hygiene (`N/A*`), zh-Hant revenue unit formatting (`億` = `10×` `B`), and compact 7-column OOS table layout.
6. **Excel Benchmark Workbook (`reports/Taiwan_Semiconductor_Bullwhip_Benchmark.xlsx`):** 9 tabs (incl. `Tier_Significance`), `stock_id` stored as text (`@`), `AutoFilter A1:U36`, `14` live formulas on `Executive_Summary` (AI-group revenue growth as `MEDIAN(IF())` array formulas, see §7), and `35` live CCC identity checks (`Firm_Scorecard_35!U2:U36`).

---

## 4. Verification Commands Already Green

- `.venv\Scripts\python.exe -m pytest -v` → **`7 passed`**
- `node --check dashboard\app.js` → exit `0`
- Live Chrome CDP across 6 states (`desktop_light_en`, `desktop_dark_zh`, `desktop_dark_ccc_ai`, `desktop_dark_firms`, `mobile_dark_zh`, `mobile_light_en`) → `pageErrors: 0`, `consoleErrors: 0`, `failedNetwork: 0`, `overflowPx: 0`, interactive filter/search verified (`afterTier: 7`, `afterSearch: 1`, `matchedCell: "2454"`).

---

## 5. Claude Review (2026-12-08)

Claude reviewed the full build before the first commit. Engineering, data reconciliation, determinism and leakage controls were sound; the changes below fixed claims that went beyond the evidence and release blockers.

- **Statistics added to the pipeline:** `compute_tier_significance` (table `13`, `summary_kpis.json → tier_significance`); firm-cluster bootstrap AUC CIs, Wilson precision CIs and hit/alert counts in table `07`; same-season, leave-one-out and label-flip robustness for the AI split (`ai_divergence`). New test `test_uncertainty_and_robustness_reporting`.
- **Narrative corrected** in README, notebook, dashboard, figure titles and this doc: lead with the DIO-swing gradient (bullwhip tier gap is not significant); the `33.3%`/`2.02×` figure belongs to the logistic model, not the negative-deceleration rule (`29.7%`/`1.80×`); "high-lift" replaced by a triage-screen framing with CIs; "pre-specified" AI labels corrected to ex post; tier order described as a product grouping, not literal upstream flow.
- **SQL:** no `ORDER BY` inside views (callers sort); explicit columns instead of `f.*`; `INSERT ... BY NAME` in the warehouse loader.
- **Release:** branch `main` (workflows trigger on `main`); actions upgraded to `checkout@v7`, `setup-python@v7`, `configure-pages@v6`, `upload-pages-artifact@v5`, `deploy-pages@v5`; `requirements.lock` converted from UTF-16 to UTF-8; `requires-python >=3.12`.
- **Data policy:** `data/raw/` and `data/processed/` (including `tw_bullwhip.duckdb`, ~1.8 MB) are committed so the notebook and CI run without network access. Only DuckDB WAL/tmp files are gitignored.

---

## 6. Release & Live Dashboard Verification (2026-12-08 → 2026-12-09)

- **Commits on `main`:** `1e61e64` full build with the §5 review fixes → `9880158` dashboard UI fixes.
- **Workflows:** `Reproducibility check` (`ci.yml`) and `Deploy Benchmark Dashboard` (`pages.yml`) are green on both commits. `pages.yml` only runs when `dashboard/**`, `scripts/build_dashboard.py` or the workflow itself changes, so a docs-only push does not redeploy Pages.
- **Dashboard UI fixes (`9880158`):**
  - Early-warning (OOS) table fits on desktop: the `n` column was dropped (n now sits in the Base header), headers wrap (`#table-ew table.compact th { white-space: normal }`), and AUC/precision CIs sit on a smaller sub-line (`.ci`).
  - Removed a stray `))` and doubled zh-Hant parentheses in the dashboard text.
- **Live checks (headless Chrome via CDP, 2026-12-09):**
  - `dashboard/app.js`, `style.css`, `index.html` and `data.json` served by Pages are byte-identical to `git show HEAD:dashboard/<file>` (compare against `HEAD`, not the CRLF working copy on Windows).
  - Desktop 1440 px EN/light and zh-Hant/dark, mobile 390 px: `0` JS/console/network errors, `0` page overflow, no `undefined`/`NaN`/`null` text, no empty charts, all `35` firm rows and `4` early-warning rows render. On mobile the early-warning table scrolls horizontally inside its own `.table-scroll` box.
  - Interactions: tier filter `T1_IC_Design` → `7` rows; search `2330` → `1` row; `3` regime buttons work.
- **Local checks:** `.venv\Scripts\python.exe -m pytest -q` → `7 passed`.
- **Data policy:** `data/raw/` and `data/processed/` (including `tw_bullwhip.duckdb`) are committed so CI and the notebook run without network access.

---

## 7. Post-Release Audit of README, Notebook & Excel (2026-12-09)

- **Commits:** `281af44` this handoff updated for the release → `73b20c1` README Excel-formula list → `80753fa` Excel medians. CI is green on each. Pages did not redeploy, because none of them touched `dashboard/**`.
- **README:** every figure was checked against `summary_kpis.json` and `reports/tables/07_monthly_rev_early_warning_oos.csv` and matches. This covers the tier table, tier tests, all early-warning AUC/CI/hit counts/lifts, the `1.06×–1.35×` DIO lift lower bounds, the `37–75` alert counts, and AI robustness. The 13 tables, 6 figures, 4 SQL files, 7 tests and all links were also checked. Only the Excel formula list changed (`INDEX`/`MATCH`, then `AVERAGEIF` → `MEDIAN(IF())`).
- **Notebook:** all 7 code cells executed, `0` errors, `0` stderr output, `6` figures embedded.
- **Excel.** The audit opened the workbook in Microsoft Excel 16 and ran a full recalculation, because openpyxl stores no cached results. All 49 formulas evaluate without errors:
  - The `INDEX`/`MATCH` cells return KW `p = 0.2454` and Spearman `p = 0.0003`.
  - `Firm_Scorecard_35!U` returns `33` PASS and `2` N/A (eMemory, Ardentec).
- **Fix (`80753fa`, `scripts/build_excel_report.py`):** `Executive_Summary` rows 18–19 used `AVERAGEIF`. The Nanya `+1,083%` outlier pulls those means to `169%` vs `121%`. They now use `MEDIAN(IF())` and return **`+85.8%`** vs **`+48.0%`**, matching README, notebook and dashboard. The formulas are written as openpyxl `ArrayFormula` (CSE) so that older Excel does not apply implicit intersection. `pytest` → `7 passed`.
