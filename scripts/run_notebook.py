"""Create and execute notebooks/taiwan_semiconductor_bullwhip.ipynb."""
from __future__ import annotations

from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NB_PATH = ROOT / "notebooks" / "taiwan_semiconductor_bullwhip.ipynb"


def build_notebook() -> Path:
    nb = nbf.v4.new_notebook()
    cells = []
    md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
    code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

    md("""
# Taiwan Semiconductor & Electronics Supply Chain: Bullwhip, Working Capital (DIO/CCC) & Monthly-Revenue Early Warning (2019–2026)

**100% Real Official Public Data:** Every figure in this notebook is computed from official **MOPS IFRS quarterly filings** (`2018-Q4 → 2026-Q3`), **MOPS mandatory monthly revenue (`月營收`)** through `2026-10/11`, **direct TWSE OpenAPI cross-checks**, and **MOEA Department of Statistics** macro indices (`16361`, `16362`, `16367`, `16368`) across **35 flagship TWSE/TPEx companies in 5 supply-chain tiers**.
    """)

    code("""
import json
from pathlib import Path
import duckdb
import pandas as pd
from IPython.display import Image, display

ROOT = Path.cwd() if (Path.cwd() / "reports").exists() else Path.cwd().parent
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "figures"
PROC = ROOT / "data" / "processed"

kpis = json.loads((PROC / "summary_kpis.json").read_text(encoding="utf-8"))
print(f"Universe: {kpis['universe']['total_companies']} companies ({kpis['universe']['physical_inventory_companies']} physical-inventory + 2 pure IP/consignment excluded from DIO: {kpis['universe']['excluded_pure_ip_companies']})")
print(f"Range: {kpis['universe']['quarters_range']} | Monthly revenue through: {kpis['universe']['latest_monthly_rev_ym']}")
pd.DataFrame([kpis["reconciliation"]]).T.rename(columns={0: "Verified Value"})
    """)

    md("""
## 1. Exchange-Grade Reconciliation (MOPS Monthly vs. IFRS Quarterly & TWSE OpenAPI)

Before running any supply-chain analysis, we audit data integrity in DuckDB SQL (`sql/04_reconciliation_and_divergence.sql`) and against **direct TWSE OpenAPI (`t187ap05_L`)**:
- Across **1,085 company-quarters**, the sum of 3 monthly `月營收` reports matches IFRS quarterly `Revenue` with a **median absolute difference of `0.0000%`** (`99.54%` within 1%).
- Across all **30 TWSE-listed firms**, our `2026-10` monthly revenue reconciles with direct TWSE OpenAPI with **`0.0000%` maximum difference**.
    """)

    code("""
con = duckdb.connect(str(PROC / "tw_bullwhip.duckdb"), read_only=True)
display(con.execute("SELECT * FROM vw_mops_vs_ifrs_reconciliation").df())
display(con.execute("SELECT * FROM vw_tier_latest_ccc ORDER BY tier_rank").df())
con.close()
    """)

    md("""
## 2. The Taiwan Bullwhip Across 5 Tiers (2019–2026)

Using the empirical **Bullwhip Ratio = Var(Implied Production YoY) / Var(COGS YoY)** (where `Implied Production = COGS + ΔInventory`), **`30/33` (`90.9%`)** of physical-inventory firms amplify demand swings (`ratio > 1.0`, overall median `1.491`).

**What the tier data does and does not show** (`reports/tables/13_tier_significance_tests.csv`, 6–7 firms per tier):
- **Bullwhip ratio by tier is not significantly different** (Kruskal-Wallis `p = 0.25`; Spearman vs tier rank `ρ = −0.21`, `p = 0.23`) and is not monotonic: tier medians run `2.23 / 1.33 / 1.71 / 1.49 / 1.27` from IC Design to ODM/EMS.
- **The 2022–23 DIO swing is the robust tier pattern.** It falls tier by tier from **`+97.0 days`** (IC Design) to **`+18.5 days`** (ODM/EMS): Spearman `ρ = −0.59`, **`p = 0.0003`**; Kruskal-Wallis `p = 0.005`; Tier 1 vs Tier 5 Mann-Whitney `p = 0.001`.
- The tiers are a product-chain grouping, not a strict material flow: fabless IC designers buy wafers from the foundries in Tier 2, so "Tier 1" is not literally the most upstream node.
    """)

    code("""
display(pd.read_csv(TABLES / "03_tier_bullwhip_ccc_summary.csv"))
display(pd.read_csv(TABLES / "13_tier_significance_tests.csv"))
display(Image(filename=str(FIGURES / "01_bullwhip_by_tier.png")))
    """)

    md("""
## 3. Working-Capital Burden (`CCC = DIO + DSO − DPO`)

In `2026Q3`, **Tier 2 (Foundry & Memory)** carries the heaviest Cash Conversion Cycle (**`103.2 days`** median CCC; component tier medians: `95.6d DIO`, `47.6d DSO`, `34.7d DPO`), whereas **Tier 5 (ODM / EMS)** runs the leanest (**`41.5 days`** median CCC; component medians: `51.2d DIO`, `48.8d DSO`, `64.3d DPO`) to survive on a `5.90%` median gross margin. Latest-quarter CCC differs across tiers (Kruskal-Wallis `p = 0.030`). *(Note: cross-sectional medians are non-additive, so each component is reported as an independent tier median.)*

Tier 2's `66.41%` median gross margin is TSMC's own figure, but it sits in the middle of a tier where three memory makers are at a 2026 DRAM/NAND cycle peak (Nanya `85.7%`, Winbond `70.6%`, Macronix `70.5%`). Treat it as a cycle-peak reading, not a structural margin.
    """)

    code("""
display(pd.read_csv(TABLES / "05_tier_ccc_by_regime.csv"))
display(Image(filename=str(FIGURES / "02_ccc_working_capital_structure.png")))
display(Image(filename=str(FIGURES / "06_firm_ccc_vs_margin_map.png")))
    """)

    md("""
## 4. MOEA Export-Order Lead-Lag Across Tiers

Cross-correlating official **MOEA Electronics + ICT Export Orders YoY** against each tier's median Revenue YoY and DIO YoY change (`−4Q` to `+4Q`) shows how macro order turns propagate through revenue immediately and into inventory ratios with a 1–2 quarter lag.
    """)

    code("""
display(Image(filename=str(FIGURES / "03_moea_tier_lead_lag.png")))
    """)

    md("""
## 5. Does Taiwan's Mandatory Monthly Revenue (`月營收`) Warn of Quarterly DIO Jumps & Margin Drops?

Tested strictly out-of-sample (**Train `2019–2023`**, **Frozen Test `2024-Q1 → 2026-Q3`**, zero look-ahead leakage):
- **Honest verdict on ranking power:** Test AUC ranges `0.538–0.595`, and the firm-cluster bootstrap 95% CI **includes 0.5 for all four tasks** (e.g. pre-filing DIO `0.546`, CI `0.43–0.65`). Monthly revenue alone does not reliably rank firms by risk, partly because intentional restocking during the AI boom *also* raises DIO when monthly revenue is growing.
- **Tail alerts, read with their intervals:** For pre-filing DIO jumps, the logistic model's top-quartile alerts were right **`18/54` times (`33.3%` vs. `16.5%` base, `2.02×` lift; Wilson 95% lower bound `1.35×`)**. The transparent rule (`YoY < 0` & decelerating) reaches `29.7%` (`1.80×`) on the same task and **`15/44` = `34.1%` (`2.06×`, lower bound `1.32×`)** for next-quarter DIO jumps. For the two gross-margin tasks the lift CIs fall below `1.0`, so there is no evidence of a margin signal.
- **Use:** a triage screen 35–65 days before IFRS balance sheets are filed, not a stand-alone forecast (`n = 363`, split by target quarter, zero boundary leakage).
    """)

    code("""
display(pd.read_csv(TABLES / "07_monthly_rev_early_warning_oos.csv"))
display(pd.read_csv(TABLES / "08_monthly_rev_signal_buckets.csv"))
display(Image(filename=str(FIGURES / "04_monthly_rev_early_warning.png")))
    """)

    md("""
## 6. The 2024–2026 AI Divergence (Descriptive, With Robustness Checks)

Comparing firms labelled **AI-Levered** (`n = 16`) vs. **Broad / Mature** (`n = 17`) from `2023 avg → 2026 YTD`:
- Median revenue growth: **`+85.8%`** vs. **`+48.0%`** (Mann-Whitney `p = 0.024`). On a same-season basis (`2023Q1–Q3` vs `2026Q1–Q3`) the gap holds: `+85.6%` vs `+48.5%`, `p = 0.020`. Dropping any one firm leaves `p` between `0.008` and `0.040`.
- **Caveat:** the AI labels were assigned in 2026, when the winners were already known, so this is an ex-post classification, not a pre-registered test. Flipping the label of a single firm pushes `p` above `0.05` in `39%` of cases. The largest grower, Nanya Tech (`+1,083%`), is labelled Broad/Mature because its surge is a memory-cycle rebound.
- Median 2026 DIO: `67.3 days` vs. `75.4 days` (`p = 0.097`, not significant). Gross-margin rebound (`+4.80 pp` vs. `+3.95 pp`, `p = 0.90`) was broad-based.
    """)

    code("""
display(pd.read_csv(TABLES / "10_ai_divergence_firms.csv").head(12))
display(Image(filename=str(FIGURES / "05_ai_divergence_2023_2026.png")))
    """)

    nb["cells"] = cells
    nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, str(NB_PATH))
    return NB_PATH


def execute_notebook(path: Path) -> None:
    nb = nbf.read(str(path), as_version=4)
    client = NotebookClient(nb, timeout=180, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}})
    client.execute()
    nbf.write(nb, str(path))


if __name__ == "__main__":
    p = build_notebook()
    execute_notebook(p)
    print(f"Built and executed {p.relative_to(ROOT)}")
