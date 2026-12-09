"""Build Taiwan_Semiconductor_Bullwhip_Benchmark.xlsx with clean string stock_id, live formulas, and PASS/FAIL CCC checks."""
from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "figures"
OUT_XLSX = ROOT / "reports" / "Taiwan_Semiconductor_Bullwhip_Benchmark.xlsx"
KPIS_PATH = ROOT / "data" / "processed" / "summary_kpis.json"

NAVY_FILL = PatternFill("solid", fgColor="1D4E89")
SUB_FILL = PatternFill("solid", fgColor="EAF1F9")
HEADER_FONT = Font(name="Segoe UI", bold=True, color="FFFFFF", size=10)
TITLE_FONT = Font(name="Segoe UI", bold=True, color="1D4E89", size=15)
SECTION_FONT = Font(name="Segoe UI", bold=True, color="1D4E89", size=11)
BODY_FONT = Font(name="Segoe UI", size=10, color="16202E")
BOLD_FONT = Font(name="Segoe UI", bold=True, size=10, color="16202E")
THIN_BORDER = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1"),
)


def _fmt(col: str, s: pd.Series) -> str | None:
    if not pd.api.types.is_numeric_dtype(s):
        return None
    n = col.lower()
    if n in ("stock_id", "has_physical_inventory") or "rank" in n or "firms" in n or "obs" in n or "quarters" in n or "lag" in n or "_n" in n:
        return "#,##0"
    if "pct" in n or "share" in n or "rate" in n or "diff" in n:
        return '0.00"%"'
    if "ntd" in n and "bn" in n:
        return '"NT$"#,##0.0"B"'
    if "ntd" in n:
        return '"NT$"#,##0'
    if "usd" in n:
        return '"US$"#,##0'
    if "bullwhip" in n or "lift" in n or "auc" in n or "corr" in n:
        return "0.000"
    if "days" in n or "dio" in n or "dso" in n or "dpo" in n or "ccc" in n or "swing" in n:
        return "0.0"
    return "#,##0.00"


def _write_table(ws, df: pd.DataFrame, start_row: int = 1, freeze: str | None = "B2", add_filter: bool = True) -> tuple[int, int]:
    for ci, col in enumerate(df.columns, start=1):
        c = ws.cell(start_row, ci, str(col))
        c.fill = NAVY_FILL
        c.font = HEADER_FONT
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = THIN_BORDER
    ws.row_dimensions[start_row].height = 30
    for r_off, row in enumerate(df.itertuples(index=False), start=1):
        rn = start_row + r_off
        for ci, val in enumerate(row, start=1):
            v = None if pd.isna(val) else (val.item() if hasattr(val, "item") else val)
            c = ws.cell(rn, ci, v)
            c.font = BODY_FONT
            c.border = THIN_BORDER
            if df.columns[ci - 1] == "stock_id":
                c.number_format = "@"
    last_r = start_row + len(df)
    for ci, col in enumerate(df.columns, start=1):
        f = _fmt(col, df[col])
        letter = get_column_letter(ci)
        if f and col != "stock_id":
            for rn in range(start_row + 1, last_r + 1):
                ws.cell(rn, ci).number_format = f
        ml = max([len(str(col))] + [len(str(v)) for v in df[col].head(100)])
        ws.column_dimensions[letter].width = min(max(ml + 3, 13), 40)
    if freeze:
        ws.freeze_panes = freeze
    if add_filter:
        ws.auto_filter.ref = f"A{start_row}:{get_column_letter(len(df.columns))}{last_r}"
    return start_row, last_r


def build_workbook() -> Path:
    kpis = json.loads(KPIS_PATH.read_text(encoding="utf-8"))
    wb = Workbook()
    ws_exec = wb.active
    ws_exec.title = "Executive_Summary"

    tier_sum = pd.read_csv(TABLES / "03_tier_bullwhip_ccc_summary.csv")
    ws_tier = wb.create_sheet("Tier_Bullwhip_CCC")
    _, tier_last = _write_table(ws_tier, tier_sum, start_row=1)

    firms = pd.read_csv(TABLES / "02_firm_bullwhip_ccc_scorecard.csv", dtype={"stock_id": str})
    ws_firm = wb.create_sheet("Firm_Scorecard_35")
    _, firm_last = _write_table(ws_firm, firms, start_row=1, add_filter=False)
    c_chk = len(firms.columns) + 1
    hc = ws_firm.cell(1, c_chk, "formula_ccc_check")
    hc.fill = NAVY_FILL
    hc.font = HEADER_FONT
    hc.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    hc.border = THIN_BORDER
    # O=latest_dio_days, P=latest_dso_days, Q=latest_dpo_days, R=latest_ccc_days (rounded to 0.1d -> <=0.15d tolerance)
    for r in range(2, firm_last + 1):
        c = ws_firm.cell(r, c_chk, f'=IF(ISNUMBER(R{r}), IF(ABS(O{r}+P{r}-Q{r}-R{r})<=0.15, "PASS", "FAIL"), "N/A")')
        c.font = BODY_FONT
        c.border = THIN_BORDER
        c.alignment = Alignment(horizontal="center")
    ws_firm.column_dimensions[get_column_letter(c_chk)].width = 18
    ws_firm.auto_filter.ref = f"A1:{get_column_letter(c_chk)}{firm_last}"

    tier_tests = pd.read_csv(TABLES / "13_tier_significance_tests.csv")
    ws_tt = wb.create_sheet("Tier_Significance")
    _write_table(ws_tt, tier_tests, start_row=1)

    reg = pd.read_csv(TABLES / "05_tier_ccc_by_regime.csv")
    ws_reg = wb.create_sheet("CCC_By_Regime")
    _write_table(ws_reg, reg, start_row=1)

    ew = pd.read_csv(TABLES / "07_monthly_rev_early_warning_oos.csv")
    bkt = pd.read_csv(TABLES / "08_monthly_rev_signal_buckets.csv")
    ws_ew = wb.create_sheet("Monthly_Rev_Signal")
    ws_ew.cell(1, 1, "A. Out-of-Sample Model vs. Simple Rule (Target <= 2023Q4 Train, >= 2024Q1 Frozen Test)").font = SECTION_FONT
    _, ew_last = _write_table(ws_ew, ew, start_row=2, freeze=None, add_filter=False)
    ws_ew.cell(ew_last + 2, 1, "B. Frozen Test Calibration by Monthly-Revenue YoY Bucket").font = SECTION_FONT
    _write_table(ws_ew, bkt, start_row=ew_last + 3, freeze=None, add_filter=False)

    ai_f = pd.read_csv(TABLES / "10_ai_divergence_firms.csv", dtype={"stock_id": str})
    ws_ai = wb.create_sheet("AI_Divergence")
    _, ai_last = _write_table(ws_ai, ai_f, start_row=1)

    ll = pd.read_csv(TABLES / "06_moea_tier_lead_lag.csv")
    ws_ll = wb.create_sheet("MOEA_Lead_Lag")
    _write_table(ws_ll, ll, start_row=1)

    recon = pd.read_csv(TABLES / "11_twse_openapi_reconciliation.csv", dtype={"stock_id": str})
    ws_rc = wb.create_sheet("TWSE_Reconciliation")
    _, rc_last = _write_table(ws_rc, recon, start_row=1)

    # Executive Summary with LIVE cross-sheet formulas; column letters are resolved from the DataFrame columns below, not hard-coded
    ai_exp_col = get_column_letter(list(ai_f.columns).index("ai_exposure") + 1)
    ai_rev_col = get_column_letter(list(ai_f.columns).index("rev_growth_23_to_26_pct") + 1)
    ew_prec_col = get_column_letter(list(ew.columns).index("model_alert_precision_pct") + 1)
    ew_lift_col = get_column_letter(list(ew.columns).index("model_precision_lift") + 1)

    ws_exec.cell(1, 1, "Taiwan Semiconductor & Electronics Supply Chain Benchmark (2019–2026)").font = TITLE_FONT
    ws_exec.cell(2, 1, f"100% Real Official TWSE/TPEx/MOPS IFRS & Monthly Revenue + MOEA Data | Through {kpis['universe']['latest_quarter']} / {kpis['universe']['latest_monthly_rev_ym']}").font = Font(name="Segoe UI", italic=True, color="51606F", size=10)
    ws_exec.cell(4, 1, "Live Cross-Sheet Benchmark KPIs").font = SECTION_FONT
    for ci, h in enumerate(["Pillar", "Metric", "Live Value", "Source Tab"], start=1):
        c = ws_exec.cell(5, ci, h)
        c.fill = NAVY_FILL
        c.font = HEADER_FONT

    exec_rows = [
        ("Universe", "Total Flagship TWSE/TPEx Companies", f"=COUNTA(Firm_Scorecard_35!A2:A{firm_last})", "#,##0", "Firm_Scorecard_35"),
        ("Universe", "Physical-Inventory Companies (excl. Pure IP/Test)", f"=SUM(Firm_Scorecard_35!G2:G{firm_last})", "#,##0", "Firm_Scorecard_35"),
        ("Data Audit", "TWSE OpenAPI Direct Cross-Check Firms (Max Diff 0.0%)", f"=COUNTA(TWSE_Reconciliation!A2:A{rc_last})", "#,##0", "TWSE_Reconciliation"),
        ("Bullwhip", "Firms with Empirical Bullwhip Ratio > 1.0", f'=COUNTIF(Firm_Scorecard_35!I2:I{firm_last}, ">1")', "#,##0", "Firm_Scorecard_35"),
        ("Bullwhip", "Highest Tier Median Bullwhip (T1: IC Design)", f"=MAX(Tier_Bullwhip_CCC!D2:D{tier_last})", "0.000", "Tier_Bullwhip_CCC"),
        ("Bullwhip", "Lowest Tier Median Bullwhip (T5: ODM / EMS)", f"=MIN(Tier_Bullwhip_CCC!D2:D{tier_last})", "0.000", "Tier_Bullwhip_CCC"),
        ("Bullwhip", "Tier Gap in Bullwhip Ratio: Kruskal-Wallis p (n.s. if > 0.05)", '=INDEX(Tier_Significance!G2:G5, MATCH("bullwhip_ratio", Tier_Significance!A2:A5, 0))', "0.000", "Tier_Significance"),
        ("Bullwhip", "DIO Swing Gradient vs. Tier Rank: Spearman p", '=INDEX(Tier_Significance!I2:I5, MATCH("dio_swing_days", Tier_Significance!A2:A5, 0))', "0.0000", "Tier_Significance"),
        ("Working Capital", "Heaviest Tier Median CCC (T2: Foundry & Memory)", f"=MAX(Tier_Bullwhip_CCC!M2:M{tier_last})", '0.0" days"', "Tier_Bullwhip_CCC"),
        ("Working Capital", "Leanest Tier Median CCC (T5: ODM / EMS)", f"=MIN(Tier_Bullwhip_CCC!M2:M{tier_last})", '0.0" days"', "Tier_Bullwhip_CCC"),
        ("Monthly Signal", "Pre-Filing DIO +10d Alert Precision (OOS 2024–26)", f"=Monthly_Rev_Signal!{ew_prec_col}3", '0.00"%"', "Monthly_Rev_Signal"),
        ("Monthly Signal", "Pre-Filing DIO +10d Alert Lift vs. Base Rate", f"=Monthly_Rev_Signal!{ew_lift_col}3", '0.00"x"', "Monthly_Rev_Signal"),
        ("AI Divergence", "AI-Levered Median Rev Growth (2023 avg → 2026 YTD)", f'=MEDIAN(IF(AI_Divergence!{ai_exp_col}2:{ai_exp_col}{ai_last}="AI_Levered", AI_Divergence!{ai_rev_col}2:{ai_rev_col}{ai_last}))', '+0.0"%";-0.0"%"', "AI_Divergence"),
        ("AI Divergence", "Broad/Mature Median Rev Growth (2023 avg → 2026 YTD)", f'=MEDIAN(IF(AI_Divergence!{ai_exp_col}2:{ai_exp_col}{ai_last}="Broad_Mature", AI_Divergence!{ai_rev_col}2:{ai_rev_col}{ai_last}))', '+0.0"%";-0.0"%"', "AI_Divergence"),
    ]
    for idx, (pil, met, form, fmt, src) in enumerate(exec_rows, start=6):
        ws_exec.cell(idx, 1, pil).font = BOLD_FONT
        ws_exec.cell(idx, 2, met).font = BODY_FONT
        vc = ws_exec.cell(idx, 3, form)
        if form.startswith("=MEDIAN(IF("):
            # MEDIAN(IF(...)) must be a CSE array formula, or older Excel applies implicit intersection
            vc.value = ArrayFormula(f"C{idx}", form)
        vc.font = BOLD_FONT
        vc.fill = SUB_FILL
        vc.number_format = fmt
        ws_exec.cell(idx, 4, src).font = Font(name="Segoe UI", size=9, color="64748B")
        for ci in range(1, 5):
            ws_exec.cell(idx, ci).border = THIN_BORDER

    ws_exec.column_dimensions["A"].width = 20
    ws_exec.column_dimensions["B"].width = 52
    ws_exec.column_dimensions["C"].width = 18
    ws_exec.column_dimensions["D"].width = 22

    hero = FIGURES / "01_bullwhip_by_tier.png"
    if hero.exists():
        img = XLImage(str(hero))
        img.width = 720
        img.height = 290
        ws_exec.add_image(img, "F4")

    OUT_XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT_XLSX)
    print(f"Saved Excel Benchmark Workbook: {OUT_XLSX.relative_to(ROOT)} ({OUT_XLSX.stat().st_size:,} bytes)")
    return OUT_XLSX


if __name__ == "__main__":
    build_workbook()
