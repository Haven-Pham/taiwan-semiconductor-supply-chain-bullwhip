"""Build reconciled quarterly financial & working-capital panels from 100% real MOPS/TWSE/MOEA data."""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

from tw_bullwhip.universe import get_universe_df

DAYS_PER_QUARTER = 91.25


def parse_roc_ym(value: str) -> pd.Timestamp | pd.NaT:
    text = str(value).strip()
    if len(text) != 5 or not text.isdigit():
        return pd.NaT
    year = int(text[:3]) + 1911
    month = int(text[3:])
    if not (1 <= month <= 12):
        return pd.NaT
    return pd.Timestamp(year=year, month=month, day=1)


def load_moea_quarterly(raw_dir: str | Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load MOEA official monthly panel and aggregate to quarterly macro series (2018-Q1 -> latest)."""
    raw = Path(raw_dir)

    def _read_eo(fn: str, col: str) -> pd.DataFrame:
        df = pd.read_csv(raw / fn, encoding="utf-8-sig", dtype=str)
        out = pd.DataFrame(
            {"month": df["資料期(民國年)"].map(parse_roc_ym), col: pd.to_numeric(df["統計值(金額)"], errors="coerce")}
        ).dropna()
        return out.sort_values("month").drop_duplicates("month")

    def _read_ind(fn: str, val_col: str, prefix: str) -> pd.DataFrame:
        df = pd.read_csv(raw / fn, encoding="utf-8-sig", dtype=str)
        df["code"] = df["行業代碼"].str.strip()
        df = df[df["code"].isin(["C", "26", "27", "29"])].copy()
        df["month"] = df["資料期(民國年)"].map(parse_roc_ym)
        df["val"] = pd.to_numeric(df[val_col], errors="coerce")
        df = df.dropna(subset=["month", "val"])
        return (
            df.pivot_table(index="month", columns="code", values="val", aggfunc="first")
            .rename(columns={c: f"{prefix}_{c.lower()}" for c in ["C", "26", "27", "29"]})
            .reset_index()
        )

    eo_e = _read_eo("moea_export_orders_electronics.csv", "eo_elec_usd_m")
    eo_i = _read_eo("moea_export_orders_ict.csv", "eo_ict_usd_m")
    prod = _read_ind("moea_mfg_prod_index.csv", "統計值(指數)", "prod")
    inv = _read_ind("moea_mfg_inventory_ratio.csv", "統計值(比率)", "inv_ratio")

    mo = (
        eo_e.merge(eo_i, on="month", how="outer")
        .merge(prod, on="month", how="left")
        .merge(inv, on="month", how="left")
        .sort_values("month")
        .reset_index(drop=True)
    )
    mo["eo_tech_usd_m"] = mo["eo_elec_usd_m"] + mo["eo_ict_usd_m"]
    mo = mo[mo["month"] >= "2018-01-01"].copy()
    mo["ym"] = mo["month"].dt.strftime("%Y-%m")
    mo["quarter"] = mo["month"].dt.to_period("Q").astype(str)

    q_counts = mo.groupby("quarter")["eo_tech_usd_m"].count()
    full_qs = q_counts[q_counts == 3].index
    q_df = (
        mo[mo["quarter"].isin(full_qs)]
        .groupby("quarter", as_index=False)
        .agg(
            eo_elec_usd_m=("eo_elec_usd_m", "sum"),
            eo_ict_usd_m=("eo_ict_usd_m", "sum"),
            eo_tech_usd_m=("eo_tech_usd_m", "sum"),
            prod_26=("prod_26", "mean"),
            prod_27=("prod_27", "mean"),
            inv_ratio_26=("inv_ratio_26", "mean"),
            inv_ratio_27=("inv_ratio_27", "mean"),
            inv_ratio_c=("inv_ratio_c", "mean"),
        )
        .sort_values("quarter")
        .reset_index(drop=True)
    )
    for col in ["eo_elec_usd_m", "eo_ict_usd_m", "eo_tech_usd_m", "prod_26", "prod_27"]:
        q_df[f"{col}_yoy_pct"] = (q_df[col].pct_change(4, fill_method=None) * 100.0).round(2)
    for col in ["inv_ratio_26", "inv_ratio_27", "inv_ratio_c"]:
        q_df[f"{col}_yoy_pp"] = (q_df[col] - q_df[col].shift(4)).round(2)
    return mo, q_df


def load_monthly_revenue(raw_dir: str | Path) -> pd.DataFrame:
    """Clean MOPS monthly revenue (月營收) for all 35 companies."""
    raw = Path(raw_dir)
    uni = get_universe_df()
    mr = pd.read_csv(raw / "mops_monthly_revenue.csv", dtype={"stock_id": str})
    mr["stock_id"] = mr["stock_id"].str.strip()
    mr["revenue_year"] = pd.to_numeric(mr["revenue_year"], errors="coerce").astype("Int64")
    mr["revenue_month"] = pd.to_numeric(mr["revenue_month"], errors="coerce").astype("Int64")
    mr["revenue_ntd"] = pd.to_numeric(mr["revenue"], errors="coerce")
    mr = mr.dropna(subset=["revenue_year", "revenue_month", "revenue_ntd"]).copy()
    mr = mr[mr["revenue_year"] >= 2018].copy()
    mr["ym"] = mr["revenue_year"].astype(int).astype(str) + "-" + mr["revenue_month"].astype(int).astype(str).str.zfill(2)
    mr["month_date"] = pd.to_datetime(mr["ym"] + "-01")
    mr["quarter"] = mr["month_date"].dt.to_period("Q").astype(str)
    mr["month_in_q"] = ((mr["revenue_month"].astype(int) - 1) % 3) + 1
    mr = mr.sort_values(["stock_id", "month_date"]).drop_duplicates(["stock_id", "ym"], keep="last")
    mr["rev_yoy_pct"] = mr.groupby("stock_id")["revenue_ntd"].pct_change(12, fill_method=None) * 100.0
    mr["rev_mom_pct"] = mr.groupby("stock_id")["revenue_ntd"].pct_change(1, fill_method=None) * 100.0
    mr = mr.merge(uni, on="stock_id", how="inner")
    cols = [
        "stock_id", "name_en", "name_zh", "tier", "tier_rank", "market", "ai_exposure",
        "ym", "month_date", "quarter", "month_in_q", "revenue_ntd", "rev_yoy_pct", "rev_mom_pct",
    ]
    return mr[cols].sort_values(["stock_id", "month_date"]).reset_index(drop=True)


def _sum_optional_lines(df: pd.DataFrame, candidates: list[str]) -> pd.Series:
    """Sum IFRS sublines while returning NaN (not 0.0) when ALL sublines are missing for a row."""
    present = [c for c in candidates if c in df.columns]
    if not present:
        return pd.Series(np.nan, index=df.index)
    sub = df[present]
    all_na = sub.isna().all(axis=1)
    total = sub.fillna(0.0).sum(axis=1)
    return total.mask(all_na, np.nan)


def build_quarterly_panel(raw_dir: str | Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build quarterly panels from real MOPS/IFRS data.

    Returns:
      - panel_2019: 2019Q1 -> latest analytical panel (1,085 company-quarters)
      - panel_full_2018: full 2018Q1 -> latest panel (fed to DuckDB & tier-aggregate lag calculations)
      - monthly: cleaned monthly revenue panel
    """
    raw = Path(raw_dir)
    uni = get_universe_df()
    mr = load_monthly_revenue(raw)

    bs = pd.read_csv(raw / "mops_balance_sheet.csv", dtype={"stock_id": str})
    bs["stock_id"] = bs["stock_id"].str.strip()
    bs["value"] = pd.to_numeric(bs["value"], errors="coerce")
    bs["q_end"] = pd.to_datetime(bs["date"])
    bs["quarter"] = bs["q_end"].dt.to_period("Q").astype(str)
    bs_piv = bs.pivot_table(index=["stock_id", "quarter", "q_end"], columns="type", values="value", aggfunc="last").reset_index()

    is_ = pd.read_csv(raw / "mops_income_statement.csv", dtype={"stock_id": str})
    is_["stock_id"] = is_["stock_id"].str.strip()
    is_["value"] = pd.to_numeric(is_["value"], errors="coerce")
    is_["q_end"] = pd.to_datetime(is_["date"])
    is_["quarter"] = is_["q_end"].dt.to_period("Q").astype(str)
    is_piv = is_.pivot_table(index=["stock_id", "quarter", "q_end"], columns="type", values="value", aggfunc="last").reset_index()

    df = bs_piv.merge(is_piv, on=["stock_id", "quarter", "q_end"], how="inner")
    df = df.merge(uni, on="stock_id", how="inner")
    df = df.sort_values(["stock_id", "q_end"]).reset_index(drop=True)

    df["inventory_ntd"] = df["Inventories"] if "Inventories" in df.columns else np.nan
    df["receivables_ntd"] = _sum_optional_lines(
        df, ["AccountsReceivableNet", "AccountsReceivableDuefromRelatedPartiesNet", "BillsReceivableNet"]
    )
    df["payables_ntd"] = _sum_optional_lines(
        df, ["AccountsPayable", "AccountsPayableToRelatedParties", "BillsPayable"]
    )
    df["revenue_ntd"] = df["Revenue"]
    df["cogs_ntd"] = df["CostOfGoodsSold"]
    df["gross_profit_ntd"] = df["GrossProfit"] if "GrossProfit" in df.columns else (df["revenue_ntd"] - df["cogs_ntd"])
    df["operating_income_ntd"] = df["OperatingIncome"] if "OperatingIncome" in df.columns else np.nan

    g = df.groupby("stock_id")
    df["prev_inventory_ntd"] = g["inventory_ntd"].shift(1)
    df["prev_receivables_ntd"] = g["receivables_ntd"].shift(1)
    df["prev_payables_ntd"] = g["payables_ntd"].shift(1)

    df["avg_inventory_ntd"] = 0.5 * (df["inventory_ntd"] + df["prev_inventory_ntd"])
    df["avg_receivables_ntd"] = 0.5 * (df["receivables_ntd"] + df["prev_receivables_ntd"])
    df["avg_payables_ntd"] = 0.5 * (df["payables_ntd"] + df["prev_payables_ntd"])

    valid_cogs = df["cogs_ntd"] > 1e6
    valid_rev = df["revenue_ntd"] > 1e6

    df["dio_days"] = np.where(valid_cogs & df["avg_inventory_ntd"].notna() & (df["avg_inventory_ntd"] >= 0), df["avg_inventory_ntd"] / df["cogs_ntd"] * DAYS_PER_QUARTER, np.nan)
    df["dio_ending_days"] = np.where(valid_cogs & df["inventory_ntd"].notna() & (df["inventory_ntd"] >= 0), df["inventory_ntd"] / df["cogs_ntd"] * DAYS_PER_QUARTER, np.nan)
    df["dso_days"] = np.where(valid_rev & df["avg_receivables_ntd"].notna(), df["avg_receivables_ntd"] / df["revenue_ntd"] * DAYS_PER_QUARTER, np.nan)
    df["dpo_days"] = np.where(valid_cogs & df["avg_payables_ntd"].notna(), df["avg_payables_ntd"] / df["cogs_ntd"] * DAYS_PER_QUARTER, np.nan)
    df["ccc_days"] = df["dio_days"] + df["dso_days"] - df["dpo_days"]
    df["gross_margin_pct"] = np.where(valid_rev, df["gross_profit_ntd"] / df["revenue_ntd"] * 100.0, np.nan)
    df["op_margin_pct"] = np.where(valid_rev, df["operating_income_ntd"] / df["revenue_ntd"] * 100.0, np.nan)

    df["delta_inventory_ntd"] = df["inventory_ntd"] - df["prev_inventory_ntd"]
    df["implied_production_ntd"] = np.where(valid_cogs & df["delta_inventory_ntd"].notna(), df["cogs_ntd"] + df["delta_inventory_ntd"], np.nan)

    g2 = df.groupby("stock_id")
    df["rev_yoy_pct"] = g2["revenue_ntd"].pct_change(4, fill_method=None) * 100.0
    df["cogs_yoy_pct"] = g2["cogs_ntd"].pct_change(4, fill_method=None) * 100.0
    df["prod_yoy_pct"] = g2["implied_production_ntd"].pct_change(4, fill_method=None) * 100.0
    df["inv_yoy_pct"] = g2["inventory_ntd"].pct_change(4, fill_method=None) * 100.0
    df["dio_yoy_delta_days"] = df["dio_days"] - g2["dio_days"].shift(4)
    df["dio_qoq_delta_days"] = df["dio_days"] - g2["dio_days"].shift(1)
    df["gm_yoy_delta_pp"] = df["gross_margin_pct"] - g2["gross_margin_pct"].shift(4)
    df["gm_qoq_delta_pp"] = df["gross_margin_pct"] - g2["gross_margin_pct"].shift(1)

    mr_q = (
        mr.groupby(["stock_id", "quarter"], as_index=False)
        .agg(
            mops_months_in_q=("revenue_ntd", "count"),
            mops_q_rev_ntd=("revenue_ntd", "sum"),
            m1_rev=("revenue_ntd", lambda s: float(s.iloc[0]) if len(s) >= 1 else np.nan),
            m3_rev=("revenue_ntd", lambda s: float(s.iloc[-1]) if len(s) >= 3 else np.nan),
            m3_yoy_pct=("rev_yoy_pct", lambda s: float(s.iloc[-1]) if len(s) >= 3 else np.nan),
        )
    )
    mr_q = mr_q[mr_q["mops_months_in_q"] == 3].sort_values(["stock_id", "quarter"]).reset_index(drop=True)
    gm = mr_q.groupby("stock_id")
    mr_q["mops_rev_yoy_pct"] = gm["mops_q_rev_ntd"].pct_change(4, fill_method=None) * 100.0
    mr_q["mops_rev_qoq_pct"] = gm["mops_q_rev_ntd"].pct_change(1, fill_method=None) * 100.0
    mr_q["mops_yoy_decel_pp"] = mr_q["mops_rev_yoy_pct"] - gm["mops_rev_yoy_pct"].shift(1)
    mr_q["mops_intra_q_slope_pct"] = (mr_q["m3_rev"] - mr_q["m1_rev"]) / mr_q["m1_rev"].clip(lower=1.0) * 100.0

    df = df.merge(
        mr_q[["stock_id", "quarter", "mops_q_rev_ntd", "mops_rev_yoy_pct", "mops_rev_qoq_pct", "mops_yoy_decel_pp", "mops_intra_q_slope_pct", "m3_yoy_pct"]],
        on=["stock_id", "quarter"],
        how="left",
    )
    df["rev_recon_diff_pct"] = np.where(
        valid_rev & df["mops_q_rev_ntd"].notna(),
        (df["revenue_ntd"] - df["mops_q_rev_ntd"]) / df["revenue_ntd"] * 100.0,
        np.nan,
    )

    keep_cols = [
        "stock_id", "name_en", "name_zh", "tier", "tier_rank", "market", "ai_exposure",
        "quarter", "q_end", "revenue_ntd", "mops_q_rev_ntd", "rev_recon_diff_pct",
        "cogs_ntd", "gross_profit_ntd", "operating_income_ntd", "inventory_ntd",
        "prev_inventory_ntd", "receivables_ntd", "payables_ntd", "implied_production_ntd",
        "dio_days", "dio_ending_days", "dso_days", "dpo_days", "ccc_days",
        "gross_margin_pct", "op_margin_pct", "rev_yoy_pct", "cogs_yoy_pct", "prod_yoy_pct",
        "inv_yoy_pct", "dio_yoy_delta_days", "dio_qoq_delta_days", "gm_yoy_delta_pp",
        "gm_qoq_delta_pp", "mops_rev_yoy_pct", "mops_rev_qoq_pct", "mops_yoy_decel_pp",
        "mops_intra_q_slope_pct", "m3_yoy_pct",
    ]
    full_2018 = df[keep_cols].sort_values(["tier_rank", "stock_id", "q_end"]).reset_index(drop=True)
    panel_2019 = full_2018[full_2018["q_end"] >= "2019-01-01"].reset_index(drop=True)
    return panel_2019, full_2018, mr


def reconcile_with_twse_openapi(raw_dir: str | Path, mr: pd.DataFrame) -> pd.DataFrame:
    """Cross-verify latest TWSE listed companies directly against TWSE OpenAPI t187ap05_L."""
    raw = Path(raw_dir)
    uni = get_universe_df()
    twse_ids = set(uni.loc[uni["market"] == "TWSE", "stock_id"])
    raw_list = json.loads((raw / "twse_month_rev_latest.json").read_text(encoding="utf-8"))
    rows = []
    for item in raw_list:
        sid = str(item.get("公司代號", "")).strip()
        if sid not in twse_ids:
            continue
        ts = parse_roc_ym(str(item.get("資料年月", "")).strip())
        if pd.isna(ts):
            continue
        ym = ts.strftime("%Y-%m")
        twse_rev_ntd = float(str(item.get("營業收入-當月營收", "0")).replace(",", "") or 0.0) * 1000.0
        m_row = mr[(mr["stock_id"] == sid) & (mr["ym"] == ym)]
        fm_rev_ntd = float(m_row["revenue_ntd"].iloc[0]) if not m_row.empty else np.nan
        diff_pct = (fm_rev_ntd - twse_rev_ntd) / max(twse_rev_ntd, 1.0) * 100.0 if pd.notna(fm_rev_ntd) else np.nan
        rows.append(
            {
                "stock_id": sid,
                "ym": ym,
                "twse_openapi_rev_ntd": round(twse_rev_ntd, 0),
                "finmind_mops_rev_ntd": round(fm_rev_ntd, 0) if pd.notna(fm_rev_ntd) else np.nan,
                "diff_pct": round(diff_pct, 4) if pd.notna(diff_pct) else np.nan,
            }
        )
    out = pd.DataFrame(rows).merge(uni[["stock_id", "name_en", "tier"]], on="stock_id", how="left")
    return out.sort_values("stock_id").reset_index(drop=True)
