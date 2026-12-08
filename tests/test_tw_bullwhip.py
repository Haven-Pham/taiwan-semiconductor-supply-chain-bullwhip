"""Unit tests, leakage proofs, and exact SQL-to-Python reconciliation for Project B."""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from tw_bullwhip.analytics import (
    compute_ai_divergence,
    compute_bullwhip_by_tier,
    compute_ccc_by_regime,
    compute_moea_tier_lead_lag,
    compute_tier_significance,
    evaluate_monthly_revenue_early_warning,
)
from tw_bullwhip.metrics import (
    build_quarterly_panel,
    load_moea_quarterly,
    parse_roc_ym,
    reconcile_with_twse_openapi,
)
from tw_bullwhip.universe import TIER_ORDER, get_universe_df
from tw_bullwhip.warehouse import build_warehouse

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
SQL_DIR = ROOT / "sql"


@pytest.fixture(scope="module")
def loaded_data():
    uni = get_universe_df()
    moea_m, moea_q = load_moea_quarterly(RAW_DIR)
    panel, panel_full_2018, monthly = build_quarterly_panel(RAW_DIR)
    return uni, moea_m, moea_q, panel, panel_full_2018, monthly


def test_parse_roc_ym():
    assert parse_roc_ym("11510") == pd.Timestamp("2026-10-01")
    assert parse_roc_ym("07301") == pd.Timestamp("1984-01-01")
    assert pd.isna(parse_roc_ym("11513"))
    assert pd.isna(parse_roc_ym("invalid"))


def test_universe_and_real_data_coverage(loaded_data):
    uni, _, moea_q, panel, panel_full_2018, monthly = loaded_data
    assert len(uni) == 35
    assert set(uni["tier"]) == set(TIER_ORDER)
    assert panel["stock_id"].nunique() == 35
    assert monthly["stock_id"].nunique() == 35
    assert panel["quarter"].min() == "2019Q1"
    assert panel_full_2018["quarter"].min() == "2018Q1"
    assert panel["quarter"].max() >= "2026Q2"
    assert len(moea_q) >= 30


def test_working_capital_identities_and_reconciliation(loaded_data):
    _, _, _, panel, _, monthly = loaded_data
    valid = panel.dropna(subset=["dio_days", "dso_days", "dpo_days", "ccc_days"])
    assert len(valid) > 950
    assert np.allclose(valid["ccc_days"], valid["dio_days"] + valid["dso_days"] - valid["dpo_days"], atol=1e-6)

    # Excluded non-reporting payables firm (3264 Ardentec) must have NaN DPO, never spurious 0.0
    ard = panel[panel["stock_id"] == "3264"]
    assert ard["dpo_days"].isna().all()

    rec = panel["rev_recon_diff_pct"].dropna().abs()
    assert rec.median() < 0.25
    assert (rec <= 1.0).mean() > 0.85

    twse_rc = reconcile_with_twse_openapi(RAW_DIR, monthly).dropna(subset=["diff_pct"])
    assert len(twse_rc) >= 25
    assert twse_rc["diff_pct"].abs().max() < 0.05


def test_bullwhip_ccc_and_ai_divergence(loaded_data):
    _, _, moea_q, panel, panel_full_2018, _ = loaded_data
    firms, tiers = compute_bullwhip_by_tier(panel, panel_full_2018)
    assert len(firms) == 35
    assert len(tiers) == 5
    for excl_id in ("3529", "3264"):
        row = firms.loc[firms["stock_id"] == excl_id].iloc[0]
        assert row["has_physical_inventory"] == 0
        assert pd.isna(row["latest_dio_days"])
        assert pd.isna(row["latest_dpo_days"])
        assert pd.isna(row["latest_ccc_days"])

    tier_q, reg_ccc = compute_ccc_by_regime(panel, firms)
    assert len(reg_ccc) == 15
    ll = compute_moea_tier_lead_lag(tier_q, moea_q, max_lag=4)
    assert len(ll) == 5 * 9

    _, ai_firms, ai_stats = compute_ai_divergence(panel, firms)
    assert len(ai_firms) >= 30
    assert ai_stats["ai_median_rev_growth_23_to_26_pct"] > ai_stats["mature_median_rev_growth_23_to_26_pct"]


def test_monthly_revenue_early_warning_zero_boundary_leakage(loaded_data):
    _, _, _, panel, panel_full_2018, _ = loaded_data
    firms, _ = compute_bullwhip_by_tier(panel, panel_full_2018)
    ew_sum, ew_bkt = evaluate_monthly_revenue_early_warning(panel, firms)
    assert len(ew_sum) == 4
    assert len(ew_bkt) == 4

    # Strict temporal boundary assertion: NO training target date may enter 2024+, NO test target date before 2024!
    assert (pd.to_datetime(ew_sum["max_train_target_date"]) <= pd.Timestamp("2023-12-31")).all()
    assert (pd.to_datetime(ew_sum["min_test_target_date"]) >= pd.Timestamp("2024-01-01")).all()
    assert ew_sum["test_roc_auc"].between(0.45, 0.99).all()

    now_dio = ew_sum.loc[ew_sum["task"] == "PreFiling_Nowcast_DIO_Jump_10d"].iloc[0]
    assert now_dio["test_roc_auc"] > 0.50
    assert now_dio["model_precision_lift"] >= 1.50


def test_uncertainty_and_robustness_reporting(loaded_data):
    """Every headline estimate must ship with its interval or robustness check."""
    _, _, _, panel, panel_full_2018, _ = loaded_data
    firms, _ = compute_bullwhip_by_tier(panel, panel_full_2018)

    # Tier tests: one row per metric, valid p-values, DIO swing gradient is the robust tier finding
    tt = compute_tier_significance(firms).set_index("metric")
    assert set(tt.index) == {"bullwhip_ratio", "dio_swing_days", "latest_dio_days", "latest_ccc_days"}
    assert tt[["kruskal_wallis_p", "spearman_p", "t1_vs_t5_mannwhitney_p"]].stack().between(0, 1).all()
    assert tt.loc["dio_swing_days", "spearman_p"] < 0.01
    assert (tt["n_firms"] == 33).all()

    # Early warning: CIs bracket the point estimates and are reproducible (fixed bootstrap seed)
    ew1, _ = evaluate_monthly_revenue_early_warning(panel, firms)
    ew2, _ = evaluate_monthly_revenue_early_warning(panel, firms)
    pd.testing.assert_frame_equal(ew1, ew2)
    assert (ew1["test_auc_ci95_low"] <= ew1["test_roc_auc"]).all()
    assert (ew1["test_roc_auc"] <= ew1["test_auc_ci95_high"]).all()
    assert (ew1["model_precision_ci95_low_pct"] <= ew1["model_alert_precision_pct"]).all()
    assert (ew1["model_alert_precision_pct"] <= ew1["model_precision_ci95_high_pct"]).all()
    assert np.allclose(ew1["model_alert_hits_n"] / ew1["model_alerts_n"] * 100, ew1["model_alert_precision_pct"], atol=0.01)

    # AI divergence: robustness block present and internally consistent
    _, ai_firms, ai = compute_ai_divergence(panel, firms)
    assert "ex post" in ai["classification_note"]
    assert ai["leave_one_out_p_min"] <= ai["rev_growth_mannwhitney_p"] <= ai["leave_one_out_p_max"]
    assert 0 <= ai["single_label_flip_share_p_above_005_pct"] <= 100
    assert ai_firms["rev_growth_same_season_pct"].notna().all()


def test_duckdb_sql_exact_reconciliation_all_1085_rows(loaded_data, tmp_path):
    uni, _, moea_q, panel, panel_full_2018, monthly = loaded_data
    sql_out = build_warehouse(tmp_path / "test_bw.duckdb", SQL_DIR, uni, panel_full_2018, monthly, moea_q)

    # 1. Exact row-by-row AND NA-mask reconciliation across ALL 1,085 rows (including 2019Q1!)
    sql_wc = sql_out["sql_working_capital"].sort_values(["stock_id", "quarter"]).reset_index(drop=True)
    py_wc = panel[["stock_id", "quarter", "dio_days", "dso_days", "dpo_days", "ccc_days", "implied_production_ntd"]].sort_values(["stock_id", "quarter"]).reset_index(drop=True)
    assert len(sql_wc) == len(py_wc) == 1085
    for col in ("dio_days", "dso_days", "dpo_days", "ccc_days", "implied_production_ntd"):
        assert (sql_wc[col].isna() == py_wc[col].isna()).all(), f"NA mask mismatch in {col}"
        mask = sql_wc[col].notna()
        assert np.allclose(sql_wc.loc[mask, col], py_wc.loc[mask, col], atol=1e-4), f"Value mismatch in {col}"

    # 2. Exact tier latest medians SQL == Python (ZERO double-rounding drift!)
    _, py_tiers = compute_bullwhip_by_tier(panel, panel_full_2018)
    sql_tiers = sql_out["sql_tier_latest"].sort_values("tier_rank").reset_index(drop=True)
    py_tiers = py_tiers.sort_values("tier_rank").reset_index(drop=True)
    for col in ("latest_median_dio_days", "latest_median_dso_days", "latest_median_dpo_days", "latest_median_ccc_days", "latest_median_gm_pct"):
        assert np.allclose(sql_tiers[col], py_tiers[col], atol=1e-6), f"Tier median mismatch in {col}"
